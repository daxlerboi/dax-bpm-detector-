import numpy as np
import librosa


def analyze_audio(path: str) -> dict:
    """Estimate tempo and return a normalized analysis result."""
    try:
        y, sr = librosa.load(path, sr=22050, mono=True, duration=300)
    except Exception as exc:
        raise ValueError(
            "Audio decoding failed. Install FFmpeg for MP3/M4A support."
        ) from exc

    if y.size < sr * 3:
        raise ValueError("Audio is too short. Upload at least 3 seconds.")
    if not np.isfinite(y).all() or float(np.max(np.abs(y))) < 1e-5:
        raise ValueError("The audio appears silent or invalid.")

    onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=512)
    if onset_env.size < 8 or float(np.max(onset_env)) <= 0:
        raise ValueError("No clear rhythmic activity was detected.")

    tempo, beat_frames = librosa.beat.beat_track(
        onset_envelope=onset_env,
        sr=sr,
        hop_length=512,
        units="frames",
        trim=True,
    )
    bpm_value = float(np.asarray(tempo).reshape(-1)[0])

    if not np.isfinite(bpm_value) or bpm_value <= 0:
        ac = librosa.autocorrelate(
            onset_env, max_size=min(2000, len(onset_env) - 1)
        )
        min_lag = max(1, int((60 / 200) * sr / 512))
        max_lag = min(len(ac) - 1, int((60 / 55) * sr / 512))
        if max_lag <= min_lag:
            raise ValueError("Could not estimate a stable tempo.")
        lag = min_lag + int(np.argmax(ac[min_lag:max_lag + 1]))
        bpm_value = 60.0 * sr / (512 * lag)

    normalized = bpm_value
    while normalized < 70:
        normalized *= 2
    while normalized > 180:
        normalized /= 2

    beat_times = librosa.frames_to_time(beat_frames, sr=sr, hop_length=512)
    confidence = 0.5
    if len(beat_times) >= 4:
        intervals = np.diff(beat_times)
        mean_interval = float(np.mean(intervals))
        variability = float(np.std(intervals) / mean_interval) if mean_interval else 1.0
        regularity = max(0.0, min(1.0, 1.0 - variability * 2.0))
        count_factor = min(1.0, len(beat_times) / 24.0)
        confidence = 0.25 + 0.55 * regularity + 0.20 * count_factor

    alternatives = sorted({
        round(normalized / 2, 1),
        round(normalized, 1),
        round(normalized * 2, 1),
    })

    return {
        "duration_seconds": round(float(len(y) / sr), 2),
        "bpm": round(float(normalized), 1),
        "raw_bpm": round(float(bpm_value), 1),
        "confidence": round(float(max(0.0, min(1.0, confidence))), 2),
        "alternatives": alternatives,
        "method": "librosa onset strength + beat tracking",
        "note": "Confidence is a heuristic consistency score, not a statistical probability.",
    }
