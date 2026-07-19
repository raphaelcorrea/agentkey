from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


@dataclass(frozen=True)
class ApiConfig:
    host: str = "127.0.0.1"
    port: int = 8000
    upload_dir: Path = Path("data/uploads")


class MultipartError(ValueError):
    """Raised when a multipart request cannot be parsed."""


def parse_options(header_value: str) -> tuple[str, dict[str, str]]:
    parts = [part.strip() for part in header_value.split(";")]
    value = parts[0].lower()
    options: dict[str, str] = {}
    for part in parts[1:]:
        if "=" not in part:
            continue
        key, raw_value = part.split("=", 1)
        options[key.strip().lower()] = raw_value.strip().strip('"')
    return value, options


def parse_content_disposition(header_block: bytes) -> dict[str, str]:
    for raw_line in header_block.decode("utf-8", errors="replace").split("\r\n"):
        if not raw_line.lower().startswith("content-disposition:"):
            continue
        _, value = raw_line.split(":", 1)
        _, options = parse_options(value.strip())
        return options
    return {}


def parse_multipart_form_data(content_type: str, body: bytes) -> tuple[dict[str, str], dict[str, tuple[str, bytes]]]:
    media_type, options = parse_options(content_type)
    boundary = options.get("boundary")
    if media_type != "multipart/form-data" or not boundary:
        raise MultipartError("Expected multipart/form-data with boundary")

    delimiter = f"--{boundary}".encode()
    fields: dict[str, str] = {}
    files: dict[str, tuple[str, bytes]] = {}

    for raw_part in body.split(delimiter):
        part = raw_part.strip()
        if not part or part == b"--":
            continue
        if part.endswith(b"--"):
            part = part[:-2].strip()
        if b"\r\n\r\n" not in part:
            continue

        header_block, value = part.split(b"\r\n\r\n", 1)
        value = value.rstrip(b"\r\n")
        disposition = parse_content_disposition(header_block)
        name = disposition.get("name")
        if not name:
            continue

        filename = disposition.get("filename")
        if filename:
            files[name] = (Path(filename).name, value)
        else:
            fields[name] = value.decode("utf-8", errors="replace")

    return fields, files


def json_bytes(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")


def save_audio_upload(upload_dir: Path, *, device_id: str, filename: str, audio_bytes: bytes) -> tuple[Path, Path]:
    upload_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    safe_device_id = "".join(char if char.isalnum() or char in "-_." else "-" for char in device_id)
    safe_filename = Path(filename).name or "audio.wav"
    stored_name = f"{stamp}-{safe_device_id}-{safe_filename}"
    audio_path = upload_dir / stored_name
    metadata_path = upload_dir / f"{stored_name}.json"

    audio_path.write_bytes(audio_bytes)
    metadata_path.write_text(
        json.dumps(
            {
                "device_id": device_id,
                "original_filename": filename,
                "stored_filename": audio_path.name,
                "received_at": stamp,
                "size_bytes": len(audio_bytes),
                "transcription_status": "pending",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return audio_path, metadata_path


def make_handler(config: ApiConfig) -> type[BaseHTTPRequestHandler]:
    class AgentKeyApiHandler(BaseHTTPRequestHandler):
        def _send_json(self, status_code: int, payload: dict[str, Any]) -> None:
            body = json_bytes(payload)
            self.send_response(status_code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path == "/health":
                self._send_json(200, {"status": "ok"})
                return
            self._send_json(404, {"error": "not_found"})

        def do_POST(self) -> None:
            path = urlparse(self.path).path
            if path != "/v1/audio":
                self._send_json(404, {"error": "not_found"})
                return

            content_type = self.headers.get("Content-Type", "")
            content_length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(content_length)

            try:
                fields, files = parse_multipart_form_data(content_type, body)
            except MultipartError as exc:
                self._send_json(400, {"error": "invalid_multipart", "message": str(exc)})
                return

            device_id = fields.get("device_id", "unknown-device")
            uploaded_file = files.get("file")
            if uploaded_file is None:
                self._send_json(400, {"error": "missing_file", "message": "Expected multipart field named 'file'"})
                return

            filename, audio_bytes = uploaded_file
            audio_path, metadata_path = save_audio_upload(
                config.upload_dir,
                device_id=device_id,
                filename=filename,
                audio_bytes=audio_bytes,
            )
            self._send_json(
                201,
                {
                    "status": "received",
                    "device_id": device_id,
                    "audio_path": str(audio_path),
                    "metadata_path": str(metadata_path),
                    "size_bytes": len(audio_bytes),
                    "transcription_status": "pending",
                },
            )

        def log_message(self, format: str, *args: object) -> None:
            print(f"{self.address_string()} - {format % args}")

    return AgentKeyApiHandler


def run_server(config: ApiConfig) -> None:
    handler = make_handler(config)
    server = ThreadingHTTPServer((config.host, config.port), handler)
    print(f"AgentKey API listening on http://{config.host}:{config.port}")
    print(f"Uploads will be saved to {config.upload_dir.resolve()}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down AgentKey API")
    finally:
        server.server_close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the minimal AgentKey prototype API")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--upload-dir", type=Path, default=Path("data/uploads"))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    run_server(ApiConfig(host=args.host, port=args.port, upload_dir=args.upload_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
