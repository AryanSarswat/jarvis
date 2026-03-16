import { useState, useRef, useEffect } from 'react'
import { Mic, MicOff, Send, Keyboard, AudioLines, Volume2, VolumeX } from 'lucide-react'
import type { JarvisState, ConversationEntry } from '../types'
import JarvisOrb from './JarvisOrb'

interface Props {
  jarvisState: JarvisState
  conversation: ConversationEntry[]
  selectedId: string | null
  latestResponse: string
  statusMessage: string
  verbosity: boolean
  onToggleVerbosity: () => void
  onSendText: (text: string) => void
  onStartRecording: () => void
  onStopRecording: () => void
  onSelectEntry: (id: string) => void
  isRecording: boolean
  micStream?: MediaStream | null
  playbackElement?: HTMLAudioElement | null
}

const STATUS_LABELS: Record<JarvisState, { text: string; active: boolean }> = {
  idle: { text: 'Awaiting Input', active: false },
  listening: { text: 'Listening...', active: true },
  processing: { text: 'Processing...', active: true },
  speaking: { text: 'Speaking...', active: true },
}

export default function InteractionPanel({
  jarvisState,
  conversation,
  selectedId,
  latestResponse,
  statusMessage,
  verbosity,
  onToggleVerbosity,
  onSendText,
  onStartRecording,
  onStopRecording,
  onSelectEntry,
  isRecording,
  micStream,
  playbackElement,
}: Props) {
  const [inputText, setInputText] = useState('')
  const listRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (listRef.current) {
      listRef.current.scrollTop = listRef.current.scrollHeight
    }
  }, [conversation.length])

  const handleSubmit = () => {
    const text = inputText.trim()
    if (!text || jarvisState !== 'idle') return
    onSendText(text)
    setInputText('')
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  const status = STATUS_LABELS[jarvisState]
  const busy = jarvisState !== 'idle'

  return (
    <>
      {/* Wordmark */}
      <div className="wordmark">J.A.R.V.I.S</div>
      <div className="wordmark-sub">Just A Rather Very Intelligent System</div>

      {/* Orb */}
      <JarvisOrb state={jarvisState} micStream={micStream} audioElement={playbackElement} />

      {/* Status */}
      <div className={`status-text ${status.active ? 'active' : ''}`}>
        {statusMessage || status.text}
      </div>

      {/* Latest response */}
      {latestResponse && (
        <div className="response-bubble animate-in">
          {latestResponse}
        </div>
      )}

      {/* Input area */}
      <div className="input-area">
        <input
          className="text-input"
          type="text"
          placeholder={busy ? 'Please wait...' : 'Type a message...'}
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={busy}
        />
        <button
          className="btn-icon btn-send"
          onClick={handleSubmit}
          disabled={busy || !inputText.trim()}
          title="Send text"
        >
          <Send size={16} />
        </button>
        <button
          className={`btn-icon ${isRecording ? 'recording' : ''}`}
          onClick={isRecording ? onStopRecording : onStartRecording}
          disabled={busy && !isRecording}
          title={isRecording ? 'Stop recording' : 'Start recording'}
        >
          {isRecording ? <MicOff size={16} /> : <Mic size={16} />}
        </button>
        <button
          className={`btn-icon ${verbosity ? 'verbosity-on' : ''}`}
          onClick={onToggleVerbosity}
          disabled={busy}
          title={verbosity ? 'Verbose mode: ON — narrates each step' : 'Verbose mode: OFF — final result only'}
        >
          {verbosity ? <Volume2 size={16} /> : <VolumeX size={16} />}
        </button>
      </div>

      {/* Conversation history */}
      {conversation.length > 0 && (
        <>
          <div className="conv-label" style={{ marginTop: '1rem' }}>
            History
          </div>
          <div className="conversation-list" ref={listRef}>
            {conversation.map((entry) => (
              <div
                key={entry.id}
                className={`conv-entry ${selectedId === entry.id ? 'selected' : ''}`}
                onClick={() => onSelectEntry(entry.id)}
              >
                <div className="conv-user-text">
                  {entry.inputMethod === 'voice' ? (
                    <AudioLines size={11} style={{ opacity: 0.5, flexShrink: 0 }} />
                  ) : (
                    <Keyboard size={11} style={{ opacity: 0.5, flexShrink: 0 }} />
                  )}
                  {entry.userInput}
                </div>
                <div className="conv-response-text">
                  {entry.response}
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </>
  )
}
