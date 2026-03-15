import { Activity } from 'lucide-react'
import type { PipelineTrace } from '../types'
import TraceStepCard from './TraceStepCard'

interface Props {
  trace: PipelineTrace | null
  isConnected: boolean
}

function formatTimestamp(iso: string): string {
  try {
    const d = new Date(iso)
    return d.toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: false,
    })
  } catch {
    return iso
  }
}

function formatDuration(ms: number): string {
  if (ms < 1000) return `${Math.round(ms)}ms`
  return `${(ms / 1000).toFixed(2)}s`
}

export default function DebugPanel({ trace, isConnected }: Props) {
  return (
    <>
      {/* Header */}
      <div className="debug-header">
        <div className="dot" />
        <span>Pipeline Trace</span>
        <div style={{ flex: 1 }} />
        <div className="flex items-center gap-1.5">
          <div className={`connection-dot ${isConnected ? 'online' : 'offline'}`} />
          <span style={{ fontSize: '0.6rem', letterSpacing: '0.1em' }}>
            {isConnected ? 'ONLINE' : 'OFFLINE'}
          </span>
        </div>
      </div>

      {trace ? (
        <>
          {/* Pipeline metadata */}
          <div className="pipeline-meta">
            <div className="meta-chip">
              <span className="label">ID</span>
              <span className="value">{trace.request_id}</span>
            </div>
            <div className="meta-chip">
              <span className="label">Duration</span>
              <span className="value">{formatDuration(trace.total_duration_ms)}</span>
            </div>
            <div className="meta-chip">
              <span className="label">Started</span>
              <span className="value">{formatTimestamp(trace.started_at)}</span>
            </div>
            <div className="meta-chip">
              <span className="label">Steps</span>
              <span className="value">{trace.steps.length}</span>
            </div>
          </div>

          {/* Timeline */}
          <div className="trace-timeline">
            {trace.steps.map((step, i) => (
              <TraceStepCard
                key={`${step.name}-${i}`}
                step={step}
                totalDuration={trace.total_duration_ms}
              />
            ))}
          </div>
        </>
      ) : (
        <div className="empty-state">
          <Activity size={48} strokeWidth={1} />
          <p>Send a message to see the pipeline trace</p>
        </div>
      )}
    </>
  )
}
