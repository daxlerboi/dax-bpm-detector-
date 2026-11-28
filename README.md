# Dax BPM Detector

<p align="left">
  <img src="https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=white" alt="React 18" />
  <img src="https://img.shields.io/badge/Vite-6-646CFF?logo=vite&logoColor=white" alt="Vite 6" />
  <img src="https://img.shields.io/badge/TypeScript-5.6-3178C6?logo=typescript&logoColor=white" alt="TypeScript 5.6" />
  <img src="https://img.shields.io/badge/Python-3.10--3.12-3776AB?logo=python&logoColor=white" alt="Python 3.10 to 3.12" />
  <img src="https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Librosa-Audio%20Analysis-FF6F00" alt="Librosa" />
  <img src="https://img.shields.io/badge/Pytest-Testing-0A9EDC?logo=pytest&logoColor=white" alt="Pytest" />
</p>

A full-stack BPM and musical-key analyzer built for music producers, DJs, and music enthusiasts. Upload a track to estimate its tempo, detect its likely major/minor key, view its Camelot code for harmonic mixing, inspect tempo estimates across sections, or use the built-in tap-tempo tool.

## Tech stack & tools

**Languages**
- TypeScript
- Python
- HTML5
- CSS3

**Frontend**
- React 18
- Vite 6
- TypeScript 5.6
- Lucide React for icons
- HTML5 Audio for in-browser playback
- Browser File API and object URLs for local file selection and preview

**Backend & API**
- Python 3.10–3.12
- FastAPI
- Uvicorn
- REST API using multipart file uploads
- python-multipart for upload handling
- python-dotenv for environment configuration

**Audio analysis & signal processing**
- Librosa for audio loading, onset analysis, beat tracking, tempo estimation, harmonic separation, and CQT/STFT chroma key analysis
- NumPy for numerical processing and aggregation
- SoundFile for audio file reading and writing
- FFmpeg (recommended) for broader audio codec support, especially MP3/M4A

**Testing**
- Pytest
- Synthetic metronome/click-track regression tests at known BPM values
- Silence-detection test

**Development & project tooling**
- npm for frontend dependencies and scripts
- Python venv and pip for backend dependencies
- Git and GitHub for version control and source hosting
- Vite development server and production build

**Architecture**
- React + TypeScript single-page frontend
- FastAPI backend for server-side audio analysis
- HTTP POST /api/analyze endpoint
- Configurable CORS, upload-size limit, and analysis-duration limit
- No database, API keys, or paid third-party API required

---

A full-stack BPM and musical-key detector built with **React + Vite + TypeScript** and **FastAPI + librosa**.

Upload an audio file to estimate its tempo (BPM), identify its likely musical key and Camelot code, inspect tempo/key alternatives, and use the built-in tap-tempo tool.

## Features
- Audio upload: WAV, MP3, FLAC, OGG, M4A/AAC (codec support depends on FFmpeg/libsndfile).
- Server-side BPM estimation combining librosa beat tracking with overlapping 30-second section tempograms.
- Musical-key estimation using harmonic/percussive separation, CQT chroma features, and Krumhansl-Kessler key profiles.
- Major/minor key result, Camelot wheel notation, alternative key estimates, and a separate heuristic key-confidence indicator.
- Leading/trailing silence trimming before tempo estimation.
- Robust median aggregation across track sections to reduce intro, breakdown, and outro bias.
- Section-level tempo estimates and a tempo-stability indicator.
- Half-time/double-time alternatives.
- Configurable analysis duration (10 minutes by default).
- Tap tempo with reset.
- Browser audio preview.
- File validation and configurable upload-size limit.
- Responsive dark interface.
- No API keys or database required.

> BPM detection is an estimate. Syncopation, sparse intros, breakdowns, tempo changes, swing, and half-time/double-time interpretations can affect results. Upload a representative section with a steady beat.

## Structure
```
dax-bpm-detector/
├── frontend/
│   ├── src/{components,services,types}/
│   ├── .env.example
│   └── package.json
├── backend/
│   ├── app/{routes,services}/
│   ├── .env.example
│   └── requirements.txt
├── .gitignore
├── .env.example
└── README.md
```

## Requirements
- Node.js 20+ and npm
- Python 3.10–3.12 recommended
- FFmpeg recommended for MP3/M4A and broad audio decoding

## Run locally

### 1. Backend
```bash
cd backend
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API: http://127.0.0.1:8000  
Health: http://127.0.0.1:8000/api/health  
Swagger docs: http://127.0.0.1:8000/docs

### 2. Frontend (second terminal)
```bash
cd frontend
npm install

# Copy .env.example to .env (Windows: copy .env.example .env)
cp .env.example .env
npm run dev
```
Open the Vite URL, normally http://localhost:5173.

## Environment

`frontend/.env`
```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

`backend/.env`
```env
MAX_UPLOAD_MB=40
MAX_ANALYSIS_SECONDS=600
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

No secrets are required. Real `.env` files are ignored by Git.

## Backend tests
Run from the `backend/` directory after installing requirements:
```bash
pytest -q
```
The regression suite generates known-tempo click tracks at 90, 100, 128, 140, and 174 BPM, plus a silence-rejection case. These tests validate synthetic steady rhythms; real mixed music should still be evaluated across genres and tempo changes.

## API
`POST /api/analyze` accepts multipart field `file` (WAV, MP3, FLAC, OGG, M4A, AAC; 40 MB default).

Example:
```bash
curl -X POST http://127.0.0.1:8000/api/analyze -F "file=@your-track.mp3"
```

## Deployment
Deploy frontend and backend as separate services:
1. Deploy `backend/` as a Python web service. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
2. Set backend `CORS_ORIGINS` to the deployed frontend origin(s), comma-separated.
3. Deploy `frontend/` as a static site. Build: `npm install && npm run build`; publish directory: `dist`.
4. Set `VITE_API_BASE_URL` to the public backend URL **before building** the frontend.

The FastAPI service must be running for uploaded-track analysis. Browser audio preview and tap tempo run client-side.

## Troubleshooting
- MP3/M4A decode errors: install FFmpeg and ensure it is on PATH, then restart backend.
- CORS errors: add the exact frontend origin to `CORS_ORIGINS`.
- Connection refused: verify FastAPI is running and `VITE_API_BASE_URL` is correct.
- Slow first analysis: librosa decoding/analysis may take time for long or high-resolution files.

## License
MIT
