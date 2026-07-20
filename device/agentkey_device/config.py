from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DeviceConfig:
    api_url: str
    device_id: str = "agentkey-dev-001"
    recordings_dir: Path = Path("recordings")
    queue_dir: Path = Path("queue")
    record_seconds: int = 10
    audio_device: str = "default"
