import { ChangeEvent, DragEvent, useEffect, useRef, useState } from 'react'
import { Activity, AudioLines, CheckCircle2, FileAudio, Music2, Upload, X, AlertCircle, LoaderCircle } from 'lucide-react'
import { analyzeTrack } from './services/api'
import type { AnalysisResult } from './types'
import TapTempo from './components/TapTempo'

const MAX_SIZE = 40 * 1024 * 1024
const ACCEPTED = ['.wav', '.mp3', '.flac', '.ogg', '.m4a', '.aac']

function formatDuration(seconds: number) {
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins}:${String(secs).padStart(2, '0')}`
}

export default function App() {
  const inputRef = useRef<HTMLInputElement>(null)
  const [file, setFile] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState('')
  const [result, setResult] = useState<AnalysisResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [dragging, setDragging] = useState(false)

  useEffect(() => {
    if (!file) { setPreviewUrl(''); return }
    const url = URL.createObjectURL(file)
    setPreviewUrl(url)
    return () => URL.revokeObjectURL(url)
  }, [file])

  const chooseFile = (selected?: File) => {
    if (!selected) return
    const ext = `.${selected.name.split('.').pop()?.toLowerCase() || ''}`
    if (!ACCEPTED.includes(ext)) {
      setError('Unsupported format. Choose WAV, MP3, FLAC, OGG, M4A or AAC.')
      return
    }
    if (selected.size > MAX_SIZE) {
      setError('This file is larger than 40 MB. Choose a smaller audio file.')
      return
    }
    setFile(selected)
    setResult(null)
    setError('')
  }

  const onInputChange = (event: ChangeEvent<HTMLInputElement>) => {
    chooseFile(event.target.files?.[0])
    event.target.value = ''
  }

  const onDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    setDragging(false)
    chooseFile(event.dataTransfer.files?.[0])
  }

  const detect = async () => {
    if (!file) return
    setLoading(true)
    setError('')
    setResult(null)
    try {
      setResult(await analyzeTrack(file))
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong during analysis.')
    } finally {
      setLoading(false)
    }
  }

  const clear = () => { setFile(null); setResult(null); setError('') }

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="#" aria-label="Dax BPM Detector home">
          <span className="brand-mark"><AudioLines size={21} /></span>
          <span>DAX<span className="brand-muted">/</span>BPM</span>
        </a>
        <div className="topbar-right"><span className="status-dot" /> AUDIO ANALYSIS STUDIO</div>
      </header>

      <section className="hero">
        <div className="hero-copy">
          <div className="pill"><Activity size={13} /> BUILT FOR MUSIC MAKERS</div>
          <h1>Find the pulse.<br /><span>Know your BPM + key.</span></h1>
          <p>Drop in a track to detect its tempo and musical key, with a Camelot code for harmonic mixing. Made for producers and DJs.</p>
        </div>
        <div className="hero-art" aria-hidden="true">
          <div className="orbit orbit-one" /><div className="orbit orbit-two" />
          <div className="sound-bars">{Array.from({ length: 31 }, (_, i) => <i key={i} style={{ height: `${18 + Math.abs(Math.sin(i * 0.72) * Math.cos(i * 0.2)) * 78}%` }} />)}</div>
          <div className="hero-disc"><Music2 size={34} /></div>
        </div>
      </section>

      <div className="workspace">
        <section className="main-panel">
          <div className="section-heading">
            <div><p className="eyebrow">01 / TRACK ANALYSIS</p><h2>Upload your audio</h2></div>
            <span className="format-label">MAX 40 MB</span>
          </div>

          <div
            className={`dropzone ${dragging ? 'dragging' : ''} ${file ? 'has-file' : ''}`}
            onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
            onDragLeave={() => setDragging(false)}
            onDrop={onDrop}
            onClick={() => !file && inputRef.current?.click()}
            role={file ? undefined : 'button'}
            tabIndex={file ? undefined : 0}
            onKeyDown={(e) => { if (!file && (e.key === 'Enter' || e.key === ' ')) inputRef.current?.click() }}
          >
            <input ref={inputRef} type="file" accept={ACCEPTED.join(',')} onChange={onInputChange} hidden />
            {file ? (
              <div className="selected-file">
                <div className="file-icon"><FileAudio size={25} /></div>
                <div className="file-info"><strong>{file.name}</strong><span>{(file.size / (1024 * 1024)).toFixed(2)} MB · Ready to analyze</span></div>
                <button className="icon-button remove-file" onClick={(e) => { e.stopPropagation(); clear() }} aria-label="Remove file"><X size={18} /></button>
              </div>
            ) : (
              <>
                <div className="upload-icon"><Upload size={25} /></div>
                <strong>Drop your track here</strong>
                <span>or <button className="browse-button" onClick={(e) => { e.stopPropagation(); inputRef.current?.click() }}>browse files</button> from your device</span>
                <small>WAV · MP3 · FLAC · OGG · M4A · AAC</small>
              </>
            )}
          </div>

          {previewUrl && <div className="audio-preview"><div className="preview-label"><AudioLines size={15} /> AUDIO PREVIEW</div><audio controls src={previewUrl} /></div>}

          <button className="analyze-button" disabled={!file || loading} onClick={detect}>
            {loading ? <><LoaderCircle className="spin" size={18} /> ANALYZING TRACK...</> : <><Activity size={18} /> DETECT BPM + KEY <span>↗</span></>}
          </button>

          {error && <div className="error-message"><AlertCircle size={17} /> {error}</div>}

          {result && (
            <section className="result-card" aria-live="polite">
              <div className="result-top"><div><p className="eyebrow">ANALYSIS COMPLETE</p><h2>Track analysis</h2></div><span className="success-tag"><CheckCircle2 size={14} /> COMPLETE</span></div>
              <div className="bpm-display"><strong>{result.bpm.toFixed(1)}</strong><span>BPM</span></div>
              <div className="key-result">
                <div className="key-main"><span>DETECTED MUSICAL KEY</span><strong>{result.key_name}</strong><small>{result.mode === "major" ? "Major scale" : result.mode === "minor" ? "Minor scale" : "Not enough harmonic data"}</small></div>
                <div className="camelot-badge"><span>CAMELOT</span><strong>{result.camelot}</strong><small>Harmonic mixing</small></div>
                <div className="key-confidence"><span>KEY CONFIDENCE*</span><strong>{Math.round(result.key_confidence * 100)}%</strong></div>
              </div>
              <div className="result-meta">
                <div><span>TRACK LENGTH</span><strong>{formatDuration(result.duration_seconds)}</strong></div>
                <div><span>TEMPO STABILITY*</span><strong>{Math.round((result.tempo_stability ?? result.confidence) * 100)}%</strong></div>
              </div>
              <div className="confidence-track"><i style={{ width: `${result.confidence * 100}%` }} /></div>
              <p className="alternative-title">ALTERNATIVE KEY ESTIMATES</p>
              <div className="alternatives">{result.key_alternatives.map((item) => <span key={item.key_name}>{item.key_name} <small>{item.camelot}</small></span>)}</div>
              <p className="alternative-title">HALF / DOUBLE-TIME OPTIONS</p>
              <div className="alternatives">{result.alternatives.map((bpm) => <span key={bpm} className={bpm === result.bpm ? 'active' : ''}>{bpm.toFixed(1)} <small>BPM</small></span>)}</div>
              {result.section_tempos && result.section_tempos.length > 0 && (
                <>
                  <p className="alternative-title">TEMPO BY TRACK SECTION</p>
                  <div className="alternatives">{result.section_tempos.map((bpm, index) => <span key={index}>{bpm.toFixed(1)} <small>BPM</small></span>)}</div>
                </>
              )}
              <p className="result-footnote">*Tempo stability and key confidence are heuristic indicators, not probabilities. {result.note} {result.key_note}</p>
            </section>
          )}
        </section>

        <aside className="side-column">
          <TapTempo />
          <section className="info-card">
            <div className="info-icon"><Activity size={19} /></div>
            <h3>How it works</h3>
            <p>The analyzer studies rhythmic patterns for BPM and harmonic pitch-class content for a likely musical key. The Camelot code helps you find harmonically compatible tracks.</p>
            <div className="info-divider" />
            <div className="info-row"><span>ENGINE</span><strong>Librosa · CQT</strong></div>
            <div className="info-row"><span>PROCESSING</span><strong>FastAPI</strong></div>
            <div className="info-row"><span>INTERFACE</span><strong>React + TS</strong></div>
          </section>
        </aside>
      </div>

      <footer><span>© {new Date().getFullYear()} DAX BPM DETECTOR</span><span>MADE FOR THE LOVE OF MUSIC <span className="footer-heart">♥</span></span></footer>
    </main>
  )
}
