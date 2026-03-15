let audioContext: AudioContext | null = null
let analyser: AnalyserNode | null = null
let currentSource: AudioNode | null = null

function getContext(): AudioContext {
  if (!audioContext) {
    audioContext = new AudioContext()
    analyser = audioContext.createAnalyser()
    analyser.fftSize = 256
    analyser.smoothingTimeConstant = 0.8
  }
  return audioContext
}

function getAnalyser(): AnalyserNode {
  getContext()
  return analyser!
}

function disconnectCurrent() {
  if (currentSource) {
    currentSource.disconnect()
    currentSource = null
  }
}

export function connectMicStream(stream: MediaStream) {
  const ctx = getContext()
  ctx.resume()
  disconnectCurrent()
  const source = ctx.createMediaStreamSource(stream)
  source.connect(getAnalyser())
  currentSource = source
}

export function connectAudioElement(el: HTMLAudioElement) {
  const ctx = getContext()
  ctx.resume()
  disconnectCurrent()
  const source = ctx.createMediaElementSource(el)
  source.connect(getAnalyser())
  getAnalyser().connect(ctx.destination)
  currentSource = source
}

export function disconnect() {
  disconnectCurrent()
  // Disconnect analyser from destination (was connected for audio element playback)
  if (analyser) {
    try { analyser.disconnect() } catch { /* already disconnected */ }
  }
}

export function getFrequencyData(buffer: Uint8Array<ArrayBuffer>) {
  if (analyser) {
    analyser.getByteFrequencyData(buffer)
  }
}

export const FREQ_BIN_COUNT = 128
