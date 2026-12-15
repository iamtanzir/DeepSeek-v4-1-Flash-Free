# Free-LLM Router (optional, third-party)

An optional local router that puts many free AI provider tiers behind one
OpenAI/Anthropic-compatible address. It is a separate MIT-licensed project, not
part of this repository; this repo never starts it for you.

- **Project:** [nejib1/Free-LLM](https://github.com/nejib1/Free-LLM)
- **Address:** `http://localhost:4000/v1` (dashboard at `http://localhost:4000`)
- **Model aliases:** `auto`, `auto:coding`, `auto:fast`, `auto:smart`, or any model id
- **Scale it advertises:** 470+ free models from 82 providers, checked daily
- **Account:** none. Keys are optional; without any it runs in guest mode.

Two related third-party projects are documented at the end of this file:
[FreeLLMAPI](https://github.com/tashfeenahmed/freellmapi), an alternative local
gateway on port 3001, and
[awesome-freellm-apis](https://github.com/open-free-llm-api/awesome-freellm-apis),
a directory of free provider APIs (where the keys for either gateway come from).
None of the three is part of this repository, and nothing here starts any of them.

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

In Tanzir AI Studio, open **Connections**, pick the **Free-LLM Router** preset
(or type the address by hand), press **Test connection** — it probes `/models`
and fills the model picker — then **Connect & save** with model `auto`.

The same project ships an Agent Skill (`skills/free-llm-apis/SKILL.md` in its
repository). Tanzir AI Studio can fetch it through **Skills → Pull** from
`https://raw.githubusercontent.com/nejib1/Free-LLM/main/skills/free-llm-apis/SKILL.md`;
the rules are shown for approval first and nothing executes.

## What it actually is

- A small program that listens on localhost and forwards each request to
  whichever free provider is available, switching on rate limits, quota,
  errors, timeouts or empty answers.
- Keys stay on your machine, encrypted (`~/.free-llm`, AES-256-GCM), and each
  key is only sent to the provider that issued it.
- No account, no telemetry, no middle server: prompts go from your machine to
  the provider.

## Alternative local gateway: FreeLLMAPI (optional, third-party)

[FreeLLMAPI](https://github.com/tashfeenahmed/freellmapi) (MIT) is a separate
local gateway with the same shape: many free provider keys behind one
OpenAI-compatible address, with the key encrypted on your machine and automatic
failover when a provider rate-limits.

- **Address:** `http://127.0.0.1:3001/v1` (dashboard at `http://127.0.0.1:3001`)
- **Key:** the dashboard issues one unified key; that key — not the provider
  keys — goes into Tanzir AI Studio's **Connections** (FreeLLMAPI preset) or any
  other OpenAI-compatible client. Press **Test connection** there to list its
  models before you pick one.
- **Install:** a signed Windows app from the Microsoft Store, an unsigned
  `.exe`/portable zip from its GitHub releases (SmartScreen may warn — verify
  the SHA-256 its docs point at), or Docker (`ghcr.io/tashfeenahmed/freellmapi`,
  port 3001 published on loopback by default). Read any install script before
  piping it into a shell.
- **Honest limit:** new free models reach the free catalog as a monthly
  snapshot (about 30 days later); same-day catalog updates are its paid tier
  ($19/year at the time of writing). The router itself is the open-source part.

Pick one gateway, not both: this stack's preset list carries both because they
listen on different ports, but your keys only need to live in one of them.

## Where the free keys come from: awesome-freellm-apis

[awesome-freellm-apis](https://github.com/open-free-llm-api/awesome-freellm-apis)
(MIT) is a directory, not a gateway: 298+ free LLM APIs from 23 providers, with
base URLs, rate limits and whether a credit card or phone verification is
needed. Free tiers move often; treat its numbers as a starting point and check
the provider's own page.

Two ways to use it with this stack:

- **Through a gateway** (above): paste provider keys into the router dashboard
  and let it fail over between them.
- **Directly:** in Tanzir AI Studio's **Connections**, choose **Custom
  endpoint**, paste a provider's base URL and your key for it, test, and save.
  The awesome list's own starter example is Groq (no credit card, 30 RPM free
  tier at the time of writing).

## Honest limits

- Free tiers change without notice; provider counts and rate limits move.
- Free models are weaker and slower than paid ones, and quality varies by
  provider. It is a fallback for availability, not a benchmark winner.
- It is third-party software. Read its code before giving it keys; uninstall is
  deleting one folder.
- Nothing in this repository depends on it. The flagships still need the
  hardware documented in the README.
