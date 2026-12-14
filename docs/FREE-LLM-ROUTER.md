# Free-LLM Router (optional, third-party)

An optional local router that puts many free AI provider tiers behind one
OpenAI/Anthropic-compatible address. It is a separate MIT-licensed project, not
part of this repository; this repo never starts it for you.

- **Address:** `http://localhost:4000/v1` (dashboard at `http://localhost:4000`)
- **Model aliases:** `auto`, `auto:coding`, `auto:fast`, `auto:smart`, or any model id
- **Scale it advertises:** 400+ free models from 75 providers, checked daily
- **Account:** none. Keys are optional; without any it runs in guest mode.

## Install

Windows (PowerShell, no admin rights; installs into `%USERPROFILE%\.free-llm`):

```powershell
irm https://free-llm.com/install.ps1 | iex
```

macOS / Linux:

```bash
curl -fsSL https://free-llm.com/install.sh | sh
```

npm (needs Node.js):

```bash
npm install -g github:nejib1/Free-LLM
free-llm
```

Docker:

```bash
docker build -t free-llm https://github.com/nejib1/Free-LLM.git
docker run -d --name free-llm -p 4000:4000 -v free-llm:/data free-llm
docker logs free-llm   # shows your router key
```

Then `free-llm` (first run asks whether to keep it running in the background).

## Wire it into this stack

OpenCode:

```bash
free-llm setup opencode
```

or by hand:

```json
{
  "providers": {
    "free-llm": { "settings": { "baseURL": "http://127.0.0.1:4000/v1", "apiKey": "fllm-your-key" } }
  },
  "model": "free-llm/auto"
}
```

Open WebUI / any OpenAI SDK:

```python
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:4000/v1", api_key="fllm-...")
client.chat.completions.create(model="auto", messages=[{"role": "user", "content": "Hi"}])
```

The multi-agent council (`multi-agent/README.md`) can point a provider entry at
the same base URL when you want more free capacity than the local machine has.

## What it actually is

- A small program that listens on localhost and forwards each request to
  whichever free provider is available, switching on rate limits, quota,
  errors, timeouts or empty answers.
- Keys stay on your machine, encrypted (`~/.free-llm`, AES-256-GCM), and each
  key is only sent to the provider that issued it.
- No account, no telemetry, no middle server: prompts go from your machine to
  the provider.

## Honest limits

- Free tiers change without notice; provider counts and rate limits move.
- Free models are weaker and slower than paid ones, and quality varies by
  provider. It is a fallback for availability, not a benchmark winner.
- It is third-party software. Read its code before giving it keys; uninstall is
  deleting one folder.
- Nothing in this repository depends on it. The flagships still need the
  hardware documented in the README.
