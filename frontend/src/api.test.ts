import { beforeEach, describe, expect, it, vi } from 'vitest'
import { checkHealth, sendAudio, sendText } from './api'

const mockFetch = vi.fn()
vi.stubGlobal('fetch', mockFetch)

describe('checkHealth', () => {
  beforeEach(() => mockFetch.mockReset())

  it('returns true when response is ok', async () => {
    mockFetch.mockResolvedValue({ ok: true })
    expect(await checkHealth()).toBe(true)
  })

  it('returns false when response is not ok', async () => {
    mockFetch.mockResolvedValue({ ok: false })
    expect(await checkHealth()).toBe(false)
  })

})

describe('sendText', () => {
  beforeEach(() => mockFetch.mockReset())

  const mockResponse = { request_id: '1', text: 'Hi', audio_b64: null, error: null, trace: null }

  it('posts to /process/text with correct body', async () => {
    mockFetch.mockResolvedValue({ ok: true, json: () => Promise.resolve(mockResponse) })

    const result = await sendText('hello')

    expect(mockFetch).toHaveBeenCalledWith('http://localhost:8000/process/text', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: 'hello', source_node_id: 'web' }),
    })
    expect(result).toEqual(mockResponse)
  })

  it('throws on non-ok response', async () => {
    mockFetch.mockResolvedValue({ ok: false, status: 500 })
    await expect(sendText('hello')).rejects.toThrow('Gateway error: 500')
  })
})

describe('sendAudio', () => {
  beforeEach(() => mockFetch.mockReset())

  it('posts to /process/audio with FormData', async () => {
    const mockResponse = { request_id: '1', text: 'Hi', audio_b64: null, error: null, trace: null }
    mockFetch.mockResolvedValue({ ok: true, json: () => Promise.resolve(mockResponse) })

    const blob = new Blob(['audio'], { type: 'audio/webm' })
    const result = await sendAudio(blob)

    const [url, options] = mockFetch.mock.calls[0]
    expect(url).toBe('http://localhost:8000/process/audio')
    expect(options.method).toBe('POST')
    expect(options.body).toBeInstanceOf(FormData)
    expect(result).toEqual(mockResponse)
  })

  it('throws on non-ok response', async () => {
    mockFetch.mockResolvedValue({ ok: false, status: 422 })
    await expect(sendAudio(new Blob())).rejects.toThrow('Gateway error: 422')
  })
})
