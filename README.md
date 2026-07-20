# AgentKey

Protótipo de chaveiro inteligente para captura de áudio e envio para uma API online, onde o backend executa transcrição, organização de notas e recursos de IA.

## Objetivo do MVP

O primeiro MVP não roda IA localmente na placa. A Orange Pi funciona como um dispositivo de captura:

1. Grava áudio a partir de um microfone.
2. Salva o arquivo localmente.
3. Envia o áudio para uma API via Wi-Fi.
4. Mantém uma fila local quando estiver offline.
5. Usa botão/LED futuramente para controlar gravação e status.

```text
Microfone -> Orange Pi -> Wi-Fi -> API -> Transcrição/IA -> App Android
```

## Componentes planejados

- Orange Pi Zero2 H616
- Fonte USB-C 5V/3A
- Cartão microSD 32GB ou 64GB
- Microfone USB para o MVP inicial
- Microfone I2S INMP441 para miniaturização futura
- Botão físico
- LED de status

## Estrutura

```text
device/                 Código que roda na Orange Pi
  agentkey_device/      Pacote Python do agente embarcado
  scripts/              Scripts auxiliares
  systemd/              Serviço para iniciar no boot
docs/                   Documentação técnica do projeto
```

## Desenvolvimento antes da placa chegar

Você pode desenvolver e testar o fluxo principal em qualquer computador Linux/macOS com Python 3.11+:

```bash
cd device
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m agentkey_device --simulate --api-url http://localhost:8000/v1/audio
```

O modo `--simulate` cria um arquivo de áudio falso e tenta enviar para a API configurada. Isso permite desenvolver o backend antes do hardware chegar.

## API local para testes

Antes de existir o backend completo com IA, você pode rodar uma API local mínima para receber os áudios do dispositivo. Use dois terminais separados.

Terminal 1:

```bash
./scripts/start_api.sh
```

Terminal 2:

```bash
./scripts/send_simulated_audio.sh
```

A API salva os áudios em `services/api/data/uploads/`. Veja detalhes em `docs/api.md` e solução de erros comuns em `docs/troubleshooting.md`.


## Gravar falando pelo navegador

Se você estiver no WSL e o `arecord` não enxergar o microfone do notebook, use a telinha web da API local:

```bash
./scripts/start_api.sh
```

Depois abra no navegador:

```text
http://127.0.0.1:8000/
```

Clique no botão, permita o microfone e fale. A página grava pelo navegador, envia para a API e tenta mostrar uma transcrição usando os recursos do próprio navegador quando disponíveis.
