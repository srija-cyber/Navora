import { useEffect, useState } from 'react'
import { api } from './api'
import './App.css'

const messages = {
  loading: 'Checking backend...',
  ready: 'Backend connected',
  failed: 'Backend unavailable',
}

export default function App() {
  const [status, setStatus] = useState<keyof typeof messages>('loading')
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    const { signal } = controller
    api.get<{ status: string }>('/health/ready', { signal })
      .then(({ data }) => {
        if (!signal.aborted) setStatus(data.status === 'ready' ? 'ready' : 'failed')
      })
      .catch(() => {
        if (!signal.aborted) setStatus('failed')
      })
    return () => controller.abort()
  }, [attempt])

  return (
    <main>
      <svg width="56" height="56" viewBox="0 0 56 56" aria-hidden="true">
        <rect width="56" height="56" rx="16" fill="#15584e" />
        <path d="M13 41V15L43 41V15" fill="none" stroke="#bdffb7" strokeWidth="5" />
      </svg>
      <h1>Navora</h1>
      <p>Delivery management &amp; route optimization</p>
      <div role="status" className={status}>{messages[status]}</div>
      {status === 'failed' && (
        <button onClick={() => {
          setStatus('loading')
          setAttempt(value => value + 1)
        }}>Try again</button>
      )}
    </main>
  )
}
