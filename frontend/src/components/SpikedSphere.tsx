import { useRef, useMemo } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'
import { getFrequencyData, FREQ_BIN_COUNT } from '../lib/audioAnalyser'
import type { JarvisState } from '../types'

const STATE_MAP: Record<JarvisState, number> = {
  idle: 0,
  listening: 1,
  processing: 2,
  speaking: 3,
}

const vertexShader = /* glsl */ `
  uniform float uTime;
  uniform sampler2D uFrequencyData;
  uniform int uState;
  uniform float uVolume;

  varying float vDisplacement;
  varying vec3 vNormal;
  varying vec3 vViewPosition;

  void main() {
    vNormal = normalize(normalMatrix * normal);

    // Map vertex position to frequency bin using spherical coordinates
    vec3 pos = position;
    float theta = atan(pos.z, pos.x); // -PI to PI
    float phi = acos(clamp(pos.y / length(pos), -1.0, 1.0)); // 0 to PI
    float freqIndex = (theta + 3.14159) / (2.0 * 3.14159); // 0 to 1
    float freqValue = texture2D(uFrequencyData, vec2(freqIndex, 0.5)).r;

    float displacement = 0.0;

    if (uState == 0) {
      // Idle: gentle undulation
      displacement = 0.03 * sin(phi * 5.0 + uTime * 0.8)
                   + 0.02 * sin(theta * 3.0 + uTime * 1.2)
                   + 0.015 * sin(phi * 8.0 + theta * 6.0 + uTime * 0.5);
    } else if (uState == 1) {
      // Listening: spikes from mic frequency
      displacement = freqValue * 0.35 * (0.5 + 0.5 * uVolume)
                   + 0.02 * sin(phi * 4.0 + uTime);
    } else if (uState == 2) {
      // Processing: animated rotating wave
      float wave = sin(phi * 6.0 + theta * 2.0 - uTime * 3.0);
      float wave2 = cos(phi * 3.0 - theta * 4.0 + uTime * 2.0);
      displacement = 0.12 * wave * wave
                   + 0.06 * wave2 * wave2
                   + 0.03 * sin(uTime * 4.0);
    } else if (uState == 3) {
      // Speaking: spikes from playback audio
      displacement = freqValue * 0.3 * (0.6 + 0.4 * uVolume)
                   + 0.04 * sin(phi * 3.0 + uTime * 1.5);
    }

    vDisplacement = displacement;

    vec3 newPosition = position + normal * displacement;
    vec4 mvPosition = modelViewMatrix * vec4(newPosition, 1.0);
    vViewPosition = -mvPosition.xyz;
    gl_Position = projectionMatrix * mvPosition;
  }
`

const fragmentShader = /* glsl */ `
  uniform float uTime;
  uniform int uState;
  uniform float uVolume;

  varying float vDisplacement;
  varying vec3 vNormal;
  varying vec3 vViewPosition;

  void main() {
    // Fresnel rim effect
    vec3 viewDir = normalize(vViewPosition);
    float fresnel = 1.0 - abs(dot(viewDir, vNormal));
    fresnel = pow(fresnel, 2.5);

    // Base color: cyan
    vec3 baseColor = vec3(0.0, 0.9, 1.0);

    // Processing state: add amber tint
    if (uState == 2) {
      baseColor = mix(baseColor, vec3(1.0, 0.85, 0.3), 0.3 + 0.1 * sin(uTime * 2.0));
    }

    // Spike tips glow brighter
    float tipGlow = smoothstep(0.05, 0.25, vDisplacement);
    vec3 color = baseColor * (0.3 + tipGlow * 0.7);

    // Fresnel rim glow
    color += baseColor * fresnel * 0.6;

    // Overall brightness boost when active
    float brightness = 0.8;
    if (uState == 1 || uState == 3) {
      brightness += uVolume * 0.4;
    }

    float alpha = 0.85 + fresnel * 0.15 + tipGlow * 0.1;

    gl_FragColor = vec4(color * brightness, alpha);
  }
`

interface Props {
  state: JarvisState
}

export default function SpikedSphere({ state }: Props) {
  const meshRef = useRef<THREE.Mesh>(null)
  const freqBuffer = useRef(new Uint8Array(FREQ_BIN_COUNT))

  const dataTexture = useMemo(() => {
    const data = new Uint8Array(FREQ_BIN_COUNT * 4)
    const tex = new THREE.DataTexture(data, FREQ_BIN_COUNT, 1, THREE.RGBAFormat)
    tex.needsUpdate = true
    return tex
  }, [])

  const uniforms = useMemo(
    () => ({
      uTime: { value: 0 },
      uFrequencyData: { value: dataTexture },
      uState: { value: 0 },
      uVolume: { value: 0 },
    }),
    [dataTexture]
  )

  useFrame((_, delta) => {
    if (!meshRef.current) return

    const mat = meshRef.current.material as THREE.ShaderMaterial

    // Update time
    mat.uniforms.uTime.value += delta

    // Update state
    mat.uniforms.uState.value = STATE_MAP[state]

    // Read frequency data
    getFrequencyData(freqBuffer.current)

    // Calculate average volume (0-1)
    let sum = 0
    for (let i = 0; i < freqBuffer.current.length; i++) {
      sum += freqBuffer.current[i]
    }
    mat.uniforms.uVolume.value = sum / (freqBuffer.current.length * 255)

    // Update data texture
    const texData = dataTexture.image.data as Uint8Array
    for (let i = 0; i < FREQ_BIN_COUNT; i++) {
      const v = freqBuffer.current[i]
      texData[i * 4] = v
      texData[i * 4 + 1] = v
      texData[i * 4 + 2] = v
      texData[i * 4 + 3] = 255
    }
    dataTexture.needsUpdate = true

    // Slow rotation
    meshRef.current.rotation.y += delta * 0.15
  })

  return (
    <mesh ref={meshRef}>
      <icosahedronGeometry args={[1, 5]} />
      <shaderMaterial
        uniforms={uniforms}
        vertexShader={vertexShader}
        fragmentShader={fragmentShader}
        transparent
        blending={THREE.AdditiveBlending}
        depthWrite={false}
      />
    </mesh>
  )
}
