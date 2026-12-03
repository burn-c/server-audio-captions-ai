<h1 align="center">🔊 Audio Captions AI</h1>

<h3 align="center">
Da legenda à voz — narração em segundos.
</h3>
<h5 align="center">
  Feito com Python | Flask | Transformers | Bark | uv
</h5>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white">
  <img alt="Transformers" src="https://img.shields.io/badge/Transformers-5-FFD21E?logo=huggingface&logoColor=0b0e14">
  <img alt="PyTorch" src="https://img.shields.io/badge/PyTorch-2.15-EE4C2C?logo=pytorch&logoColor=white">
  <img alt="uv" src="https://img.shields.io/badge/uv-0.13-DE5FE9?logo=uv&logoColor=white">
  <img alt="Version" src="https://img.shields.io/badge/version-0.1.0-10B981">
  <a href="https://www.linkedin.com/in/carlosoliveiradev/">
    <img alt="Made by Carlos Oliveira" src="https://img.shields.io/badge/made%20by-carlos%20oliveira-10B981">
  </a>
</p>

<p align="center">
  <a href="#-sobre">Sobre</a>&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;
  <a href="#-ecossistema-caption-ai">Ecossistema</a>&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;
  <a href="#-funcionalidades">Funcionalidades</a>&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;
  <a href="#-como-funciona">Como funciona</a>&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;
  <a href="#-como-executar">Como executar</a>&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;
  <a href="#-api">API</a>&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;
  <a href="#-tecnologias">Tecnologias</a>&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;
  <a href="#-changelog">Changelog</a>
</p>

---

## 💡 Sobre

**Audio Captions AI** é o serviço de text-to-speech do ecossistema **Caption AI**.
Ele recebe o texto de uma legenda e devolve a narração em áudio, usando o modelo
[Bark](https://huggingface.co/suno/bark-small) da Hugging Face rodando localmente
com PyTorch.

Junto com o [front-end de legendas](https://github.com/burn-c/front-captions-ai) e o
[serviço de tradução](https://github.com/burn-c/server-captions-ai), forma o fluxo completo:

> imagem → legenda em inglês → tradução para PT-BR → **narração em áudio**

O servidor expõe uma API HTTP mínima, compatível com o contrato já consumido pelo
front-end (`POST /text_to_audio` → `[{ "url": "/audio/xyz.wav" }]`), e serve os
arquivos WAV gerados. O modelo é carregado de forma **lazy** e mantido em cache
durante a vida do processo.

## 🌐 Ecossistema Caption AI

O projeto completo é dividido em três repositórios independentes:

| Repositório | Responsabilidade | Porta | Stack |
|---|---|---|---|
| [`front-captions-ai`](https://github.com/burn-c/front-captions-ai) | Interface web e legenda da imagem (image-to-text no navegador) | `5173` | React · TypeScript · Vite · Transformers.js |
| [`server-captions-ai`](https://github.com/burn-c/server-captions-ai) | Tradução EN → PT-BR | `3001` | Node.js · Express · Transformers.js |
| [`server-audio-captions-ai`](https://github.com/burn-c/server-audio-captions-ai) **· este repositório** | Text-to-speech (narração) | `5001` | Python · Flask · Bark |

```text
front-captions-ai (:5173)  ──texto EN──▶  server-captions-ai (:3001)
        ▲                                          │
        │                                   texto PT-BR
        │                                          ▼
        └──────── WAV ◀──  server-audio-captions-ai (:5001)
```

> Cada repositório roda sozinho, mas o fluxo completo (imagem → legenda → tradução →
> áudio) precisa dos três serviços no ar. Veja
> [Rodando o ecossistema completo](#rodando-o-ecossistema-completo-3-serviços).

## 🧭 Portas do ecossistema

Os três projetos usam portas fixas para não conflitarem entre si:

| Projeto | Porta padrão |
|---|---|
| `front-captions-ai` | `5173` |
| `server-captions-ai` (tradução) | `3001` |
| `server-audio-captions-ai` (este) | `5001` |

> A porta `5000` é evitada de propósito: no macOS ela é ocupada pelo **AirPlay Receiver**.

## 🔥 Funcionalidades

- 🎙️ **Text-to-speech local** - Narração com Bark (`suno/bark-small`), sem depender de APIs externas
- 🇧🇷 **Voz em português** - Preset `v2/pt_speaker_8` configurável por ambiente
- ⚡ **Carregamento lazy** - O modelo só é baixado/carregado na primeira requisição
- ♻️ **Cache de pipeline** - Um único modelo em memória por `(modelo, preset)`, compartilhado entre instâncias
- 💾 **Persistência em WAV** - Áudio salvo como PCM 16-bit em `audio/<uuid>.wav`
- 🌐 **CORS configurável** - Libera o front-end por padrão, com lista de origens opcional
- 🧪 **Testável sem o modelo** - Injeção de engine e suíte rodando em milissegundos
- 🐳 **Docker + Compose** - Imagem enxuta com `uv`, cache do Hugging Face e volume de áudio
- ⚙️ **Configuração por ambiente** - Host, porta, modelo, preset, limites e CORS via `CAPTIONS_*`

## 🧠 Como funciona

```text
Front-end (Caption AI)
        │
        │  POST /text_to_audio  { "text": "um gato sentado em um sofá" }
        ▼
┌──────────────────────────────────────────┐
│ Flask API                                │
│  • valida o JSON e o tamanho do texto    │
│  • chama o engine (TextToAudio)          │
└───────────────────┬──────────────────────┘
                    │ texto
                    ▼
┌──────────────────────────────────────────┐
│ Bark (transformers + torch, na CPU)      │
│  AutoProcessor + BarkModel               │
│  voice_preset = v2/pt_speaker_8          │
└───────────────────┬──────────────────────┘
                    │ samples (int16) + sample_rate
                    ▼
┌──────────────────────────────────────────┐
│ utils.save_audio                         │
│  scipy.io.wavfile → audio/<uuid>.wav     │
└───────────────────┬──────────────────────┘
                    │
                    ▼
   200 [{ "url": "/audio/<uuid>.wav" }]
                    │
                    ▼
   GET /audio/<uuid>.wav  →  arquivo WAV
```

O pipeline é criado sob demanda em `TextToAudio._get_pipeline()`, com lock para
evitar carregamentos concorrentes. Depois da primeira requisição, chamadas
seguintes reaproveitam o mesmo modelo em memória.

## 🚀 Como executar

### Pré-requisitos

- [Python](https://www.python.org/) **3.14+**
- [uv](https://docs.astral.sh/uv/) (gerencia o ambiente e as dependências)
- ~2 GB de RAM livre para o modelo (CPU) e espaço em disco para os pesos
- Para o fluxo completo: front-end e serviço de tradução rodando (veja [Rodando o ecossistema completo](#rodando-o-ecossistema-completo-3-serviços))

### Rodando o ecossistema completo (3 serviços)

O jeito mais simples é clonar os três repositórios lado a lado:

```bash
mkdir captions-ai && cd captions-ai
git clone https://github.com/burn-c/front-captions-ai.git
git clone https://github.com/burn-c/server-captions-ai.git
git clone https://github.com/burn-c/server-audio-captions-ai.git
```

Depois, em **três terminais separados**:

#### 1) Tradução — `server-captions-ai` (`:3001`)

```bash
cd server-captions-ai
pnpm install
cp .env.example .env
pnpm dev
```

#### 2) Áudio — `server-audio-captions-ai` (`:5001`, este repositório)

```bash
cd server-audio-captions-ai
uv sync
cp .env.example .env
uv run server-audio-captions-ai
```

#### 3) Front-end — `front-captions-ai` (`:5173`)

```bash
cd front-captions-ai
pnpm install
cp .env.example .env
pnpm dev
```

Abra [http://localhost:5173](http://localhost:5173), cole a URL de uma imagem e clique em **Generate**.

#### Verificação rápida

```bash
# Backends no ar?
curl -s http://localhost:3001/health
curl -s http://localhost:5001/health

# Text-to-speech respondendo?
curl -s -X POST http://127.0.0.1:5001/text_to_audio \
  -H "Content-Type: application/json" \
  -d '{"text":"um gato sentado em um sofá"}'
```

> Os backends baixam os pesos dos modelos na primeira chamada (tradução ~450 MB,
> áudio ~2 GB) e depois ficam em cache. Os dois também podem subir via Docker com
> `docker compose up --build` dentro de cada pasta.

### Rodando apenas este serviço

1. Clone o repositório:

```bash
git clone https://github.com/burn-c/server-audio-captions-ai.git
cd server-audio-captions-ai
```

2. Instale as dependências:

```bash
uv sync
```

3. Copie o arquivo de exemplo de variáveis de ambiente (opcional):

```bash
cp .env.example .env
```

4. Suba o servidor:

```bash
uv run server-audio-captions-ai
```

5. O serviço estará disponível em [http://localhost:5001](http://localhost:5001).

> Na primeira chamada a `POST /text_to_audio`, o Bark baixa os pesos do Hugging
> Face e carrega o modelo — isso pode levar alguns minutos. As chamadas seguintes
> são bem mais rápidas.

### Exemplo rápido

```bash
curl -X POST http://127.0.0.1:5001/text_to_audio \
  -H "Content-Type: application/json" \
  -d '{"text":"um gato sentado em um sofá"}'
```

```json
[{ "url": "/audio/6f1c0b7e-4b8c-4c47-9f1d-2f9c0e2f5f4a.wav" }]
```

```bash
curl -o narracao.wav http://127.0.0.1:5001/audio/6f1c0b7e-4b8c-4c47-9f1d-2f9c0e2f5f4a.wav
```

## ⚙️ Variáveis de ambiente

Todas as variáveis são opcionais e usam o prefixo `CAPTIONS_`.

| Variável | Padrão | Descrição |
|---|---|---|
| `CAPTIONS_HOST` | `0.0.0.0` | Interface em que o servidor escuta |
| `CAPTIONS_PORT` | `5001` | Porta HTTP |
| `CAPTIONS_DEBUG` | `false` | Ativa o modo debug do Flask |
| `CAPTIONS_MODEL_NAME` | `suno/bark-small` | Modelo Bark no Hugging Face |
| `CAPTIONS_VOICE_PRESET` | `v2/pt_speaker_8` | Preset de voz do Bark |
| `CAPTIONS_AUDIO_DIR` | `audio` | Diretório onde os WAVs são salvos |
| `CAPTIONS_MAX_TEXT_LENGTH` | `500` | Máximo de caracteres por requisição |
| `CAPTIONS_MAX_CONTENT_LENGTH` | `1048576` | Tamanho máximo do corpo (bytes) |
| `CAPTIONS_CORS_ORIGINS` | `*` | Origens permitidas, separadas por vírgula |

> Em produção, restrinja `CAPTIONS_CORS_ORIGINS` à origem do front-end (ex.:
> `http://localhost:5173`) em vez de usar `*`.

## 🔌 API

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/` | Health check simples, retorna `Hello` |
| `GET` | `/health` | Status em JSON com modelo e preset de voz |
| `POST` | `/text_to_audio` | Converte texto em áudio e retorna a URL do WAV |
| `GET` | `/audio/<arquivo>` | Serve o arquivo WAV gerado |

### `POST /text_to_audio`

**Requisição**

```http
POST /text_to_audio
Content-Type: application/json

{ "text": "um gato sentado em um sofá" }
```

**Resposta `200`**

```json
[{ "url": "/audio/<uuid>.wav" }]
```

**Respostas de erro**

| Status | Quando acontece |
|---|---|
| `400` | Corpo não é JSON, `text` ausente/vazio/não-string ou acima do limite |
| `413` | Corpo maior que `CAPTIONS_MAX_CONTENT_LENGTH` |
| `500` | Falha ao carregar o modelo ou ao gerar o áudio |

```json
{ "error": "'text' must be a non-empty string" }
```

### `GET /health`

```json
{
  "status": "ok",
  "model": "suno/bark-small",
  "voice_preset": "v2/pt_speaker_8"
}
```

## 🖥️ Integração com o front-end

No front-end do Caption AI, aponte as variáveis para este servidor:

```dotenv
VITE_TTS_URL=http://127.0.0.1:5001/text_to_audio
VITE_AUDIO_BASE_URL=http://localhost:5001
```

O front envia `{ "text": "..." }` e monta a URL final do áudio concatenando
`VITE_AUDIO_BASE_URL` com o `url` retornado.

## 🛠 Tecnologias

- [Python 3.14](https://www.python.org/)
- [Flask 3](https://flask.palletsprojects.com/) + [Flask-CORS](https://flask-cors.readthedocs.io/)
- [Transformers](https://huggingface.co/docs/transformers) (`BarkModel`, `AutoProcessor`)
- [PyTorch](https://pytorch.org/)
- [SciPy](https://scipy.org/) (`scipy.io.wavfile`)
- [NumPy](https://numpy.org/)
- [uv](https://docs.astral.sh/uv/) (ambiente, lock e build com `uv_build`)
- [Ruff](https://docs.astral.sh/ruff/) e [pytest](https://pytest.org/)

## 📁 Estrutura do projeto

```text
.
├── .dockerignore
├── .env.example
├── .gitignore
├── .python-version
├── CHANGELOG.md
├── Dockerfile
├── compose.yaml
├── pyproject.toml
├── uv.lock
├── src/
│   └── server_audio_captions_ai/
│       ├── __init__.py          # create_app + entrypoint (main)
│       ├── app.py               # rotas Flask e handlers de erro
│       ├── config.py            # Settings a partir de CAPTIONS_*
│       ├── models/
│       │   ├── api.py           # engine padrão compartilhado
│       │   └── text_to_audio.py # pipeline Bark lazy + cache
│       └── utils/
│           └── audio.py         # conversão PCM16 + escrita WAV
└── tests/
    ├── conftest.py              # FakeEngine e fixtures
    ├── test_audio.py
    ├── test_config.py
    ├── test_routes.py
    └── test_text_to_audio.py
```

> O diretório `audio/` e o arquivo `.env` são locais e ignorados pelo Git.

## 📜 Scripts

| Comando | Descrição |
|---|---|
| `uv sync` | Cria o ambiente e instala as dependências (incluindo dev) |
| `uv run server-audio-captions-ai` | Inicia o servidor Flask |
| `uv run pytest` | Executa a suíte de testes |
| `uv run pytest --cov` | Executa os testes com cobertura |
| `uv run ruff check .` | Roda o lint |
| `uv run ruff format .` | Formata o código |
| `docker compose up --build` | Sobe o serviço via Docker na porta 5001 |

## 🐳 Docker

```bash
docker compose up --build
```

O `compose.yaml` monta `./audio` no container e usa um volume nomeado para o cache
do Hugging Face, evitando baixar os pesos a cada rebuild. Para customizar modelo,
voz, limites ou CORS, crie um `.env` a partir do `.env.example`.

## 📝 Changelog

O histórico de mudanças está documentado em [CHANGELOG.md](./CHANGELOG.md). A
versão atual é **0.1.0**.

## ⚠️ Observações e limitações

- **Inferência na CPU**: o Bark é pesado; a primeira geração pode levar dezenas de
  segundos. Para acelerar, use uma máquina mais forte ou adapte o pipeline para GPU.
- **Primeiro download**: os pesos do modelo são baixados do Hugging Face na
  primeira execução e ficam em cache no disco.
- **Servidor de desenvolvimento**: o `main` usa o servidor embutido do Flask. Para
  produção, coloque um WSGI server na frente e mantenha **um worker por processo**,
  já que cada worker carregaria sua própria cópia do modelo.
- **Sem autenticação**: a API é aberta por padrão. Não exponha publicamente sem
  adicionar autenticação, rate limit e limites de recurso.
- **Retenção de áudio**: os WAVs ficam em `audio/` indefinidamente. Implemente uma
  política de limpeza se o volume crescer.
- **Tamanho do texto**: textos longos são rejeitados (`CAPTIONS_MAX_TEXT_LENGTH`)
  para proteger memória e tempo de resposta.
- **Threads**: o carregamento do modelo é protegido por lock, mas inferências
  concorrentes no mesmo processo podem competir por CPU. Prefira fila/limite de
  concorrência em produção.

---

**Nota:** este projeto é o backend de narração do playground **Caption AI**. O
fluxo completo depende do front-end de legendas e, opcionalmente, do serviço de
tradução.

Made with 🔥 by Carlos Oliveira (BurN) - [My linkedin!](https://www.linkedin.com/in/carlosoliveiradev/)
