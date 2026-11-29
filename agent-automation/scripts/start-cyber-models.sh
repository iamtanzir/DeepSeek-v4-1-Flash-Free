#!/usr/bin/env bash
set -euo pipefail
# Start HIDra (llama.cpp) and LOREA (MLX) as local OpenAI-compatible servers.
# Both bind to 127.0.0.1 only. No cloud API.
#
# Usage:
#   HIDRA_GGUF=/path/to/hidra-30b.q4_K_M.gguf \
#   LOREA_MODEL=/path/to/lorea-30b-mlx \
#   ./agent-automation/scripts/start-cyber-models.sh
#
# Optional: HIDRA_PORT=8081 LOREA_PORT=8080 LLAMA_SERVER=llama-server

HIDRA_GGUF="${HIDRA_GGUF:-}"
LOREA_MODEL="${LOREA_MODEL:-}"
HIDRA_PORT="${HIDRA_PORT:-8081}"
LOREA_PORT="${LOREA_PORT:-8080}"
LLAMA_SERVER="${LLAMA_SERVER:-llama-server}"
PID_DIR="${PID_DIR:-$HOME/.local/run/deepseek-free}"
mkdir -p "$PID_DIR"

[ -n "$HIDRA_GGUF" ] || { echo "HIDRA_GGUF is required (path to GGUF file)" >&2; exit 1; }
[ -n "$LOREA_MODEL" ] || { echo "LOREA_MODEL is required (MLX model path or HF repo)" >&2; exit 1; }
[ -f "$HIDRA_GGUF" ] || { echo "GGUF file not found: $HIDRA_GGUF" >&2; exit 1; }

command -v "$LLAMA_SERVER" >/dev/null 2>&1 || { echo "llama-server not found; set LLAMA_SERVER=/path/to/llama-server" >&2; exit 1; }
command -v mlx_lm.server >/dev/null 2>&1 || { echo "mlx_lm.server not found; pip install mlx-lm (Apple Silicon only)" >&2; exit 1; }

start_hidra() {
  echo "Starting HIDra (llama.cpp) on 127.0.0.1:${HIDRA_PORT}..."
  nohup "$LLAMA_SERVER" -m "$HIDRA_GGUF" --host 127.0.0.1 --port "$HIDRA_PORT" \
    >"$PID_DIR/hidra.log" 2>&1 &
  echo $! >"$PID_DIR/hidra.pid"
}

start_lorea() {
  echo "Starting LOREA (MLX) on 127.0.0.1:${LOREA_PORT}..."
  nohup mlx_lm.server --model "$LOREA_MODEL" --host 127.0.0.1 --port "$LOREA_PORT" \
    >"$PID_DIR/lorea.log" 2>&1 &
  echo $! >"$PID_DIR/lorea.pid"
}

start_hidra
start_lorea

echo "Both cyber models started in the background."
echo "HIDra : http://127.0.0.1:${HIDRA_PORT}/v1"
echo "LOREA : http://127.0.0.1:${LOREA_PORT}/v1"
echo "PIDs  : $PID_DIR/*.pid"
echo "Stop  : kill \$(cat $PID_DIR/hidra.pid) \$(cat $PID_DIR/lorea.pid)"
