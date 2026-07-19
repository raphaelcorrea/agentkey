from __future__ import annotations

import json
import shutil
import uuid
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class UploadError(RuntimeError):
    """Raised when an audio upload fails."""


def _multipart_body(audio_path: Path, *, device_id: str, boundary: str) -> bytes:
    audio_bytes = audio_path.read_bytes()
    parts = [
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="device_id"\r\n\r\n'
        f"{device_id}\r\n".encode(),
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{audio_path.name}"\r\n'
        "Content-Type: audio/wav\r\n\r\n".encode()
        + audio_bytes
        + b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ]
    return b"".join(parts)


def upload_audio(api_url: str, audio_path: Path, *, device_id: str, timeout: int = 30) -> dict[str, Any]:
    """Upload one audio file to the AgentKey API."""
    boundary = f"agentkey-{uuid.uuid4().hex}"
    body = _multipart_body(audio_path, device_id=device_id, boundary=boundary)
    request = Request(
        api_url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            content = response.read()
    except (HTTPError, URLError, TimeoutError) as exc:
        raise UploadError(str(exc)) from exc

    if not content:
        return {"status": "uploaded"}

    try:
        return json.loads(content.decode("utf-8"))
    except json.JSONDecodeError:
        return {"status": "uploaded", "raw_response": content.decode("utf-8", errors="replace")}


def queue_failed_upload(audio_path: Path, queue_dir: Path) -> Path:
    """Move an audio file to the offline queue for retry later."""
    queue_dir.mkdir(parents=True, exist_ok=True)
    queued_path = queue_dir / audio_path.name
    shutil.move(str(audio_path), queued_path)
    return queued_path
