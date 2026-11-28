export interface AnalysisResult {
  filename: string
  duration_seconds: number
  bpm: number
  raw_bpm: number
  confidence: number
  alternatives: number[]
  method: string
  note: string
}
