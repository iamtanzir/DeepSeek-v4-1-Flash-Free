# AgenticSeek + n8n + Ollama — Offline Agent Automation

**AgenticSeek = brain** (autonomous planning, browsing, coding) · **n8n = hands** (triggers, workflows, app glue) · **Ollama = model server**. Fully local after the one-time download. No cloud API, no subscription.

Official sources:
- AgenticSeek: https://github.com/Fosowl/agenticSeek (GPL-3.0)
- n8n Docker: https://docs.n8n.io/hosting/installation/docker/
- n8n Ollama credentials: https://docs.n8n.io/integrations/builtin/credentials/ollama/
- Ollama: https://ollama.com

## Model routing (verified tags)

| Task | Model | Runtime |
|---|---|---|
| Reasoning / planning | `deepseek-r1:8b` | Ollama `:11434` |
| Coding (small) | `deepseek-coder:6.7b-instruct` | Ollama `:11434` |
| Coding (large) | `qwen3-coder:30b-a3b-instruct` | Ollama `:11434` |
| Vision | `qwen2.5-vl:7b` | Ollama `:11434` |
| HIDra-30B payload | GGUF | llama.cpp server `:8081` (OpenAI-compatible) |
| LOREA-30B | MLX | `mlx_lm.server` `:8080` (Apple Silicon only) |
| Video | Wan 2.2 | offline studio, not an Ollama model |

> Invalid tags to avoid: `qwen2.5-coder:30b` (real tag is `:32b`), `hidra-30b:q4_K_M` and `lorea-30b-mlx` (not in Ollama library). DeepSeek-V4.1-Flash has no local `:tag` in Ollama — only `:cloud`.

## Hardware (corrected)

| Tier | Memory | Runs |
|---|---|---|
| 32GB+ | 30B-class resident, one at a time or on-demand | `deepseek-r1:8b`, `deepseek-coder:6.7b`, `qwen2.5-vl:7b`, `qwen3-coder:30b` (Q4) |
| 128GB | several 30B models resident | 5× 30B ≈ 90–100GB + overhead — tight |
| 256GB | all 30B + lite resident | flagship needs SSD-offload / API / cluster |
| 512GB+ | flagship resident | V4.1-Flash IQ1_M (~259GB), Muse 816B 4-bit (~493GB; 2-bit fits 256GB) |

Dynamic loading / Ollama `OLLAMA_MAX_LOADED_MODELS=1` is recommended on <128GB.

## Local Endpoint Map (OpenAI-compatible)

| Model | Runtime | Port | OpenAI Base URL |
|---|---|---|---|
| DeepSeek-R1 8B, DeepSeek-Coder, Qwen3-Coder, Qwen2.5-VL | Ollama | 11434 | `http://127.0.0.1:11434/v1` |
| HIDra-30B (uncensored) | llama.cpp | 8081 | `http://127.0.0.1:8081/v1` |
| LOREA-30B (ethical, MLX) | MLX server | 8080 | `http://127.0.0.1:8080/v1` |
| Wan 2.2 (video) | offline studio | — | not a chat endpoint |

Start the two cyber endpoints:
```bash
HIDRA_GGUF=/path/to/hidra-30b.q4_K_M.gguf \
LOREA_MODEL=/path/to/lorea-30b-mlx \
  ./agent-automation/scripts/start-cyber-models.sh
```
Both bind to localhost. `mlx_lm.server` has `--host` (default `127.0.0.1`); use that, not `python -m mlx_lm.server` (deprecated upstream).

## Step 1 — Ollama models

```bash
ollama pull deepseek-r1:8b
ollama pull deepseek-coder:6.7b-instruct
ollama pull qwen3-coder:30b-a3b-instruct
ollama pull qwen2.5-vl:7b
ollama serve   # keep running on 127.0.0.1:11434
```

## Step 2 — AgenticSeek

```bash
chmod +x agent-automation/scripts/agenticseek-setup.sh
./agent-automation/scripts/agenticseek-setup.sh ~/agenticSeek
```

Manual:
```bash
git clone https://github.com/Fosowl/agenticSeek.git
cd agenticSeek
mv .env.example .env
# edit .env: WORK_DIR, OLLAMA_PORT=11434, SEARXNG_PORT=8080
# edit config.ini:
# [MAIN]
# is_local = True
# provider_name = ollama
# provider_model = deepseek-r1:8b
# provider_server_address = 127.0.0.1:11434
./start_services.sh full     # web UI (macOS/Linux)
# or: uv run cli.py           # CLI mode
```

> config.ini does **not** support comments — do not paste `#` lines into the file. Use `agent-automation/config.ini.example` as a clean template.

## Step 3 — n8n

```bash
chmod +x agent-automation/scripts/n8n-setup.sh
./agent-automation/scripts/n8n-setup.sh
# UI: http://127.0.0.1:5678
```

n8n credential: **Ollama** → Base URL `http://host.docker.internal:11434`
(or `http://127.0.0.1:11434` when n8n runs on the host; Linux needs `host-gateway`).
For HIDra/LOREA, use the **OpenAI** credential with their local server URL (`http://127.0.0.1:8081/v1` / `:8080/v1`).

## Step 4 — Workflow pattern

1. **Trigger**: Manual / Schedule / File Watcher / Webhook (local only)
2. **Route**: switch node by task type
3. **Agent**: Ollama Chat Model node (`deepseek-r1:8b` or `qwen3-coder:30b`)
4. **Act**: write file, run command, call local API, send report to local dashboard
5. **Guard**: approval node for any write/execute action

## Architectural pitfalls (verified audit)

1. **Nod needs 64K context + tool calls.** Set `OLLAMA_CONTEXT_LENGTH=65536 ollama serve` and pick a tool-capable model. Default 4K/8K context breaks multi-step agents. Nod filters models whose Ollama capability list has no tool support.
2. **AgenticSeek in Docker cannot use `127.0.0.1` for host Ollama.** Use `http://host.docker.internal:11434`. Host-run CLI uses `127.0.0.1:11434`. `config.ini` has no inline `#` comments.
3. **HIDra/LOREA are not Ollama models.** Use llama.cpp `:8081` / MLX `:8080` OpenAI-compatible endpoints; connect AgenticSeek/n8n/Nod via those URLs.
4. **DeepSeek-V4.1-Flash memory has two paths.** Legacy community IQ1_M (~259 GB download) needs ~288 GB resident RAM/VRAM. Newer Unsloth 1017 Engram GGUFs put the 110–203 GB n-gram table on SSD: 1-bit runs on 128 GB+ RAM (64 GB slower), 3-bit needs more. Official: https://docs.unsloth.ai/models/deepseek-v4.1-flash. A 256 GB Mac still cannot run the 288 GB legacy full-weight build; it can run the Engram SSD-offload build.
5. **Nod is single-owner and stops when the machine sleeps.** For 24/7 scheduled tasks use an always-on Mac mini / server; closing the window leaves it on, sleep stops it.
6. **Not every Ollama model supports tools.** Verify `ollama list` / model details; tool-less models only chat, they cannot drive Nod or agentic workflows.

## Offline limits (honest)

- First-time pulls need internet; after that chat/code/workflows are offline.
- AgenticSeek web browsing uses SearXNG; internet is needed for live web search unless you point it at a local corpus.
- n8n Docker image must be pulled once; after caching it runs locally.
- Bind both UIs to localhost. Do not expose without Cloudflare Access / auth.

## Legal
AgenticSeek © Fosowl — GPL-3.0. n8n © n8n GmbH — Sustainable Use License.
Models © respective owners. HIDra use only in authorized environments.
ICT Act 2006 / Cyber Security Act 2023 / DMCA apply. Setup docs © Tanzir Ahmed — MIT.
