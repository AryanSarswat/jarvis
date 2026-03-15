import { useState, useRef, useCallback, useEffect } from 'react'
import type { JarvisState, ConversationEntry, PipelineTrace } from './types'
import { sendText, sendAudio, playAudioB64, checkHealth } from './api'
import InteractionPanel from './components/InteractionPanel'
import DebugPanel from './components/DebugPanel'

export default function App() {
  const [jarvisState, setJarvisState] = useState<JarvisState>('idle')
  const [conversation, setConversation] = useState<ConversationEntry[]>([])
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [latestResponse, setLatestResponse] = useState('')
  const [isRecording, setIsRecording] = useState(false)
  const [isConnected, setIsConnected] = useState(false)
  const [micStream, setMicStream] = useState<MediaStream | null>(null)
  const [playbackElement, setPlaybackElement] = useState<HTMLAudioElement | null>(null)

  const mediaRecorder = useRef<MediaRecorder | null>(null)
  const audioChunks = useRef<Blob[]>([])

  // Health check on mount + interval
  useEffect(() => {
    const check = () => checkHealth().then(setIsConnected)
    check()
    const interval = setInterval(check, 10000)
    return () => clearInterval(interval)
  }, [])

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
    []
  )

  const handleSendText = useCallback(
    async (text: string) => {
      setJarvisState('processing')
      setLatestResponse('')
      try {
        const result = await sendText(text)
        if (result.audio_b64) {
          setJarvisState('speaking')
          const audio = playAudioB64(result.audio_b64)
          setPlaybackElement(audio)
          audio.onended = () => {
            setJarvisState('idle')
            setPlaybackElement(null)
          }
        } else {
          setJarvisState('idle')
        }
        addConversation(text, 'text', result.text, result.trace)
      } catch (err) {
        const msg = err instanceof Error ? err.message : 'Unknown error'
        addConversation(text, 'text', `Error: ${msg}`, null)
        setJarvisState('idle')
      }
    },
    [addConversation]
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

        try {
          const result = await sendAudio(blob)
          if (result.audio_b64) {
            setJarvisState('speaking')
            const audio = playAudioB64(result.audio_b64)
            setPlaybackElement(audio)
            audio.onended = () => {
              setJarvisState('idle')
              setPlaybackElement(null)
            }
          } else {
            setJarvisState('idle')
          }
          addConversation('(voice input)', 'voice', result.text, result.trace)
        } catch (err) {
          const msg = err instanceof Error ? err.message : 'Unknown error'
          addConversation('(voice input)', 'voice', `Error: ${msg}`, null)
          setJarvisState('idle')
        }
        resolve()
      }
      recorder.stop()
    })
  }, [addConversation])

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
