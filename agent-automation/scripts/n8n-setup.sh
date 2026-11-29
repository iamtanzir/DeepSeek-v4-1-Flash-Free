#!/usr/bin/env bash
set -euo pipefail
# n8n local Docker setup. UI binds to 127.0.0.1 only.
command -v docker >/dev/null 2>&1 || { echo "Docker required"; exit 1; }

echo "Starting n8n on http://127.0.0.1:5678"
docker volume create n8n_data >/dev/null
docker rm -f n8n >/dev/null 2>&1 || true
docker run -d --name n8n \
  -p 127.0.0.1:5678:5678 \
  -e GENERIC_TIMEZONE="${TZ:-UTC}" \
  -e TZ="${TZ:-UTC}" \
  -e N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true \
  --add-host=host.docker.internal:host-gateway \
  -v n8n_data:/home/node/.n8n \
  --restart unless-stopped \
  n8nio/n8n
echo "n8n running. Ollama credential Base URL: http://host.docker.internal:11434"
