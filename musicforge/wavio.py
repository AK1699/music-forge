"""Dependency-free WAV helpers (stdlib `wave` only). 16-bit signed PCM, mono."""

import wave
from pathlib import Path


def write_silence(path, seconds, sample_rate):
    """Write `seconds` of 16-bit mono silence to `path`. Returns frame count."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    frames = max(1, int(round(seconds * sample_rate)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes(b"\x00\x00" * frames)
    return frames


def duration_seconds(path):
    with wave.open(str(path), "rb") as w:
        rate = w.getframerate()
        return w.getnframes() / float(rate) if rate else 0.0
