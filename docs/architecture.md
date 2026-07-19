# Arquitetura do MVP

## Decisão principal

A Orange Pi Zero2 H616 será usada como dispositivo de captura e envio. O backend online será responsável por transcrição, IA, geração de documentos e organização de projetos.

## Fluxo inicial

```text
Usuário fala
  -> microfone USB ou I2S
  -> Orange Pi grava arquivo WAV
  -> Orange Pi envia via HTTP multipart
  -> API salva o áudio
  -> worker transcreve
  -> IA cria nota/resumo
  -> app Android sincroniza
```

## Responsabilidades da Orange Pi

- Conectar ao Wi-Fi.
- Capturar áudio.
- Enviar áudio para API.
- Manter fila local quando estiver offline.
- Futuramente ler botão físico e controlar LED de status.

## Responsabilidades do backend

- Receber uploads de áudio.
- Salvar áudio em storage.
- Executar transcrição.
- Criar notas e resumos com IA.
- Gerar PDF/DOCX.
- Indexar documentos para busca semântica.
- Sincronizar dados com o aplicativo Android.

## Estratégia de microfone

- MVP rápido: microfone USB plug-and-play.
- Versão compacta: microfone I2S INMP441, após validação do software.
