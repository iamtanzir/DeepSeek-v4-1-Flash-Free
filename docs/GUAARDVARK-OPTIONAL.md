# Guaardvark — Optional All-in-One Studio (No Replacement)

Guaardvark is an optional self-hosted studio layer. It does **not** replace
Ollama, HIDra/LOREA endpoints, AgenticSeek, n8n/Nod, or this repo's router.
It can sit alongside them and consume the same local endpoints.

Official source: https://github.com/guaardvark/guaardvark (MIT).

## What stays unchanged

```text
Ollama :11434        lite models (deepseek-r1:8b, coder, vision)
HIDra  :8081         llama.cpp OpenAI-compatible endpoint
LOREA  :8080         MLX OpenAI-compatible endpoint
AgenticSeek          autonomous agent
n8n / Nod            workflow + orchestration
multi-agent/router.py existing capability router
Guaardvark           OPTIONAL studio UI + agents/media/RAG/MCP
```

Guaardvark does not take over ports 11434/8080/8081. It can call them as
OpenAI-compatible model endpoints if configured; the repo's existing scripts
remain the source of truth.

## When to add Guaardvark

Add it only if you want one desktop for:
- chat with your files (RAG) and plan mode,
- screen/browser agents with a real desktop,
- parallel coding agents / swarms,
- local video, image, music and voice generation,
- an MCP server for Claude Code, Cursor, Codex, Gemini CLI.

If you only need model download/run + code-agent connect, use Unsloth instead
(see `UNSLOTH-VS-GUAARDVARK.md`).

## Install (official quick start)

GitHub source: https://github.com/guaardvark/guaardvark

```bash
# Linux + NVIDIA GPU (README quick start)
sudo apt install -y curl git
curl -fsSL https://guaardvark.com/install.sh | bash
# open http://localhost:5173
```

Other documented paths: Docker, Windows 11 via WSL2, macOS Apple Silicon,
PyPI CLI. Check the official repo's `INSTALL.md` before installing.

## HIDra / LOREA boundary (important)

HIDra-30B and LOREA-30B are for **authorized red-team, CTF, and lab use only**.

- Use only systems you own or have written permission to test.
- Do not use these models or Guaardvark agents against third-party systems.
- Keep all model/agent endpoints bound to `127.0.0.1`.
- Guaardvark egress stays off until explicitly enabled; keep it off for cyber work.
- Unauthorized access, payload delivery, or exploitation violates ICT Act 2006,
  Cyber Security Act 2023, and DMCA.

## Recommended order

1. Keep this repo's Ollama + HIDra/LOREA + router setup working first.
2. Add Unsloth only if you need flagship GGUF download/run/fine-tune.
3. Add Guaardvark last, as an optional studio layer — never as a replacement.

## Credits
Guaardvark © Guaardvark contributors (MIT). Models © respective owners.
Setup notes © Tanzir Ahmed — MIT. Use only in authorized environments.
