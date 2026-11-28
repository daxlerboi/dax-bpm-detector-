import { useCallback, useEffect, useRef, useState } from 'react'
import { RotateCcw, Hand } from 'lucide-react'

export default function TapTempo() {
  const [bpm, setBpm] = useState<number | null>(null)
  const [tapCount, setTapCount] = useState(0)
  const taps = useRef<number[]>([])
  const resetTimer = useRef<number | undefined>(undefined)

  const reset = useCallback(() => {
    taps.current = []
    setBpm(null)
    setTapCount(0)
    if (resetTimer.current) window.clearTimeout(resetTimer.current)
  }, [])

  const tap = () => {
    const now = performance.now()
    const previous = taps.current[taps.current.length - 1]
    if (previous && now - previous > 2500) taps.current = []
    taps.current.push(now)
    if (taps.current.length > 9) taps.current.shift()
    setTapCount(taps.current.length)

    if (taps.current.length >= 2) {
      const intervals = taps.current.slice(1).map((time, index) => time - taps.current[index])
      const sorted = [...intervals].sort((a, b) => a - b)
      const median = sorted[Math.floor(sorted.length / 2)]
      const estimate = 60000 / median
      setBpm(estimate >= 30 && estimate <= 300 ? Math.round(estimate * 10) / 10 : null)
    }

    if (resetTimer.current) window.clearTimeout(resetTimer.current)
    resetTimer.current = window.setTimeout(reset, 3000)
  }

  useEffect(() => () => {
    if (resetTimer.current) window.clearTimeout(resetTimer.current)
  }, [])

  return (
    <section className="tap-card">
      <div className="section-heading">
        <div><p className="eyebrow">QUICK TOOL</p><h2>Tap tempo</h2></div>
        <button className="icon-button" onClick={reset} aria-label="Reset tap tempo"><RotateCcw size={17} /></button>
      </div>
      <button className="tap-button" onClick={tap}>
        <Hand size={23} /><span>TAP</span><small>Tap along to the beat</small>
      </button>
      <div className="tap-result">
        <strong>{bpm ? bpm.toFixed(1) : '—'}</strong><span>BPM</span>
        <small>{tapCount === 0 ? 'Waiting for taps' : `${tapCount} taps recorded`}</small>
      </div>
    </section>
  )
}
