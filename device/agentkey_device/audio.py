from __future__ import annotations

import subprocess
import wave
from datetime import UTC, datetime
from pathlib import Path


SAMPLE_RATE = 16_000
SAMPLE_WIDTH_BYTES = 2
CHANNELS = 1


def timestamped_audio_path(recordings_dir: Path, suffix: str = "wav") -> Path:
    recordings_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    return recordings_dir / f"agentkey-{stamp}.{suffix}"


def create_simulated_audio(path: Path, seconds: int = 1) -> Path:
    """Create a silent WAV file for backend/API development without hardware."""
    path.parent.mkdir(parents=True, exist_ok=True)
    frame_count = SAMPLE_RATE * seconds
    silence = b"\x00" * frame_count * SAMPLE_WIDTH_BYTES * CHANNELS

    with wave.open(str(path), "wb") as wav_file:
        wav_file.setnchannels(CHANNELS)
        wav_file.setsampwidth(SAMPLE_WIDTH_BYTES)
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(silence)

    return path


def record_with_arecord(path: Path, *, seconds: int, audio_device: str = "default") -> Path:
    """Record WAV audio through ALSA using arecord on Linux/Orange Pi."""
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "arecord",
            "-D",
            audio_device,
            "-f",
            "S16_LE",
            "-r",
            str(SAMPLE_RATE),
            "-c",
            str(CHANNELS),
            "-d",
            str(seconds),
            str(path),
        ],
        check=True,
    )
    return path
