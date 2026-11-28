# Dax BPM Detector

A full-stack audio tempo detector built with **React + Vite + TypeScript** and **FastAPI + librosa**.

Upload an audio file to estimate its tempo (BPM), view a heuristic rhythm-confidence score, inspect half-time/double-time alternatives, and use the built-in tap-tempo tool.

## Features
- Audio upload: WAV, MP3, FLAC, OGG, M4A/AAC (codec support depends on FFmpeg/libsndfile).
- Server-side BPM estimation combining librosa beat tracking with overlapping 30-second section tempograms.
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
