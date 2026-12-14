#!/usr/bin/env bash
# Probe the local stack and write dashboard/stack.json.
# The console reads this file when the browser cannot reach a port (CORS).
#
# Usage: bash scripts/stack-status.sh
set -uo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$ROOT/dashboard/stack.json"

command -v curl >/dev/null 2>&1 || { printf 'curl is required\n' >&2; exit 1; }

# name|url  — must match ENDPOINTS in dashboard/assets/app.js
TARGETS=(
  "ollama|http://127.0.0.1:11434/api/tags"
  "hidra|http://127.0.0.1:8081/v1/models"
  "lorea|http://127.0.0.1:8080/v1/models"
  "n8n|http://127.0.0.1:5678/healthz"
)

entries=""
for target in "${TARGETS[@]}"; do
  name="${target%%|*}"
  url="${target#*|}"

  read -r code seconds < <(curl -s -o /dev/null -w '%{http_code} %{time_total}' \
    --max-time 3 --connect-timeout 2 "$url" 2>/dev/null || printf '000 0')

  ms=$(awk -v s="$seconds" 'BEGIN { printf "%d", (s * 1000) + 0.5 }')

  if [ "$code" = "200" ] || [ "$code" = "204" ]; then
    entry=$(printf '    "%s": { "state": "live", "latency_ms": %s, "http": %s }' "$name" "$ms" "$code")
    printf '  %-7s live   %s ms\n' "$name" "$ms"
  else
    if [ "$code" = "000" ]; then
      reason="no response"
    else
      reason="HTTP $code"
    fi
    entry=$(printf '    "%s": { "state": "down", "reason": "%s" }' "$name" "$reason")
    printf '  %-7s down   %s\n' "$name" "$reason"
  fi

  if [ -n "$entries" ]; then entries="$entries,"$'\n'; fi
  entries="$entries$entry"
done

mkdir -p "$(dirname "$OUT")"
{
  printf '{\n'
  printf '  "generated_at": "%s",\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  printf '  "source": "scripts/stack-status.sh",\n'
  printf '  "endpoints": {\n'
  printf '%s\n' "$entries"
  printf '  }\n'
  printf '}\n'
} >"$OUT"

printf '\nWrote %s\n' "$OUT"
