#!/usr/bin/env bash
set -euo pipefail
# InferSSD setup - run large MoE models from SSD with an OpenAI-compatible API.
# Official source: https://github.com/wici-ai/inferssd
# No sudo. No external product link is stored in this repo.

MODEL_KEY="${1:-deepseek}"
ACTION="${2:-serve}"
MODEL_DIR="${MODEL_DIR:-$HOME/.local/share/inferssd/models}"

case "$MODEL_KEY" in
  deepseek) HF_MODEL="mrfakename/DeepSeek-V4.1-Flash-1017-GGUF" ;;
  muse)     HF_MODEL="unsloth/Muse-Spark-Open-816B-A42B-GGUF" ;;
  qwen35)   HF_MODEL="unsloth/Qwen3.6-35B-A3B-GGUF" ;;
  qwen38)   HF_MODEL="bartowski/Qwen3.8-Flash-Next-GGUF" ;;
  gemma)    HF_MODEL="google/gemma-4-E4B-it-qat-q4_0-gguf" ;;
  *) echo "Usage: $0 [deepseek|muse|qwen35|qwen38|gemma] [serve|cli]"; exit 1 ;;
esac

command -v curl >/dev/null 2>&1 || { echo "ERROR: curl is required"; exit 1; }
mkdir -p "$MODEL_DIR"

echo "=== InferSSD setup ==="
echo "Model : $HF_MODEL"
echo "Action: $ACTION"
echo "Dir   : $MODEL_DIR"

# Disk guard: large models need ~520 GB free SSD space.
AVAIL_GB=$(df -Pk "$MODEL_DIR" | awk 'NR==2 {print int($4/1024/1024)}')
echo "Free SSD space: ${AVAIL_GB} GB"
if [ "$AVAIL_GB" -lt 520 ]; then
  echo "WARN: less than 520 GB free. The 763B/816B models may not fit."
  echo "      Use qwen35 or gemma for smaller downloads."
fi

# Install (official installer; no sudo).
if ! command -v inferssd >/dev/null 2>&1; then
  echo "Installing InferSSD..."
  curl -fsSL https://github.com/wici-ai/inferssd/releases/latest/download/install.sh | sh
  echo "If 'inferssd: command not found', reload your shell PATH (see installer output)."
  export PATH="$HOME/.local/bin:$PATH"
fi

inferssd --version || true

if [ "$ACTION" = "cli" ]; then
  echo "Starting terminal chat..."
  inferssd cli -hf "$HF_MODEL" --model-dir "$MODEL_DIR"
else
  echo "Starting web UI + OpenAI API on http://127.0.0.1:8080"
  echo "API: http://127.0.0.1:8080/v1  (no auth - keep on loopback)"
  inferssd serve -hf "$HF_MODEL" --model-dir "$MODEL_DIR"
fi
