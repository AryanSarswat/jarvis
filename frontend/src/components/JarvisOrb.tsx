import { useEffect } from 'react'
import { Canvas } from '@react-three/fiber'
import type { JarvisState } from '../types'
import { connectMicStream, connectAudioElement, disconnect } from '../lib/audioAnalyser'
import SpikedSphere from './SpikedSphere'

interface Props {
  state: JarvisState
  micStream?: MediaStream | null
  audioElement?: HTMLAudioElement | null
}

export default function JarvisOrb({ state, micStream, audioElement }: Props) {
  useEffect(() => {
    if (micStream) {
      connectMicStream(micStream)
      return () => disconnect()
    }
  }, [micStream])

  useEffect(() => {
    if (audioElement) {
      connectAudioElement(audioElement)
      return () => disconnect()
    }
  }, [audioElement])

  return (
    <div className="orb-container">
      <Canvas
        gl={{ alpha: true, antialias: true }}
        camera={{ position: [0, 0, 2.8], fov: 50 }}
        style={{ background: 'transparent' }}
      >
        <ambientLight intensity={0.3} />
        <SpikedSphere state={state} />
      </Canvas>
    </div>
  )
}
