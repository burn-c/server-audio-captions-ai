# Changelog

Todas as mudanças notáveis deste projeto são documentadas neste arquivo.

O formato é baseado no [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/)
e este projeto segue o [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Unreleased]

### Alterado

- Porta padrão passa de `5000` para `5001` (`CAPTIONS_PORT`, Dockerfile,
  Compose e healthcheck), evitando conflito com o AirPlay do macOS.

### Corrigido

- Áudio silencioso quando o Bark retornava amostras `float` com picos acima de
  `1.0` (comum no preset `v2/pt_speaker_8`): todo `float` normalizado agora é
  escalado para PCM 16-bit e limitado ao intervalo do `int16`.

## [0.1.0] - 2026-12-02

Primeira versão funcional do servidor de narração do Caption AI.

### Adicionado

- API HTTP com Flask para converter texto em áudio e servir os arquivos WAV
  gerados.
- Endpoint `POST /text_to_audio` compatível com o contrato do front-end
  (`[{ "url": "/audio/<uuid>.wav" }]`).
- Endpoint `GET /audio/<arquivo>` para download seguro dos áudios (sem path
  traversal).
- Endpoints `GET /` e `GET /health` para smoke test e monitoramento.
- Pipeline de text-to-speech com Bark (`suno/bark-small`) e preset de voz
  português (`v2/pt_speaker_8`).
- Carregamento lazy do modelo e cache global por par `(modelo, preset)`, com
  lock para evitar carregamentos concorrentes.
- Persistência dos samples como WAV PCM 16-bit com conversão de floats e
  normalização quando necessário.
- Configuração completa por variáveis de ambiente `CAPTIONS_*` (host, porta,
  modelo, voz, diretório de áudio, limites e CORS).
- Validação de payload com respostas JSON de erro para corpo inválido, texto
  vazio, texto acima do limite e corpo grande demais (`413`).
- Middleware de CORS configurável por lista de origens.
- Injeção de engine no `create_app`, permitindo testar a API sem carregar o
  modelo.
- Suíte de testes com pytest para configuração, persistência de áudio, rotas,
  validação e cache do pipeline (modelo mockado).
- Configuração de Ruff (lint e formatação) e pytest no `pyproject.toml`.
- `Dockerfile` multi-etapa com `uv`, `compose.yaml` com volume de áudio e cache
  do Hugging Face, `.dockerignore` e `.env.example`.
- Documentação do projeto no `README.md`.

### Segurança

- Bloqueio de path traversal no download de áudios.
- Limite de tamanho de corpo e de texto por requisição.
- `.env` e arquivos `.wav` ignorados pelo Git.
