#!/usr/bin/env bash
# Verify documentation claims and repository hygiene.
# Run: bash scripts/verify-docs.sh
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

fail() { printf 'FAIL: %s\n' "$*" >&2; exit 1; }

# 1. No unresolved merge conflict markers.
if git grep -nE '^(<<<<<<<|=======|>>>>>>>)' -- . ':!*.docx' >/dev/null 2>&1; then
  git grep -nE '^(<<<<<<<|=======|>>>>>>>)' -- . ':!*.docx' || true
  fail "unresolved conflict marker found"
fi

# 2. No invalid local Ollama command in docs.
# The string may appear only in explicit "do not use" / "no longer used" context.
invalid_ollama="$(grep -rn 'ollama pull deepseek-v4.1-flash' --include='*.md' . | grep -vE 'do not use|no longer used|only ships|:cloud|old version|told people|Removed invalid|removed invalid' || true)"
if [ -n "$invalid_ollama" ]; then
  printf '%s\n' "$invalid_ollama" >&2
  fail "invalid Ollama command found (Ollama only ships :cloud tags for V4.1-Flash)"
fi

# 3. No stale hardware overclaims.
if grep -rnE '128GB.*all models|all models.*128GB|256GB.*all models|all models.*256GB|M6 Ultra' --include='*.md' . ; then
  fail "stale hardware overclaim found"
fi

# 4. No external product-site URL stored in code/docs.
if grep -rn 'wici\.ai' --include='*.md' --include='*.sh' --include='*.ps1' --include='*.py' --include='*.json' --include='*.yml' --include='*.yaml' . ; then
  fail "external product-site URL found"
fi

# 5. Required docs and scripts exist.
for f in \
  README.md \
  docs/SSD-OFFLOAD-RUNTIME.md \
  multi-agent/README.md \
  multi-agent/CLUSTER-GUIDE.md \
  offline-ai-studio/README.md \
  offline-ai-studio/MAC-OFFLINE-SETUP.md \
  agent-automation/README.md \
  agent-automation/UNIFIED-OFFLINE-STACK.md \
  agent-automation/config.ini.example \
  docs/UNSLOTH-VS-GUAARDVARK.md \
  docs/GUAARDVARK-OPTIONAL.md \
  docs/IMPECCABLE-SKILL.md \
  agent-automation/scripts/start-cyber-models.sh \
  scripts/backup-r2.sh \
  scripts/restore-r2.sh \
  scripts/infer-ssd-setup.sh \
  scripts/infer-ssd-setup.ps1 \
  multi-agent/router.py \
  multi-agent/router-config.json
do
  [ -f "$f" ] || fail "missing required file: $f"
done

# 6. Required documentation sections exist.
for section in 'Read this before you download 400 GB' 'Flagship hardware reality check' '## 🧩 Services' '## 🆓 Cost & limits' '## 🧱 Project structure' '## 🐞 Troubleshooting'; do
  grep -qF "$section" README.md || fail "README missing section: $section"
done

# 7. Key claims must be present and qualified.
grep -qF 'Muse Spark Open 816B · UD-Q4_K_XL' README.md || fail "missing Muse Spark reference"
grep -qF 'Free · No subscription · No login required' README.md || fail "missing free/no-subscription badge"
grep -qF 'InferSSD — "The world' README.md || fail "missing InferSSD vendor-claim wording"
grep -qF 'docs/SSD-OFFLOAD-RUNTIME.md' README.md || fail "missing SSD-offload doc reference"
grep -qF 'docs/banner.svg' README.md || fail "README must reference docs/banner.svg"
grep -qF 'multi-agent/README.md' README.md || fail "missing multi-agent reference"
grep -qF 'offline-ai-studio/MAC-OFFLINE-SETUP.md' README.md || fail "missing offline studio reference"

# 8. Apple MLX cluster reference is cited where the 4-Mac cluster is claimed.
for f in README.md multi-agent/README.md offline-ai-studio/README.md; do
  if grep -q '36.73' "$f"; then
    grep -q 'machinelearning.apple.com/research/mlx-distributed-inference' "$f" || fail "missing Apple MLX source link in $f"
  fi
done

# 9. Colab guide must not imply it runs the 552B model.
grep -q 'deepseek-r1:8b' colab/README.md || fail "Colab guide must state it runs deepseek-r1:8b"

# 10. Backup script must not upload models to R2 by default.
grep -q -- '--include-models' scripts/backup-r2.sh || fail "backup-r2.sh missing --include-models option"
grep -q 'INCLUDE_MODELS" = "1"' scripts/backup-r2.sh || fail "backup-r2.sh must gate model upload behind --include-models"

# 11. Impeccable design skill reference stays linked with official sources.
grep -qF 'https://github.com/pbakaus/impeccable' docs/IMPECCABLE-SKILL.md || fail "missing Impeccable GitHub link"
grep -qF 'npx impeccable install' docs/IMPECCABLE-SKILL.md || fail "missing Impeccable install command"
grep -qF 'docs/IMPECCABLE-SKILL.md' README.md || fail "README must link docs/IMPECCABLE-SKILL.md"

echo "All documentation checks passed."
