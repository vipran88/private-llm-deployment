# private-llm-deployment

A self-hosted LLM inference API: Ollama runs the model, FastAPI exposes a
streaming, authenticated chat endpoint, and everything is packaged with
Docker Compose for reproducible deployment.

## Architecture

```
                 ┌─────────────────────────────┐
  Client ──────▶ │   FastAPI API (port 8000)   │
  (API key)      │  - /health                  │
                 │  - /v1/chat (streaming)      │
                 │  - request logging           │
                 └──────────────┬──────────────┘
                                │ HTTP
                                ▼
                 ┌─────────────────────────────┐
                 │  Ollama (port 11434)        │
                 │  - model: qwen2.5:7b        │
                 └─────────────────────────────┘
```

- **FastAPI service**: authentication (API key header), request
  logging with request IDs, health checks, and streaming responses.
- **Ollama**: hosts and serves the open-source model.
- **Docker Compose**: runs both services together with a persistent
  volume for model weights.

## Requirements

- Docker and Docker Compose
- ~8 GB RAM minimum for a 7B quantized model (CPU inference is slow;
  a GPU is recommended but not required for basic testing)

## Setup

1. Copy the environment file and set a real API key:

   ```bash
   cp .env.example .env
   # edit .env and set API_KEY to a strong random value
   ```

2. Start the stack:

   ```bash
   docker compose up -d --build
   ```

   On a host with an NVIDIA GPU (drivers and the
   [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html)
   installed), add the GPU override so Ollama uses the GPU:

   ```bash
   docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
   ```

   Verify with `docker compose exec ollama nvidia-smi`.

3. Pull the model into the Ollama container (first run only):

   ```bash
   docker compose exec ollama ollama pull qwen2.5:7b
   ```

4. Check health:

   ```bash
   curl http://localhost:8000/health
   ```

5. Send a chat request:

   ```bash
   API_KEY=your-key-here bash examples/curl_examples.sh
   ```

   or with Python:

   ```bash
   API_KEY=your-key-here python3 examples/client_example.py
   ```

## API

### `GET /health`

No authentication required. Returns whether Ollama is reachable and
which model is configured.

### `POST /v1/chat`

Requires header `X-API-Key: <your key>`.

Request body:

```json
{
  "messages": [{"role": "user", "content": "Hello"}],
  "stream": true,
  "temperature": 0.7
}
```

- If `stream` is `true` (default), the response is a plain-text stream
  of tokens as they are generated.
- If `stream` is `false`, the full response is returned as JSON after
  generation completes.

## Configuration

All configuration is via environment variables (see `.env.example`):

| Variable | Default | Description |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://ollama:11434` | Ollama API endpoint |
| `OLLAMA_MODEL` | `qwen2.5:7b` | Default model for chat requests |
| `API_KEY` | `change-me` | Required for `/v1/chat` |
| `LOG_LEVEL` | `INFO` | Python logging level |

## Known limitations

- No persistent chat history or multi-tenant user management (single
  shared API key).
- CPU-only inference is functional but slow; this project does not
  include GPU-specific tuning (see the companion `llm-inference-benchmarks`
  project for vLLM/GPU benchmarking).
- No rate limiting; add one (e.g., `slowapi`) before exposing publicly.
- Error handling on the Ollama side is basic (bubbles up as a streamed
  error message rather than a structured error response).

## License

MIT (code in this repository). Model usage is governed by the license
of whichever model you load into Ollama (check the model's license
before commercial use).
