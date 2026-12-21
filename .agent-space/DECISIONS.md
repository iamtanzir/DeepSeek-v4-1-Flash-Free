# DECISIONS

Append-only. Newest entries go at the bottom; an entry can only be superseded
by a newer entry, never rewritten.

## 2026-12-15 · Adopt Agent Space + Agent Harness for this project

- **Decision:** `.agent-space/` is the single durable project state, and shipping
  follows the Agent Harness gates (tests, CI run id, artifact hash, release).
- **Why:** the owner asked for senior-level discipline so a new session can
  resume without re-reading the whole repo.
- **Alternatives rejected:** chat-only memory; a separate PLAN.md next to the
  existing PRODUCT.md/DESIGN.md docs (a second truth).

## 2026-12-15 · Publisher identity is Tanzir Ahmed; the exe stays unsigned for now

- **Decision:** the publisher name is locked everywhere (app constant, exe
  version resource, landing page, verify-docs guard). The exe ships unsigned
  until a public-CA certificate exists.
- **Why:** a self-signed certificate only produces an untrusted "Security
  Warning" dialog; Windows shows `Publisher: Tanzir Ahmed` only for a
  certificate it trusts. The owner rejected trusting the self-signed one.
- **Alternatives rejected:** self-signed trust (rejected by the owner);
  claiming a signed state that does not exist.

## 2026-12-15 · Keep this stack; learn desktop behaviour from the reference app

- **Decision:** no framework rewrite. The studio stays Python stdlib +
  pywebview/WebView2 + vanilla JS. Before any new feature, study how the
  reference desktop app did the equivalent thing and re-implement the pattern.
- **Why:** the reference app's studio code is AGPL-3.0, so only patterns and
  architecture ideas are usable; its Tauri/FastAPI/React stack is not ours. A
  rewrite would cost weeks and add zero user value.
- **Alternatives rejected:** rewriting in Tauri/React to copy their shape.

## 2026-12-15 · One version source

- **Decision:** `APP_VERSION` in `desktop/studio/__init__.py` is the only
  source. The exe version resource and the top CHANGELOG entry must match it;
  `scripts/verify-docs.sh` fails on drift.
- **Why:** three copies of the version had already drifted (1.3.0 vs 1.6.1).
- **Alternatives rejected:** a root `VERSION` file read by build scripts (a
  second truth to keep in sync; the frozen exe cannot read repo files at
  runtime).

## 2026-12-15 · Streaming is an additive route

- **Decision:** `POST /api/chat/stream` sends server-sent events; `/api/chat`
  stays exactly as it was. Stop aborts the request and the server keeps the
  partial answer, marked stopped.
- **Why:** streaming is what makes the app feel native, and an additive route
  cannot break existing clients or tests.
- **Alternatives rejected:** rewriting `/api/chat` to stream (would break its
  JSON contract and every test using it).

## 2026-12-15 · No published checksum file on the landing page

- **Decision:** `site/downloads/SHA256SUMS.txt` stays removed (the owner asked);
  hashes live in this registry and in release notes instead.
- **Why:** the owner's explicit request; the registry keeps the hash
  discoverable without publishing a separate file.

## 2026-12-15 · Release artifact naming

- **Decision:** from the next release on, GitHub Release assets use the
  versioned name `<Product>-<Target>-v<MAJOR.MINOR.PATCH>.<ext>`. The stable
  download URL (`/downloads/Tanzir-AI-Studio.exe`) keeps serving the latest
  build for the landing page. v1.7.0 shipped as `Tanzir.AI.Studio.exe` and is
  registered as it actually was.
- **Why:** Agent Harness naming rule; never overwrite a published version.
- **Alternatives rejected:** renaming the already-published v1.7.0 asset
  (would replace published bytes under a user's expectation).

## 2026-12-21 · Installer deferred until Inno Setup exists on the PC

- **Decision:** no installer script is shipped yet. Inno Setup (`ISCC.exe`) is
  not installed on this machine, so an `.iss` or build script could not be
  built or run once.
- **Why:** Agent Harness forbids claiming an untested workflow works. A
  half-written installer that nobody ran is worse than the raw exe.
- **Alternatives rejected:** writing the installer blind and marking it
  "should work". Revisit: install Inno Setup, then add `installer/tanzir.iss`
  reading the version from the app.

## 2026-12-21 · Attachments: text on the server, markers in history

- **Decision:** documents are extracted to text by `studio/attach.py` on this
  PC and ride on the live message only; pictures are data URLs sent as
  OpenAI-style image parts for the live message. The saved chat keeps
  `[image]` / `[file: name]` markers instead of bytes. `jina-decision-v1` is
  documented but not wired into chat.
- **Why:** chat storage is plain JSON; embedding megabytes of file bytes
  would bloat it and slow every load. The decision model has a different API
  (typed decisions, not chat), so pretending it is a chat model would be
  dishonest.
- **Alternatives rejected:** storing attachments in chats.json (bloat);
  a new database (project is deliberately JSON-only); forcing the decision
  model into the chat picker.
