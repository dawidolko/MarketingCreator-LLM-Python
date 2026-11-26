# Setup

Two ways to run the project: everything in Docker, or Python on the host. Both use the same two models.

| Role | Model | Size | Why this one |
|---|---|---|---|
| text | `qwen2.5:7b` | 4.7 GB | writes Polish and English, follows a JSON schema |
| vision | `gemma3:4b` | 3.3 GB | describes product photos, small enough to share 16–18 GB of RAM with the text model |

## 1. Docker (any system)

Requirements: Docker Desktop (or Docker Engine with Compose v2), about 10 GB of free disk and 8 GB of memory for Docker.

```bash
git clone https://github.com/dawidolko/MarketingCreator-LLM-Python.git
cd MarketingCreator-LLM-Python
docker compose -f .tools/docker/docker-compose.yml up --build
```

The stack has three services:

- `ollama` serves the models inside the Compose network; the models live in the `ollama` volume,
- `models` runs once, pulls the two models and exits,
- `app` waits for `models`, then serves the web app on <http://localhost:7870>.

The CLI runs in the same container:

```bash
docker compose -f .tools/docker/docker-compose.yml exec app marketer check
docker compose -f .tools/docker/docker-compose.yml exec app marketer write --id 4
```

Files written by the app (`out/`) are bind-mounted back to the host. On Windows the same commands work in PowerShell or
cmd, and `start.bat` runs the stack in the background; on Linux and macOS `./start.sh` does the same.

### macOS: use the GPU

Docker on macOS has no access to the Apple GPU, so Ollama inside a container runs on the CPU only. With Ollama installed
natively ([ollama.com/download](https://ollama.com/download)) the container can use it instead:

```bash
ollama pull qwen2.5:7b && ollama pull gemma3:4b
OLLAMA_HOST=http://host.docker.internal:11434 \
  docker compose -f .tools/docker/docker-compose.yml up --build --no-deps app
```

`./start.sh` does this automatically when it finds Ollama running on a Mac.

## 2. Python on the host

Requirements: Python 3.11 or newer and Ollama.

```bash
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
cp .env.example .env                  # Windows: copy .env.example .env
ollama pull qwen2.5:7b
ollama pull gemma3:4b
marketer check
```

## 3. Configuration

`config.yaml` holds the model options, the length limits of each format and the phrases copy must never use; `.env`
(or environment variables) overrides the Ollama address and the model names:

| Variable | Default | Meaning |
|---|---|---|
| `OLLAMA_HOST` | `http://localhost:11434` | where Ollama listens |
| `TEXT_MODEL` | `qwen2.5:7b` | the model that writes the copy |
| `VISION_MODEL` | `gemma3:4b` | the model that describes product photos |
| `APP_BIND` | `127.0.0.1` | Docker only: the host address the web app is published on; the app has no login, so use `0.0.0.0` only behind a reverse proxy with authentication |
| `APP_PORT` | `7870` | Docker only: the host port of the web app |

What every generation parameter does is described in [parameters.md](parameters.md).

## 4. Tests

```bash
pytest
```

The tests replace Ollama with a fake model, so they run without any model pulled.
