from __future__ import annotations

import argparse
from pathlib import Path

from agentkey_device.api import UploadError, queue_failed_upload, upload_audio
from agentkey_device.audio import create_simulated_audio, record_with_arecord, timestamped_audio_path
from agentkey_device.config import DeviceConfig


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AgentKey device audio uploader")
    parser.add_argument("--api-url", required=True, help="Endpoint that receives multipart audio uploads")
    parser.add_argument("--device-id", default="agentkey-dev-001")
    parser.add_argument("--record-seconds", type=int, default=10)
    parser.add_argument("--audio-device", default="default")
    parser.add_argument("--recordings-dir", type=Path, default=Path("recordings"))
    parser.add_argument("--queue-dir", type=Path, default=Path("queue"))
    parser.add_argument("--simulate", action="store_true", help="Create a silent WAV instead of recording hardware audio")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config = DeviceConfig(
        api_url=args.api_url,
        device_id=args.device_id,
        recordings_dir=args.recordings_dir,
        queue_dir=args.queue_dir,
        record_seconds=args.record_seconds,
        audio_device=args.audio_device,
    )

    audio_path = timestamped_audio_path(config.recordings_dir)
    if args.simulate:
        create_simulated_audio(audio_path, seconds=1)
    else:
        record_with_arecord(audio_path, seconds=config.record_seconds, audio_device=config.audio_device)

    try:
        result = upload_audio(config.api_url, audio_path, device_id=config.device_id)
    except UploadError as exc:
        queued_path = queue_failed_upload(audio_path, config.queue_dir)
        print(f"Upload failed: {exc}. Queued file at {queued_path}")
        return 2

    print(f"Upload complete: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
