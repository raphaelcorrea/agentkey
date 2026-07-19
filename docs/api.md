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
./scripts/start_api.sh
```

Terminal 2:

```bash
./scripts/send_simulated_audio.sh
```

Para gravar com microfone real no Linux/Orange Pi, use:

```bash
./scripts/send_microphone_audio.sh 5
```


## Telinha para gravar no navegador

Com a API rodando, abra no navegador:

```text
http://127.0.0.1:8000/
```

Clique no botão de gravação, permita o uso do microfone e fale. Ao parar, a página envia o áudio para `POST /v1/audio`.

Quando o navegador suportar Web Speech API, a própria página tenta preencher `transcription_text` em português do Brasil e a API salva esse texto no JSON de metadados. Se o navegador não suportar transcrição, o áudio é salvo mesmo assim com `transcription_status` como `pending`.
