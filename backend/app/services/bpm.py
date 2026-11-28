import os
from pathlib import Path

import librosa
import numpy as np

from app.services.key import analyze_key

SAMPLE_RATE = 22050
HOP_LENGTH = 256
MIN_BPM = 40.0
MAX_BPM = 240.0
DEFAULT_MAX_ANALYSIS_SECONDS = 600
WINDOW_SECONDS = 30
WINDOW_STEP_SECONDS = 15


def _as_float(value) -> float:
    return float(np.asarray(value).reshape(-1)[0])


def _normalize_tempo(bpm: float) -> float:
    """Map octave-equivalent tempos into a producer-friendly display range."""
    while bpm < 70:
        bpm *= 2
    while bpm > 180:
        bpm /= 2
    return bpm


def _estimate_window_tempo(onset: np.ndarray, sr: int) -> float | None:
    """Estimate a local tempo from one representative section."""
    if len(onset) < int(8 * sr / HOP_LENGTH):
        return None
    try:
        values = librosa.feature.tempo(
            onset_envelope=onset,
            sr=sr,
            hop_length=HOP_LENGTH,
            aggregate=np.median,
            max_tempo=MAX_BPM,
        )
        value = _as_float(values)
        if np.isfinite(value) and MIN_BPM <= value <= MAX_BPM:
            return _normalize_tempo(value)
    except (ValueError, FloatingPointError):
        pass
    return None


def _section_tempos(onset: np.ndarray, sr: int) -> list[float]:
    """Measure tempo in overlapping windows so intros/outros don't dominate."""
    frames_per_second = sr / HOP_LENGTH
    window = int(WINDOW_SECONDS * frames_per_second)
    step = int(WINDOW_STEP_SECONDS * frames_per_second)

    if len(onset) <= window:
        value = _estimate_window_tempo(onset, sr)
        return [value] if value is not None else []

    estimates: list[float] = []
    for start in range(0, len(onset) - window + 1, step):
        value = _estimate_window_tempo(onset[start : start + window], sr)
        if value is not None:
            estimates.append(value)

    # Include the ending section even when the step does not land on it.
    tail = onset[-window:]
    value = _estimate_window_tempo(tail, sr)
    if value is not None and (not estimates or abs(value - estimates[-1]) > 0.1):
        estimates.append(value)
    return estimates


def analyze_audio(path: str) -> dict:
    """Analyze a full track and combine global and section-level tempo estimates."""
    max_seconds = int(os.getenv("MAX_ANALYSIS_SECONDS", str(DEFAULT_MAX_ANALYSIS_SECONDS)))
    if max_seconds < 30:
        raise ValueError("MAX_ANALYSIS_SECONDS must be at least 30.")

    try:
        y, sr = librosa.load(
            path,
            sr=SAMPLE_RATE,
            mono=True,
            duration=max_seconds,
        )
    except Exception as exc:
        raise ValueError(
            "Audio decoding failed. Install FFmpeg for MP3/M4A support."
        ) from exc

    if y.size < sr * 5:
        raise ValueError("Audio is too short. Upload at least 5 seconds.")
    if not np.isfinite(y).all() or float(np.max(np.abs(y))) < 1e-5:
        raise ValueError("The audio appears silent or invalid.")

    # Trim leading/trailing silence for tempo estimation, but report the
    # decoded track duration so the result still describes the uploaded file.
    y_trimmed, _ = librosa.effects.trim(y, top_db=45)
    if y_trimmed.size < sr * 5:
        y_trimmed = y

    onset_env = librosa.onset.onset_strength(
        y=y_trimmed,
        sr=sr,
        hop_length=HOP_LENGTH,
        aggregate=np.median,
    )
    if onset_env.size < 8 or float(np.max(onset_env)) <= 0:
        raise ValueError("No clear rhythmic activity was detected.")

    # Global beat tracking is useful for beat placement; local tempograms
    # help avoid letting a long intro, breakdown, or outro skew the estimate.
    try:
        tracked_tempo, beat_frames = librosa.beat.beat_track(
            onset_envelope=onset_env,
            sr=sr,
            hop_length=HOP_LENGTH,
            start_bpm=120.0,
            tightness=100,
            trim=True,
            units="frames",
        )
        tracked_bpm = _as_float(tracked_tempo)
    except (ValueError, FloatingPointError):
        tracked_bpm = 0.0
        beat_frames = np.array([], dtype=int)

    section_values = _section_tempos(onset_env, sr)
    global_value = (
        _estimate_window_tempo(onset_env, sr)
        if len(onset_env) <= int(WINDOW_SECONDS * sr / HOP_LENGTH)
        else None
    )

    candidates = [value for value in section_values if np.isfinite(value)]
    if global_value is not None:
        candidates.append(global_value)
    if np.isfinite(tracked_bpm) and tracked_bpm > 0:
        candidates.append(_normalize_tempo(tracked_bpm))

    if not candidates:
        raise ValueError("Could not find a stable tempo. Try a section with a clearer beat.")

    # Median is resistant to a few misleading sections. Report the spread so
    # tempo changes can be distinguished from a consistently steady track.
    normalized = float(np.median(candidates))
    deviations = np.abs(np.asarray(candidates) - normalized)
    relative_spread = float(np.median(deviations) / max(normalized, 1.0))

    beat_times = librosa.frames_to_time(
        beat_frames,
        sr=sr,
        hop_length=HOP_LENGTH,
    )
    beat_regularity = 0.5
    if len(beat_times) >= 4:
        intervals = np.diff(beat_times)
        mean_interval = float(np.mean(intervals))
        if mean_interval > 0:
            cv = float(np.std(intervals) / mean_interval)
            beat_regularity = max(0.0, min(1.0, 1.0 - cv * 1.5))

    section_stability = max(0.0, min(1.0, 1.0 - relative_spread / 0.12))
    sample_factor = min(1.0, len(candidates) / 4.0)
    confidence = (
        0.55 * section_stability
        + 0.30 * beat_regularity
        + 0.15 * sample_factor
    )

    alternatives = sorted({
        round(normalized / 2, 1),
        round(normalized, 1),
        round(normalized * 2, 1),
    })

    key_result = analyze_key(y_trimmed, sr)

    return {
        **key_result,
        "duration_seconds": round(float(len(y) / sr), 2),
        "bpm": round(normalized, 1),
        "raw_bpm": round(float(tracked_bpm if tracked_bpm > 0 else normalized), 1),
        "confidence": round(float(max(0.0, min(1.0, confidence))), 2),
        "alternatives": alternatives,
        "section_tempos": [round(value, 1) for value in section_values],
        "tempo_stability": round(section_stability, 2),
        "method": "librosa beat tracking + overlapping section tempograms",
        "note": (
            "Confidence is a heuristic consistency score, not a statistical probability. "
            "Tempo stability compares estimates across track sections; tempo changes, "
            "sparse rhythms, swing, and half/double-time interpretations can affect it."
        ),
    }
