import type { PipelineResponse, StatusUpdate } from './types'

const BASE_URL = 'http://localhost:8000'

async function consumeSSE(
  resp: Response,
  onStatus: (update: StatusUpdate) => void,
): Promise<PipelineResponse> {
  const reader = resp.body!.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  let currentEvent = 'message'
  let result: PipelineResponse | null = null

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop()!

    for (const line of lines) {
      if (line.startsWith('event: ')) {
        currentEvent = line.slice(7)
      } else if (line.startsWith('data: ')) {
        const data = JSON.parse(line.slice(6))
        if (currentEvent === 'status') {
          onStatus(data as StatusUpdate)
        } else if (currentEvent === 'result') {
          result = data as PipelineResponse
        }
      }
    }
  }

  if (!result) throw new Error('No result received from stream')
  return result
}

export async function sendText(text: string): Promise<PipelineResponse> {
  const resp = await fetch(`${BASE_URL}/process/text`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, source_node_id: 'web' }),
  })
  if (!resp.ok) throw new Error(`Gateway error: ${resp.status}`)
  return resp.json()
}

export async function sendTextStream(
  text: string,
  onStatus: (update: StatusUpdate) => void,
): Promise<PipelineResponse> {
  const resp = await fetch(`${BASE_URL}/process/text`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, source_node_id: 'web', verbosity: true }),
  })
  if (!resp.ok) throw new Error(`Gateway error: ${resp.status}`)
  return consumeSSE(resp, onStatus)
}

export async function sendAudio(audioBlob: Blob): Promise<PipelineResponse> {
  const formData = new FormData()
  formData.append('file', audioBlob, 'recording.webm')
  formData.append('source_node_id', 'web')

  const resp = await fetch(`${BASE_URL}/process/audio`, {
    method: 'POST',
    body: formData,
  })
  if (!resp.ok) throw new Error(`Gateway error: ${resp.status}`)
  return resp.json()
}

export async function sendAudioStream(
  audioBlob: Blob,
  onStatus: (update: StatusUpdate) => void,
): Promise<PipelineResponse> {
  const formData = new FormData()
  formData.append('file', audioBlob, 'recording.webm')
  formData.append('source_node_id', 'web')
  formData.append('verbosity', 'true')

  const resp = await fetch(`${BASE_URL}/process/audio`, {
    method: 'POST',
    body: formData,
  })
  if (!resp.ok) throw new Error(`Gateway error: ${resp.status}`)
  return consumeSSE(resp, onStatus)
}

export function playAudioB64(audioB64: string): HTMLAudioElement {
  const binary = atob(audioB64)
  const bytes = new Uint8Array(binary.length)
  for (let i = 0; i < binary.length; i++) {
    bytes[i] = binary.charCodeAt(i)
  }
  const blob = new Blob([bytes], { type: 'audio/wav' })
  const url = URL.createObjectURL(blob)
  const audio = new Audio(url)
  audio.play()
  audio.onended = () => URL.revokeObjectURL(url)
  return audio
}

export async function checkHealth(): Promise<boolean> {
  try {
    const resp = await fetch(`${BASE_URL}/health`)
    return resp.ok
  } catch {
    return false
  }
}
