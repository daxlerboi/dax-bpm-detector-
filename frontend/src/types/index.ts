export interface KeyAlternative {
  key_name: string
  camelot: string
  score: number
}

export interface AnalysisResult {
  filename: string
  duration_seconds: number
  bpm: number
  raw_bpm: number
  confidence: number
  alternatives: number[]
  section_tempos?: number[]
  tempo_stability?: number
  key: string | null
  mode: 'major' | 'minor' | 'unknown'
  key_name: string
  camelot: string
  key_confidence: number
  key_alternatives: KeyAlternative[]
  key_method: string
  key_note: string
  method: string
  note: string
}
