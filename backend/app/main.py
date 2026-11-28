import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.analysis import router as analysis_router

load_dotenv()

app = FastAPI(
    title="Dax BPM & Key Detector API",
    description="Audio tempo and musical-key analysis powered by librosa.",
    version="1.0.0",
)

origins = [
    item.strip()
    for item in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if item.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(analysis_router, prefix="/api")


@app.get("/")
async def root():
    return {"name": "Dax BPM & Key Detector API", "docs": "/docs"}


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "dax-bpm-detector"}
