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

Você pode desenvolver e testar o fluxo principal em qualquer computador com Python 3.11+. Para evitar diferenças entre Bash e PowerShell, use o script `run_agentkey_device.py` dentro da pasta `device/`.

### Windows PowerShell

```powershell
cd device
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python run_agentkey_device.py --simulate --api-url http://localhost:8000/v1/audio
```

### Linux/macOS

```bash
cd device
python -m venv .venv
source .venv/bin/activate
python run_agentkey_device.py --simulate --api-url http://localhost:8000/v1/audio
```

O modo `--simulate` cria um arquivo de áudio falso e tenta enviar para a API configurada. Isso permite desenvolver o backend antes do hardware chegar. Se a API estiver desligada, o agente retorna código `2` e move o áudio para a pasta `queue/`.

## Testes

Depois de ativar o ambiente virtual, rode:

```bash
python -m unittest discover -s tests
```
