import numpy as np
import pytest
import soundfile as sf
import librosa

from app.services.bpm import analyze_audio


@pytest.mark.parametrize("expected_bpm", [90, 100, 128, 140, 174])
def test_detects_steady_click_track_tempo(tmp_path, expected_bpm):
    """Synthetic metronome tracks provide known-tempo regression fixtures."""
    sample_rate = 22050
    duration = 45
    beat_times = np.arange(0, duration, 60.0 / expected_bpm)
    audio = librosa.clicks(
        times=beat_times,
        sr=sample_rate,
        length=duration * sample_rate,
        click_freq=1400,
        click_duration=0.025,
    )
    audio = audio.astype(np.float32)
    audio_path = tmp_path / f"click-{expected_bpm}.wav"
    sf.write(audio_path, audio, sample_rate)

    result = analyze_audio(str(audio_path))

    # Allow small estimation error while catching octave and gross tempo errors.
    assert abs(result["bpm"] - expected_bpm) <= 3.0
    assert 0.0 <= result["confidence"] <= 1.0
    assert len(result["section_tempos"]) >= 1


def test_rejects_silent_audio(tmp_path):
    audio_path = tmp_path / "silence.wav"
    sf.write(audio_path, np.zeros(8 * 22050, dtype=np.float32), 22050)

    with pytest.raises(ValueError, match="silent or invalid"):
        analyze_audio(str(audio_path))
