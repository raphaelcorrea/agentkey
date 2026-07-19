# Troubleshooting

## `/usr/bin/python3: No module named agentkey_device`

Esse erro acontece quando o Python não encontra o pacote `agentkey_device`.

Use uma destas opções:

### Opção recomendada: scripts na raiz do projeto

Terminal 1:

```bash
./scripts/start_api.sh
```

Terminal 2:

```bash
./scripts/send_simulated_audio.sh
```

### Opção manual

Entre na pasta `device` e use `PYTHONPATH=.`:

```bash
cd device
PYTHONPATH=. python3 -m agentkey_device --simulate --api-url http://127.0.0.1:8000/v1/audio
```

Se você estiver na raiz do projeto, use `PYTHONPATH=device`:

```bash
PYTHONPATH=device python3 -m agentkey_device --simulate --api-url http://127.0.0.1:8000/v1/audio
```

## `run_api.py: error: unrecognized arguments: + PYTHONPATH=device ...`

A API é um servidor e fica rodando. Não junte o comando da API e o comando do dispositivo com `+`.

Use dois terminais:

Terminal 1:

```bash
./scripts/start_api.sh
```

Terminal 2:

```bash
./scripts/send_simulated_audio.sh
```

## `arecord: device_list:277: no soundcards found...`

Esse erro significa que o Linux não encontrou nenhum microfone/placa de áudio.

Em WSL, isso é comum: o Linux dentro do Windows pode não enxergar o microfone do notebook diretamente. Nesse caso, o modo simulado funciona, mas gravação real com `arecord` pode não funcionar até configurar áudio no WSL ou testar em Linux nativo/Orange Pi.

Para verificar dispositivos de captura:

```bash
arecord -l
```

Se nenhum dispositivo aparecer, teste por enquanto com:

```bash
./scripts/send_simulated_audio.sh
```

Quando estiver em Linux nativo ou na Orange Pi com microfone USB conectado, teste:

```bash
arecord -D default -f S16_LE -r 16000 -c 1 -d 5 teste.wav
```

Depois envie áudio real:

```bash
./scripts/send_microphone_audio.sh 5
```
