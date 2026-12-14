# Unified Offline Stack — offline-ai-studio + AgenticSeek + n8n + Nod

Three local layers, one goal: **no cloud API, no subscription, fully offline after first download.**

Official sources:
- offline-ai-studio: https://github.com/iamtanzir/DeepSeek-v4-1-Flash-Free/tree/main/offline-ai-studio
- AgenticSeek: https://github.com/Fosowl/agenticSeek (GPL-3.0)
- n8n: https://docs.n8n.io/hosting/installation/docker/ (Sustainable Use License)
- Nod (n8n Labs research preview): https://nod.n8n.io/ · https://github.com/n8n-io/nod (Apache-2.0)
- Nod local models: https://nod.n8n.io/docs/connect/local-models/

## Corrected architecture

```text
[Mac / local PC — offline after first download]
├── Ollama :11434            qwen3-coder:30b*, deepseek-r1:8b, qwen2.5-vl:7b
│   (* Ollama tag is qwen3-coder:30b; repo config also accepts qwen3-coder:30b-a3b-instruct
│      where that tag exists. Check `ollama list` before wiring.)
├── llama.cpp server :8081   HIDra-30B GGUF (uncensored payload)
├── MLX server :8080         LOREA-30B (Apple Silicon, ethical security)
├── AgenticSeek              autonomous browser/coder/planner → Ollama or :8080/:8081
├── n8n :5678                 workflow orchestrator, triggers, file watcher
└── Nod (optional)           personal agent with its own computer + approval gate
```

> DeepSeek-V4.1-Flash (552B) is **not** an Ollama local tag here. Use 512GB+
> resident, Apple 4-Mac cluster, or SSD-offload (`scripts/infer-ssd-setup.sh`).
> Wan 2.2 is video generation, not a chat endpoint.

## Nod requirements (official docs, verified)

| Requirement | Detail |
|---|---|
| Model server | OpenAI-compatible; Ollama URL `http://localhost:11434/v1` |
| Model capability | **must support tool calls** |
| Context | **at least 64,000 tokens** (instructions+tools ≈20K) |
| Recommended setup | `OLLAMA_CONTEXT_LENGTH=65536 ollama serve` |
| Example model from docs | `ollama pull gpt-oss:20b` |
| Trust checker | uses local model at lowest reasoning, or a small decision model |

Nod is an n8n Labs research preview, **not core n8n**. It is optional; n8n workflows work without it.

## Setup order

```bash
# 1. Ollama base
ollama pull deepseek-r1:8b
ollama pull qwen3-coder:30b
ollama pull qwen2.5-vl:7b
OLLAMA_CONTEXT_LENGTH=65536 ollama serve

# 2. Cyber endpoints (HIDra/LOREA) — see agent-automation/README.md
HIDRA_GGUF=... LOREA_MODEL=... \
  ./agent-automation/scripts/start-cyber-models.sh

# 3. AgenticSeek
./agent-automation/scripts/agenticseek-setup.sh ~/agenticSeek
# config.ini: provider_name = ollama, provider_model = qwen3-coder:30b
# provider_server_address = 127.0.0.1:11434  (no http needed for ollama)

# 4. n8n (localhost only)
./agent-automation/scripts/n8n-setup.sh
# Ollama credential Base URL: http://host.docker.internal:11434

# 5. Nod (optional desktop app)
# Download from https://nod.n8n.io/ → Settings → Models → Add connection → OpenAI-compatible
# Server address: http://localhost:11434/v1
# Model: tool-capable, 64K+ context (e.g. gpt-oss:20b)
# .env alternative: LLM_PROVIDER=compatible / OPENAI_COMPATIBLE_BASE_URL=http://localhost:11434/v1
```

## Hardware profiles (aligned with offline-ai-studio)

| Profile | Device | Runs |
|---|---|---|
| `mac-12gb` | Mac 12GB | DeepSeek Coder 6.7B only |
| `mac-32gb` | Mac mini M6 32GB | 30B-class sequential; HIDra + Wan on-demand |
| `mac-256gb` | Mac Studio M5 Ultra 256GB | all 30B + lite resident; flagship via SSD/API |
| `mac-512gb` | Mac Studio M5 Ultra 512GB | flagship resident (IQ1_M ~259GB) |
| `mac-cluster-3` | 3 Macs | role-based nodes (code / vision+payload / video) |
| Apple reference | 4× M5 Ultra | one 816B model, 36.73 tok/s |

## Architectural pitfalls (do not skip)

1. Nod requires a **tool-capable model** and **64K context** (`OLLAMA_CONTEXT_LENGTH=65536`); context 4K/8K breaks agent steps.
2. AgenticSeek in Docker: use `http://host.docker.internal:11434`, not `127.0.0.1`. In `config.ini`, no inline `#` comments.
3. HIDra/LOREA are outside Ollama: llama.cpp `:8081`, MLX `:8080`, OpenAI-compatible `/v1`.
4. DeepSeek V4.1 Flash has two memory paths: legacy community IQ1_M ~288 GB resident; newer Unsloth 1017 Engram GGUF keeps n-gram table on SSD → 1-bit ~128 GB+ RAM (64 GB slower), 3-bit more (https://docs.unsloth.ai/models/deepseek-v4.1-flash). 256 GB cannot run the 288 GB legacy build; it can run Engram offload.
5. Nod is single-owner and scheduled tasks stop when the computer sleeps; use always-on Mac mini/server for 24/7.
6. Tool calling varies by model; confirm Ollama model details before wiring Nod/AgenticSeek.

## Honest limits

- First-time model/image downloads need internet; after that local chat/code/workflows are offline.
- AgenticSeek live web search uses SearXNG → internet unless local corpus.
- Nod "web search, websites, apps and chat channels work as before" — internet needed for those tasks; pure local chat is offline.
- Nod background preparation needs a known model price → does not run on local/unpriced models.
- Apple 4-Mac cluster is verified; 2-Mac capacity math is not an Apple benchmark.
- Bind UIs to localhost; never expose without auth.

## Legal
AgenticSeek © Fosowl GPL-3.0 · n8n © n8n GmbH Sustainable Use License · Nod © n8n Labs Apache-2.0.
Models © respective owners. HIDra only in authorized tests. ICT Act 2006 / Cyber Security Act 2023 / DMCA apply.
Setup docs © Tanzir Ahmed — MIT.
