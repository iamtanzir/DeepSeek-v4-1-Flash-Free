#!/usr/bin/env bash
set -euo pipefail
# Qwen3-Coder-30B — same free stack (Ollama + Docker + Open WebUI)
# Official: https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct
# Ollama: qwen3-coder:30b-a3b-instruct (if available) — else use qwen3-coder:30b
MODEL="${1:-qwen3-coder:30b-a3b-instruct}"

docker compose up -d
sleep 5
docker exec deepseek-ollama ollama pull "$MODEL"
docker exec deepseek-ollama ollama list

echo "Qwen3-Coder ready: $MODEL"
echo "WebUI: http://localhost:3000 -> select $MODEL"
echo "API: http://localhost:11434/v1/chat/completions"
echo "Official HF: https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct"
