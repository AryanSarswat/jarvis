export type JarvisState = 'idle' | 'listening' | 'processing' | 'speaking'

export interface TraceStep {
  name: string
  service: string
  endpoint: string
  started_at: string
  ended_at: string
  duration_ms: number
  status: string
  request_summary: Record<string, unknown>
  response_summary: Record<string, unknown>
  children: TraceStep[]
  error: string | null
}

export interface PipelineTrace {
  request_id: string
  started_at: string
  ended_at: string
  total_duration_ms: number
  steps: TraceStep[]
}

export interface PipelineResponse {
  request_id: string
  text: string
  audio_b64: string | null
  error: string | null
  trace: PipelineTrace | null
}

export interface ConversationEntry {
  id: string
  userInput: string
  inputMethod: 'text' | 'voice'
  response: string
  trace: PipelineTrace | null
  timestamp: Date
}

export interface StatusUpdate {
  step: string
  message: string
  audio_b64: string | null
}
