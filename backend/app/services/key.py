import librosa
import numpy as np

SAMPLE_RATE = 22050
HOP_LENGTH = 512

PITCH_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# Krumhansl-Kessler tonal profiles, ordered from tonic through the chromatic scale.
MAJOR_PROFILE = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR_PROFILE = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])

# Camelot wheel positions: major keys are B, minor keys are A.
CAMELOT_MAJOR = {
    "C": "8B", "C#": "3B", "D": "10B", "D#": "5B",
    "E": "12B", "F": "7B", "F#": "2B", "G": "9B",
    "G#": "4B", "A": "11B", "A#": "6B", "B": "1B",
}
CAMELOT_MINOR = {
    "C": "5A", "C#": "12A", "D": "7A", "D#": "2A",
    "E": "9A", "F": "4A", "F#": "11A", "G": "6A",
    "G#": "1A", "A": "8A", "A#": "3A", "B": "10A",
}


def _unknown_key(note: str = "Not enough harmonic information for a reliable key estimate.") -> dict:
    return {
        "key": None,
        "mode": "unknown",
        "key_name": "Unknown",
        "camelot": "—",
        "key_confidence": 0.0,
        "key_alternatives": [],
        "key_method": f"harmonic {chroma_method} chroma + Krumhansl-Kessler profiles",
        "key_note": note,
    }


def _correlation(profile: np.ndarray, chroma: np.ndarray) -> float:
    if np.std(profile) == 0 or np.std(chroma) == 0:
        return 0.0
    value = float(np.corrcoef(profile, chroma)[0, 1])
    return value if np.isfinite(value) else 0.0


def analyze_key(y: np.ndarray, sr: int = SAMPLE_RATE) -> dict:
    """Estimate global musical key using harmonic chroma and Krumhansl profiles.

    This is a heuristic estimate. Tracks with little harmonic content, modal
    harmony, detuning, or frequent key changes can produce ambiguous results.
    """
    if y.size < sr * 5 or not np.isfinite(y).all():
        return _unknown_key("Not enough valid audio for musical-key analysis.")

    try:
        harmonic, _ = librosa.effects.hpss(y)
        chroma_method = "CQT"
        try:
            chroma = librosa.feature.chroma_cqt(
                y=harmonic,
                sr=sr,
                hop_length=HOP_LENGTH,
                fmin=librosa.note_to_hz("C1"),
                n_chroma=12,
            )
        except Exception:
            # STFT chroma is a lower-cost fallback for unusual or difficult audio.
            chroma_method = "STFT fallback"
            chroma = librosa.feature.chroma_stft(
                y=harmonic,
                sr=sr,
                hop_length=HOP_LENGTH,
                n_chroma=12,
            )
    except Exception:
        return _unknown_key()

    chroma_mean = np.mean(chroma, axis=1)
    total = float(np.sum(chroma_mean))
    if not np.isfinite(chroma_mean).all() or total <= 1e-8:
        return _unknown_key()
    chroma_mean = chroma_mean / total

    candidates = []
    for root, pitch in enumerate(PITCH_NAMES):
        candidates.append({
            "key": pitch,
            "mode": "major",
            "name": f"{pitch} major",
            "camelot": CAMELOT_MAJOR[pitch],
            "score": _correlation(np.roll(MAJOR_PROFILE, root), chroma_mean),
        })
        candidates.append({
            "key": pitch,
            "mode": "minor",
            "name": f"{pitch} minor",
            "camelot": CAMELOT_MINOR[pitch],
            "score": _correlation(np.roll(MINOR_PROFILE, root), chroma_mean),
        })

    candidates.sort(key=lambda item: item["score"], reverse=True)
    best = candidates[0]
    second_score = candidates[1]["score"]
    margin = max(0.0, best["score"] - second_score)
    confidence = min(1.0, margin / 0.18)

    return {
        "key": best["key"],
        "mode": best["mode"],
        "key_name": best["name"],
        "camelot": best["camelot"],
        "key_confidence": round(float(confidence), 2),
        "key_alternatives": [
            {
                "key_name": item["name"],
                "camelot": item["camelot"],
                "score": round(float(item["score"]), 3),
            }
            for item in candidates[1:4]
        ],
        "key_method": "harmonic CQT chroma + Krumhansl-Kessler profiles",
        "key_note": (
            "Key confidence is a heuristic ranking margin, not a probability. "
            "Sparse harmony, modal music, detuning, and key changes can make "
            "the estimated global key ambiguous."
        ),
    }
}
