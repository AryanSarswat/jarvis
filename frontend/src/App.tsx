import { useState, useRef, useCallback, useEffect } from 'react'
import type { JarvisState, ConversationEntry, PipelineTrace, StatusUpdate } from './types'
import { sendText, sendTextStream, sendAudio, sendAudioStream, playAudioB64, checkHealth } from './api'
import InteractionPanel from './components/InteractionPanel'
import DebugPanel from './components/DebugPanel'

export default function App() {
  const [jarvisState, setJarvisState] = useState<JarvisState>('idle')
  const [conversation, setConversation] = useState<ConversationEntry[]>([])
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [latestResponse, setLatestResponse] = useState('')
  const [statusMessage, setStatusMessage] = useState('')
  const [isRecording, setIsRecording] = useState(false)
  const [isConnected, setIsConnected] = useState(false)
  const [micStream, setMicStream] = useState<MediaStream | null>(null)
  const [playbackElement, setPlaybackElement] = useState<HTMLAudioElement | null>(null)
  const [verbosity, setVerbosity] = useState(false)

  const mediaRecorder = useRef<MediaRecorder | null>(null)
  const audioChunks = useRef<Blob[]>([])
  const statusAudioQueue = useRef<string[]>([])
  const isPlayingStatus = useRef(false)
  const onStatusDrainedRef = useRef<(() => void) | null>(null)
  const currentStatusAudio = useRef<HTMLAudioElement | null>(null)

  // Health check on mount + interval
  useEffect(() => {
    const check = () => checkHealth().then(setIsConnected)
    check()
    const interval = setInterval(check, 10000)
    return () => clearInterval(interval)
  }, [])

  const playNextStatusAudio = useCallback(() => {
    if (statusAudioQueue.current.length === 0) {
      isPlayingStatus.current = false
      currentStatusAudio.current = null
      onStatusDrainedRef.current?.()
      onStatusDrainedRef.current = null
      return
    }
    isPlayingStatus.current = true
    const audioB64 = statusAudioQueue.current.shift()!
    const audio = playAudioB64(audioB64)
    currentStatusAudio.current = audio
    audio.onended = () => playNextStatusAudio()
  }, [])

  const queueStatusAudio = useCallback(
    (audioB64: string) => {
      statusAudioQueue.current.push(audioB64)
      if (!isPlayingStatus.current) {
        playNextStatusAudio()
      }
    },
    [playNextStatusAudio],
  )

  const clearStatusAudioQueue = useCallback(() => {
    statusAudioQueue.current = []
    isPlayingStatus.current = false
    if (currentStatusAudio.current) {
      currentStatusAudio.current.pause()
      currentStatusAudio.current.onended = null
      currentStatusAudio.current = null
    }
    onStatusDrainedRef.current?.()
    onStatusDrainedRef.current = null
  }, [])

  const handleStatusUpdate = useCallback(
    (update: StatusUpdate) => {
      setStatusMessage(update.message)
      if (update.audio_b64) {
        queueStatusAudio(update.audio_b64)
      }
    },
    [queueStatusAudio],
  )

  const addConversation = useCallback(
    (userInput: string, inputMethod: 'text' | 'voice', response: string, trace: PipelineTrace | null) => {
      const entry: ConversationEntry = {
        id: crypto.randomUUID(),
        userInput,
        inputMethod,
        response,
        trace,
        timestamp: new Date(),
      }
      setConversation((prev) => [...prev, entry])
      setSelectedId(entry.id)
      setLatestResponse(response)
    },
    [],
  )

  const playFinalAudio = useCallback(
    async (audioB64: string) => {
      // Wait for any remaining status audio to drain before playing final response
      if (isPlayingStatus.current) {
        await new Promise<void>((resolve) => {
          onStatusDrainedRef.current = resolve
        })
      }
      setJarvisState('speaking')
      const audio = playAudioB64(audioB64)
      setPlaybackElement(audio)
      audio.onended = () => {
        setJarvisState('idle')
        setPlaybackElement(null)
      }
    },
    [],
  )

  const handleSendText = useCallback(
    async (text: string) => {
      setJarvisState('processing')
      setLatestResponse('')
      setStatusMessage('')
      clearStatusAudioQueue()
      try {
        const result = verbosity
          ? await sendTextStream(text, handleStatusUpdate)
          : await sendText(text)
        setStatusMessage('')
        if (result.audio_b64) {
          await playFinalAudio(result.audio_b64)
        } else {
          setJarvisState('idle')
        }
        addConversation(text, 'text', result.text, result.trace ?? null)
      } catch (err) {
        const msg = err instanceof Error ? err.message : 'Unknown error'
        addConversation(text, 'text', `Error: ${msg}`, null)
        setJarvisState('idle')
        setStatusMessage('')
      }
    },
    [addConversation, verbosity, handleStatusUpdate, clearStatusAudioQueue, playFinalAudio],
  )

  const handleStartRecording = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const recorder = new MediaRecorder(stream)
      mediaRecorder.current = recorder
      audioChunks.current = []

      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) audioChunks.current.push(e.data)
      }

      recorder.start()
      setIsRecording(true)
      setJarvisState('listening')
      setMicStream(stream)
    } catch (err) {
      console.error('Mic access denied:', err)
    }
  }, [])

  const handleStopRecording = useCallback(async () => {
    if (!mediaRecorder.current) return

    const recorder = mediaRecorder.current
    return new Promise<void>((resolve) => {
      recorder.onstop = async () => {
        const blob = new Blob(audioChunks.current, { type: recorder.mimeType })
        recorder.stream.getTracks().forEach((t) => t.stop())
        setIsRecording(false)
        setJarvisState('processing')
        setMicStream(null)
        setLatestResponse('')
        setStatusMessage('')
        clearStatusAudioQueue()

        try {
          const result = verbosity
            ? await sendAudioStream(blob, handleStatusUpdate)
            : await sendAudio(blob)
          setStatusMessage('')
          if (result.audio_b64) {
            await playFinalAudio(result.audio_b64)
          } else {
            setJarvisState('idle')
          }
          addConversation('(voice input)', 'voice', result.text, result.trace ?? null)
        } catch (err) {
          const msg = err instanceof Error ? err.message : 'Unknown error'
          addConversation('(voice input)', 'voice', `Error: ${msg}`, null)
          setJarvisState('idle')
          setStatusMessage('')
        }
        resolve()
      }
      recorder.stop()
    })
  }, [addConversation, verbosity, handleStatusUpdate, clearStatusAudioQueue, playFinalAudio])

  const handleSelectEntry = useCallback((id: string) => {
    setSelectedId(id)
  }, [])

  // Get the trace for the currently selected conversation entry
  const selectedTrace: PipelineTrace | null =
    conversation.find((e) => e.id === selectedId)?.trace ?? null

  return (
    <div className="app-layout">
      <div className="panel-left">
        <InteractionPanel
          jarvisState={jarvisState}
          conversation={conversation}
          selectedId={selectedId}
          latestResponse={latestResponse}
          statusMessage={statusMessage}
          verbosity={verbosity}
          onToggleVerbosity={() => setVerbosity((v) => !v)}
          onSendText={handleSendText}
          onStartRecording={handleStartRecording}
          onStopRecording={handleStopRecording}
          onSelectEntry={handleSelectEntry}
          isRecording={isRecording}
          micStream={micStream}
          playbackElement={playbackElement}
        />
      </div>
      <div className="panel-divider" />
      <div className="panel-right">
        <DebugPanel trace={selectedTrace} isConnected={isConnected} />
      </div>
    </div>
  )
}
