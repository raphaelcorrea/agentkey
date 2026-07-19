# API local do AgentKey

Esta API mínima existe para o protótipo local. Ela ainda não faz transcrição nem IA. Ela recebe o áudio enviado pelo dispositivo e salva o arquivo em disco com um JSON de metadados.

## Rodar a API

```bash
cd services/api
python3 run_api.py --host 127.0.0.1 --port 8000
```

## Testar saúde

```bash
curl http://127.0.0.1:8000/health
```

Resposta esperada:

```json
{
  "status": "ok"
}
```

## Endpoint de áudio

```http
POST /v1/audio
Content-Type: multipart/form-data
```

Campos esperados:

- `device_id`: identificador da Orange Pi ou do protótipo.
- `file`: arquivo de áudio WAV enviado pelo agente.

Resposta de sucesso:

```json
{
  "status": "received",
  "device_id": "agentkey-dev-001",
  "audio_path": "data/uploads/...wav",
  "metadata_path": "data/uploads/...wav.json",
  "size_bytes": 32044,
  "transcription_status": "pending"
}
```

## Rodar junto com o agente do dispositivo

Terminal 1:

```bash
cd services/api
python3 run_api.py --host 127.0.0.1 --port 8000
```

Terminal 2:

```bash
cd device
source .venv/bin/activate
PYTHONPATH=. python3 -m agentkey_device --simulate --api-url http://127.0.0.1:8000/v1/audio
```
