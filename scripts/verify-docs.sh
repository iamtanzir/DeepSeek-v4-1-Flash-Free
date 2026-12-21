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
if grep -rn 'wici\.ai' --include='*.md' --include='*.sh' --include='*.ps1' --include='*.py' --include='*.json' --include='*.yml' --include='*.yaml' --include='*.html' --include='*.css' --include='*.js' . ; then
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
  docs/FREE-LLM-ROUTER.md \
  docs/IMPECCABLE-SKILL.md \
  PRODUCT.md \
  DESIGN.md \
  dashboard/index.html \
  dashboard/assets/app.css \
  dashboard/assets/app.js \
  dashboard/README.md \
  dashboard/stack.json \
  dashboard/assets/fonts/bricolage-grotesque-latin.woff2 \
  dashboard/assets/fonts/jetbrains-mono-latin.woff2 \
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

# 11b. Free-LLM Router stays optional, documented and honest.
grep -qF 'docs/FREE-LLM-ROUTER.md' README.md || fail "README must link docs/FREE-LLM-ROUTER.md"
grep -qF 'irm https://free-llm.com/install.ps1 | iex' docs/FREE-LLM-ROUTER.md || fail "missing Windows install command"
grep -qF 'http://localhost:4000/v1' docs/FREE-LLM-ROUTER.md || fail "missing router endpoint"
grep -qiE 'third-party' docs/FREE-LLM-ROUTER.md || fail "router doc must say it is third-party/optional"
grep -qF 'https://github.com/nejib1/Free-LLM' docs/FREE-LLM-ROUTER.md || fail "router doc must link the nejib1/Free-LLM project"
grep -qF 'https://github.com/tashfeenahmed/freellmapi' docs/FREE-LLM-ROUTER.md || fail "router doc must link the FreeLLMAPI project"
grep -qF 'https://github.com/open-free-llm-api/awesome-freellm-apis' docs/FREE-LLM-ROUTER.md || fail "router doc must link the awesome-freellm-apis directory"
grep -qF '127.0.0.1:3001/v1' desktop/ui/index.html || fail "studio Connections must keep the FreeLLMAPI preset"

# 12. Stack Console stays static, offline and honest.
grep -qF 'dashboard/README.md' README.md || fail "README must link dashboard/README.md"
grep -qF 'dashboard' scripts/stack-status.sh || fail "scripts/stack-status.sh must write into dashboard/"
if grep -nE 'https?://(fonts\.googleapis|fonts\.gstatic|cdn\.|unpkg\.com|jsdelivr)' dashboard/index.html dashboard/assets/app.css dashboard/assets/app.js ; then
  fail "dashboard must not pull external fonts or scripts"
fi
# Endpoint ports must match between the console and the status script.
for port in 11434 8081 8080 5678; do
  grep -qF ":$port" dashboard/assets/app.js || fail "app.js missing endpoint port $port"
  grep -qF ":$port" scripts/stack-status.sh || fail "stack-status.sh missing endpoint port $port"
done
# Never ship a green lamp as a static default.
grep -q 'data-state="unknown"' dashboard/index.html || fail "lamps must start unknown, never green"

# 13. Tanzir AI Studio stays local-only, offline and attributable.
for f in \
  desktop/app.py \
  desktop/studio/server.py \
  desktop/studio/hf.py \
  desktop/studio/machine.py \
  desktop/studio/catalog.py \
  desktop/studio/skills.py \
  desktop/studio/pull.py \
  desktop/studio/chat.py \
  desktop/studio/secret.py \
  desktop/tests/test_studio.py \
  desktop/ui/index.html \
  desktop/ui/assets/app.css \
  desktop/ui/assets/studio.css \
  desktop/ui/assets/studio.js \
  desktop/ui/assets/icon.svg \
  desktop/assets/studio.ico \
  desktop/studio.spec \
  desktop/version_info.txt \
  desktop/requirements.txt \
  desktop/README.md \
  site/index.html \
  site/assets/site.css \
  site/assets/site.js \
  site/assets/icon.svg \
  site/_headers \
  wrangler.jsonc \
  scripts/build-site.ps1 \
  scripts/sign-exe.ps1 \
  scripts/release.ps1 \
  .github/workflows/studio-tests.yml
do
  [ -f "$f" ] || fail "missing required file: $f"
done
grep -qF 'desktop/README.md' README.md || fail "README must link desktop/README.md"
grep -qF 'PUBLISHER = "Tanzir Ahmed"' desktop/studio/__init__.py || fail "the publisher identity must stay Tanzir Ahmed"
grep -qF "StringStruct('CompanyName', 'Tanzir Ahmed')" desktop/version_info.txt || fail "the exe version resource must keep Tanzir Ahmed as CompanyName"
grep -qF 'Tanzir Ahmed' site/index.html || fail "landing page must name the publisher"
grep -qF '127.0.0.1' desktop/studio/server.py || fail "desktop server must bind loopback"
grep -qF 'X-Studio-Token' desktop/studio/server.py || fail "desktop API must stay token-guarded"
grep -qF 'Skills this user taught you' desktop/studio/skills.py || fail "learned skills must reach the prompt"
grep -qF 'CryptProtectData' desktop/studio/secret.py || fail "stored API keys must stay encrypted"
grep -qF 'Only https:// addresses can be pulled' desktop/studio/pull.py || fail "skill pulls must stay https-only"
grep -qF 'MAX_BYTES = 256 * 1024' desktop/studio/pull.py || fail "skill pulls must stay size-capped"
grep -qF '_host_ok' desktop/studio/server.py || fail "the studio server must validate the Host header"
grep -qF 'Content-Security-Policy' desktop/studio/server.py || fail "the studio UI must ship a CSP"
grep -qF 'Content-Security-Policy' site/_headers || fail "the landing page must ship a CSP"
grep -qF 'frame-ancestors' site/_headers || fail "the landing page must refuse framing"
if grep -qE '^(import|from) (requests|httpx|aiohttp)' desktop/studio/*.py ; then
  fail "desktop backend must stay on the standard library for HTTP"
fi
# The landing page download button must point at the file the build script copies.
grep -qF 'downloads/Tanzir-AI-Studio.exe' site/index.html || fail "landing page download href missing"
grep -qF 'rel="icon"' site/index.html || fail "landing page must declare its icon"

grep -qF 'https://www.supportkori.com/tanzirahmed' site/index.html || fail "landing page must link developer support"
if grep -qF 'github.com/iamtanzir/DeepSeek-v4-1-Flash-Free' site/index.html ; then
  fail "landing page must not repeat the repository URL"
fi
grep -qF 'site\downloads\Tanzir-AI-Studio.exe' scripts/build-site.ps1 || fail "build-site.ps1 must copy the exe to site/downloads"
if grep -nE 'https?://(fonts\.googleapis|fonts\.gstatic|cdn\.|unpkg\.com|jsdelivr)' site/index.html site/assets/site.css site/assets/site.js ; then
  fail "landing page must not pull external fonts or scripts"
fi
if grep -rn 'unslothai' --include='*.md' --include='*.py' --include='*.js' --include='*.html' --include='*.css' --include='*.json' --include='*.jsonc' --include='*.spec' --include='*.txt' --include='*.ps1' desktop site README.md CHANGELOG.md ; then
  fail "do not store the unslothai repository URL in this project"
fi

# 14. One version everywhere: app, exe resource and changelog must agree.
app_ver="$(sed -nE 's/^APP_VERSION = "([^"]+)".*/\1/p' desktop/studio/__init__.py)"
[ -n "$app_ver" ] || fail "APP_VERSION missing in desktop/studio/__init__.py"
grep -qF "StringStruct('FileVersion', '$app_ver')" desktop/version_info.txt || fail "version_info.txt FileVersion must match APP_VERSION ($app_ver)"
grep -qF "StringStruct('ProductVersion', '$app_ver')" desktop/version_info.txt || fail "version_info.txt ProductVersion must match APP_VERSION ($app_ver)"
ver_tuple="$(printf '%s' "$app_ver" | sed 's/\./, /g')"
grep -qF "filevers=($ver_tuple, 0)" desktop/version_info.txt || fail "version_info.txt filevers tuple must match APP_VERSION ($app_ver)"
top_ver="$(sed -nE 's/^## \[([0-9]+\.[0-9]+\.[0-9]+)\].*/\1/p' CHANGELOG.md | head -n 1)"
[ "$top_ver" = "$app_ver" ] || fail "CHANGELOG top version ($top_ver) must match APP_VERSION ($app_ver)"

echo "All documentation checks passed."
