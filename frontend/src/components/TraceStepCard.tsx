import { useState } from 'react'
import { ChevronRight } from 'lucide-react'
import type { TraceStep } from '../types'

interface Props {
  step: TraceStep
  totalDuration: number
}

function formatDuration(ms: number): string {
  if (ms < 1) return '<1ms'
  if (ms < 1000) return `${Math.round(ms)}ms`
  return `${(ms / 1000).toFixed(2)}s`
}

function durationClass(ms: number): string {
  if (ms === 0) return 'skip'
  if (ms < 200) return 'fast'
  if (ms < 1000) return 'mid'
  return 'slow'
}

function syntaxHighlight(json: string): string {
  return json.replace(
    /("(\\u[\da-fA-F]{4}|\\[^u]|[^\\"])*"(\s*:)?|\b(true|false|null)\b|-?\d+(?:\.\d*)?(?:[eE][+-]?\d+)?)/g,
    (match) => {
      let cls = 'json-number'
      if (/^"/.test(match)) {
        cls = /:$/.test(match) ? 'json-key' : 'json-string'
      } else if (/true|false/.test(match)) {
        cls = 'json-bool'
      } else if (/null/.test(match)) {
        cls = 'json-null'
      }
      return `<span class="${cls}">${match}</span>`
    }
  )
}

function JsonBlock({ data }: { data: Record<string, unknown> }) {
  if (!data || Object.keys(data).length === 0) return null
  const formatted = JSON.stringify(data, null, 2)
  return (
    <div
      className="detail-json"
      dangerouslySetInnerHTML={{ __html: syntaxHighlight(formatted) }}
    />
  )
}

export default function TraceStepCard({ step, totalDuration }: Props) {
  const [expanded, setExpanded] = useState(false)
  const durClass = durationClass(step.duration_ms)
  const barWidth = totalDuration > 0 ? (step.duration_ms / totalDuration) * 100 : 0

  const hasDetails =
    Object.keys(step.request_summary).length > 0 ||
    Object.keys(step.response_summary).length > 0 ||
    step.error ||
    step.endpoint !== ''

  const hasChildren = step.children && step.children.length > 0

  return (
    <div className="trace-step animate-in">
      <div className="step-header" onClick={() => setExpanded(!expanded)}>
        <div className={`step-dot ${step.status}`} />
        <span className="step-name">{step.name}</span>
        {step.service && step.service !== step.name && (
          <span className="step-service">{step.service}</span>
        )}
        <span className={`step-duration ${durClass}`}>
          {step.status === 'skipped' ? 'skipped' : formatDuration(step.duration_ms)}
        </span>
        {(hasDetails || hasChildren) && (
          <ChevronRight size={14} className={`step-chevron ${expanded ? 'open' : ''}`} />
        )}
      </div>

      {/* Duration bar */}
      {step.status !== 'skipped' && (
        <div className="duration-bar-container">
          <div
            className={`duration-bar ${durClass}`}
            style={{ width: `${Math.max(barWidth, 1)}%` }}
          />
        </div>
      )}

      {/* Expanded details */}
      {expanded && (
        <div className="step-details animate-in">
          {step.endpoint && step.endpoint !== 'internal' && step.endpoint !== '' && (
            <div className="step-endpoint">{step.endpoint}</div>
          )}

          {Object.keys(step.request_summary).length > 0 && (
            <div className="detail-section">
              <div className="detail-label">Request</div>
              <JsonBlock data={step.request_summary} />
            </div>
          )}

          {Object.keys(step.response_summary).length > 0 && (
            <div className="detail-section">
              <div className="detail-label">Response</div>
              <JsonBlock data={step.response_summary} />
            </div>
          )}

          {step.error && (
            <div className="detail-section">
              <div className="detail-label">Error</div>
              <div className="detail-error">{step.error}</div>
            </div>
          )}

          {/* Render children */}
          {hasChildren && (
            <div className="step-children">
              {step.children.map((child, i) => (
                <TraceStepCard
                  key={`${child.name}-${i}`}
                  step={child}
                  totalDuration={totalDuration}
                />
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
