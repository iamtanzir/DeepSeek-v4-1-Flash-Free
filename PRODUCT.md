# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

Ships as a static folder (`dashboard/`) served from the operator's own machine.
No build step, no CDN, no framework, no network dependency.

## Users

The operator of a local AI stack: one person who owns the hardware, runs the
model servers, and debugs them at night (inferred from the repo: single
maintainer, offline-first instructions, terminal-only setup paths).

Job: *"Tell me what is actually running on this machine right now, what my
hardware can and cannot host, and give me the exact command to fix it."*

## Product Purpose

A read-first console that shows the three layers of this stack in one place —
cloud tier (Oracle free), local tier (Mac / NVIDIA / CPU), and the offline
agent tier (AgenticSeek, n8n, Nod) — plus the endpoint addresses this repo
actually ships. Success: the operator answers "is it up, does it fit, what do
I run next" without opening five terminal tabs.

## Positioning

The only dashboard for this repo that is *honest by construction*: every status
is probed live or explicitly marked unknown, every model row is tied to a real
RAM threshold, and every command shown is the one in `scripts/`. It cannot
invent a green light.

## Operating Context

- Desk, single monitor, often late evening; long sessions next to a terminal.
- Models start and stop by hand; ports are fixed by the repo
  (Ollama `11434`, llama.cpp `8081`, MLX `8080`, n8n `5678`).
- Some layers live on other machines (Oracle VPS, a 3-Mac cluster); the console
  must degrade to "unknown" instead of lying.
- Cyber-tuned models (HIDra, LOREA) exist in this stack for authorized
  red-team, CTF, and lab work only.

## Capabilities and Constraints

- Hardware profiles come from `multi-agent/router-config.json` (8 profiles).
- Model rows are hand-maintained and must stay within the repo's verified
  claims: flagship UD-Q4_K_XL 500.7 GB (512 GB+), legacy IQ1_M 288 GB resident,
  128 GB+ RAM on the Engram SSD-offload path (64 GB slower)
  SSD-offload path.
- No backend. Status arrives from browser probes (subject to CORS) or from an
  optional `stack.json` written by `scripts/stack-status.sh`.
- No telemetry, no analytics, no remote fonts, no external requests except the
  localhost endpoints the operator configured.

## Brand Commitments

Name: the stack is "DeepSeek V4.1 Flash — Free Stack". Voice: terse, factual,
operator-to-operator. No marketing superlatives, no fake benchmarks.

Visual commitments: the console may be expressive — a moving colour field under
smoked glass — but colour never outranks the measurement. The visual direction was
requested by the owner; no code, assets or copy from any reference product is used,
and its address is not stored here.

## Evidence on Hand

- `multi-agent/router-config.json` — real profiles, models, endpoints.
- `agent-automation/README.md` — endpoint table and ports.
- `docs/FINAL-HARDWARE-MODEL-LIST.md` — RAM thresholds.
- `scripts/start-cyber-models.sh`, `scripts/verify-docs.sh` — real commands.
- Absent: live model inventory, GPU utilisation, token spend. Do not fabricate
  these; the console shows them as unknown until a probe or `stack.json`
  supplies them.

## Product Principles

1. Never show a green light that was not measured.
2. The address and the command are the content — copyable beats pretty.
3. One screen answers "what fits here"; the second answers "what next".
4. Degrade honestly: unknown, blocked, and stale are first-class states.
5. The operator's attention is the scarce resource: density and clear state over
   ornament. Atmosphere may be vivid; it must never compete with a reading.

## Accessibility & Inclusion

Body text ≥ 4.5:1 on every surface, large text ≥ 3:1, visible focus ring on all
controls, 40 px minimum touch targets, full keyboard operation, and a
`prefers-reduced-motion` path that removes the one authored animation.
