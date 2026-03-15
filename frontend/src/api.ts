import type { PipelineResponse } from './types'

const BASE_URL = 'http://localhost:8000'

export async function sendText(text: string): Promise<PipelineResponse> {
  const resp = await fetch(`${BASE_URL}/process/text`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, source_node_id: 'web' }),
  })
  if (!resp.ok) throw new Error(`Gateway error: ${resp.status}`)
  return resp.json()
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
