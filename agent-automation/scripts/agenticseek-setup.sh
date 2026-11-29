#!/usr/bin/env bash
set -euo pipefail
# AgenticSeek local setup. Usage: ./agent-automation/scripts/agenticseek-setup.sh [target-dir]
TARGET="${1:-$HOME/agenticSeek}"
SRC="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
command -v git >/dev/null 2>&1 || { echo "git required"; exit 1; }

if [ ! -d "$TARGET/.git" ]; then
  git clone https://github.com/Fosowl/agenticSeek.git "$TARGET"
fi
cd "$TARGET"
[ -f .env ] || cp .env.example .env
cp "$SRC/config.ini.example" "$TARGET/config.ini"

echo "AgenticSeek ready at $TARGET"
echo "1) Edit .env (WORK_DIR, SEARXNG_PORT, OLLAMA_PORT=11434)"
echo "2) Edit config.ini if needed (no comments allowed)"
echo "3) Start:  ./start_services.sh full   (web UI)"
echo "   or:     uv run cli.py              (CLI)"
