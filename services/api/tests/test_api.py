from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from agentkey_api.server import parse_multipart_form_data, save_audio_upload


class AgentKeyApiTests(unittest.TestCase):
    def test_parse_multipart_form_data(self) -> None:
        boundary = "agentkey-test"
        body = (
            f"--{boundary}\r\n"
            'Content-Disposition: form-data; name="device_id"\r\n\r\n'
            "device-001\r\n"
            f"--{boundary}\r\n"
            'Content-Disposition: form-data; name="file"; filename="audio.wav"\r\n'
            "Content-Type: audio/wav\r\n\r\n"
        ).encode("utf-8") + b"RIFFfakewav" + f"\r\n--{boundary}--\r\n".encode("utf-8")

        fields, files = parse_multipart_form_data(f"multipart/form-data; boundary={boundary}", body)

        self.assertEqual(fields["device_id"], "device-001")
        self.assertEqual(files["file"], ("audio.wav", b"RIFFfakewav"))

    def test_save_audio_upload_writes_audio_and_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            audio_path, metadata_path = save_audio_upload(
                Path(temp_dir),
                device_id="device/001",
                filename="audio.wav",
                audio_bytes=b"RIFFfakewav",
                transcription_text="teste de transcrição",
            )

            self.assertTrue(audio_path.exists())
            self.assertTrue(metadata_path.exists())
            self.assertEqual(audio_path.read_bytes(), b"RIFFfakewav")

            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            self.assertEqual(metadata["device_id"], "device/001")
            self.assertEqual(metadata["original_filename"], "audio.wav")
            self.assertEqual(metadata["size_bytes"], len(b"RIFFfakewav"))
            self.assertEqual(metadata["transcription_status"], "completed")
            self.assertEqual(metadata["transcription_text"], "teste de transcrição")


if __name__ == "__main__":
    unittest.main()
