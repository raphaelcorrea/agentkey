from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from typing import ClassVar

from agentkey_device.api import UploadError, queue_failed_upload, upload_audio
from agentkey_device.audio import create_simulated_audio, timestamped_audio_path


class UploadHandler(BaseHTTPRequestHandler):
    uploads: ClassVar[list[bytes]] = []

    def do_POST(self) -> None:
        content_length = int(self.headers["Content-Length"])
        body = self.rfile.read(content_length)
        type(self).uploads.append(body)

        response = json.dumps({"status": "ok"}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def log_message(self, format: str, *args: object) -> None:
        return


class AgentKeyDeviceTests(unittest.TestCase):
    def test_create_simulated_audio_and_upload(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            audio_path = create_simulated_audio(timestamped_audio_path(tmp_path), seconds=1)
            self.assertTrue(audio_path.exists())
            self.assertGreater(audio_path.stat().st_size, 44)

            UploadHandler.uploads = []
            server = ThreadingHTTPServer(("127.0.0.1", 0), UploadHandler)
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()

            try:
                url = f"http://127.0.0.1:{server.server_port}/v1/audio"
                result = upload_audio(url, audio_path, device_id="test-device")
            finally:
                server.shutdown()
                server.server_close()

            self.assertEqual(result, {"status": "ok"})
            self.assertTrue(UploadHandler.uploads)
            self.assertIn(b'name="device_id"', UploadHandler.uploads[0])
            self.assertIn(b"test-device", UploadHandler.uploads[0])
            self.assertIn(b'name="file"', UploadHandler.uploads[0])

    def test_failed_upload_can_be_queued(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            audio_path = create_simulated_audio(timestamped_audio_path(tmp_path / "recordings"), seconds=1)

            with self.assertRaises(UploadError):
                upload_audio("http://127.0.0.1:9/v1/audio", audio_path, device_id="test-device", timeout=1)

            queued_path = queue_failed_upload(audio_path, tmp_path / "queue")
            self.assertTrue(queued_path.exists())
            self.assertFalse(audio_path.exists())

    def test_module_runs_in_simulation_mode_and_queues_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            recordings_dir = tmp_path / "recordings"
            queue_dir = tmp_path / "queue"
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "agentkey_device",
                    "--simulate",
                    "--api-url",
                    "http://127.0.0.1:9/v1/audio",
                    "--recordings-dir",
                    str(recordings_dir),
                    "--queue-dir",
                    str(queue_dir),
                ],
                check=False,
                cwd=Path(__file__).resolve().parents[1],
                text=True,
                capture_output=True,
            )

            self.assertEqual(result.returncode, 2)
            self.assertIn("Queued file", result.stdout)
            self.assertTrue(list(queue_dir.glob("*.wav")))


if __name__ == "__main__":
    unittest.main()
