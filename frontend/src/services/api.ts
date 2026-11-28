import type { AnalysisResult } from '../types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

export async function analyzeTrack(file: File): Promise<AnalysisResult> {
  const formData = new FormData()
  formData.append('file', file)

  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}/api/analyze`, {
      method: 'POST',
      body: formData,
    })
  } catch {
    throw new Error('Could not reach the analysis server. Start FastAPI and check VITE_API_BASE_URL.')
  }

  const payload = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(payload.detail || `Analysis failed (${response.status}).`)
  return payload as AnalysisResult
}
