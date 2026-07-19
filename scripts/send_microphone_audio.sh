#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export PYTHONPATH="$ROOT_DIR/device"
python3 -m agentkey_device \
  --api-url http://127.0.0.1:8000/v1/audio \
  --record-seconds "${1:-5}" \
  --recordings-dir device/recordings \
  --queue-dir device/queue
