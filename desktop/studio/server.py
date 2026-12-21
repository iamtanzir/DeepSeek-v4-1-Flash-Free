"""Local HTTP server for Tanzir AI Studio.

Binds 127.0.0.1 only. Every /api call must carry the per-run token that is
injected into the page, so another local page cannot drive the downloader.
"""

from __future__ import annotations

import base64
import hmac
import json
import mimetypes
import os
import re
import secrets
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import APP_NAME, APP_VERSION, LICENSE, PUBLISHER
from .attach import MAX_TEXT_CHARS, AttachError, extract
from .catalog import CATALOG, QUICK_REPOS
from .chat import (
    ChatError,
    ChatStore,
    SettingsStore,
    build_messages,
    chat_completion,
    chat_completion_stream,
    distill_skills,
    learn_from_turn,
    test_endpoint,
)
from .hf import HfError, JobManager, inspect_repo
from .machine import data_dir, models_dir, setup_checks, snapshot
from .pull import PullError, resolve as resolve_skill
from .skills import SkillError, SkillStore

UI_DIR = Path(__file__).resolve().parent.parent / "ui"
SECURITY_HEADERS = (
    ("X-Frame-Options", "DENY"),
    ("Referrer-Policy", "no-referrer"),
    (
        "Content-Security-Policy",
        "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
        "script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; "
        "form-action 'self'",
    ),
)
ENDPOINTS = [
    {"key": "ollama", "name": "Ollama", "url": "http://127.0.0.1:11434/api/tags", "port": "11434"},
    {"key": "hidra", "name": "HIDra", "url": "http://127.0.0.1:8081/v1/models", "port": "8081"},
    {"key": "lorea", "name": "LOREA", "url": "http://127.0.0.1:8080/v1/models", "port": "8080"},
    {"key": "n8n", "name": "n8n", "url": "http://127.0.0.1:5678/healthz", "port": "5678"},
]

# Request bodies differ by route: attachments and pictures are large, the rest is small.
BODY_LIMITS = {
    "/api/attach": 8_000_000,
    "/api/chat": 6_000_000,
    "/api/chat/stream": 6_000_000,
}
DEFAULT_BODY_LIMIT = 1_000_000

IMAGE_PREFIXES = (
    "data:image/png;base64,",
    "data:image/jpeg;base64,",
    "data:image/webp;base64,",
    "data:image/gif;base64,",
)
MAX_IMAGE_CHARS = 4_500_000


def probe_one(endpoint: dict) -> dict:
    started = time.perf_counter()
    headers = {"User-Agent": "TanzirAIStudio/1.0"}
    try:
        with urllib.request.urlopen(
            urllib.request.Request(endpoint["url"], headers=headers), timeout=1.2
        ) as res:
            res.read(2048)
            ms = int((time.perf_counter() - started) * 1000)
            return {**endpoint, "state": "live", "detail": f"Live · {ms} ms"}
    except urllib.error.HTTPError as exc:
        ms = int((time.perf_counter() - started) * 1000)
        return {**endpoint, "state": "down", "detail": f"Down · HTTP {exc.code} · {ms} ms"}
    except (urllib.error.URLError, TimeoutError, OSError):
        return {**endpoint, "state": "down", "detail": "Unreachable · 1.2 s"}


def probe_all() -> list[dict]:
    with ThreadPoolExecutor(max_workers=len(ENDPOINTS)) as pool:
        return list(pool.map(probe_one, ENDPOINTS))


def ollama_models() -> list[dict]:
    url = "http://127.0.0.1:11434/api/tags"
    try:
        with urllib.request.urlopen(
            urllib.request.Request(url, headers={"User-Agent": "TanzirAIStudio/1.0"}), timeout=1.2
        ) as res:
            data = json.loads(res.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return []
    models = []
    for item in data.get("models") or []:
        models.append(
            {
                "name": item.get("name") or "",
                "size": item.get("size") or 0,
                "modified": item.get("modified_at") or "",
            }
        )
    return models


def downloaded_files() -> list[dict]:
    root = models_dir()
    if not root.exists():
        return []
    found = []
    for path in root.rglob("*"):
        if not path.is_file() or path.name.endswith(".part"):
            continue
        try:
            size = path.stat().st_size
        except OSError:
            continue
        rel = path.relative_to(root).as_posix()
        found.append({"path": rel, "size": size})
    found.sort(key=lambda f: -f["size"])
    return found[:500]


class StudioServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address: tuple[str, int], token: str) -> None:
        super().__init__(address, StudioHandler)
        self.token = token
        self.jobs = JobManager()
        self.started = time.time()
        root = data_dir()
        self.skills = SkillStore(root / "skills.json")
        self.chats = ChatStore(root / "chats.json")
        self.settings = SettingsStore(root / "settings.json")


class StudioHandler(BaseHTTPRequestHandler):
    server: StudioServer
    server_version = "TanzirAIStudio/1.0"

    def log_message(self, fmt: str, *args) -> None:  # keep the console quiet
        pass

    # ----------------------------- helpers -----------------------------

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if content_type.startswith("text/html"):
            for name, value in SECURITY_HEADERS:
                self.send_header(name, value)
        self.end_headers()
        if self.command != "HEAD":
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
                pass  # the client went away; nothing to answer to

    def _json(self, data, status: int = 200) -> None:
        self._send(status, json.dumps(data).encode("utf-8"), "application/json; charset=utf-8")

    def _error(self, message: str, status: int = 400) -> None:
        self._json({"error": message}, status)

    def _authorized(self) -> bool:
        token = self.headers.get("X-Studio-Token") or ""
        return bool(token) and hmac.compare_digest(token, self.server.token)

    def _body(self, limit: int = DEFAULT_BODY_LIMIT) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > limit:
            raise ValueError("Expected a JSON body.")
        raw = self.rfile.read(length)
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object.")
        return data

    def _clean_image(self, raw) -> str:
        """A picture as an OpenAI-style data URL, or '' when none is sent."""
        image = str(raw or "").strip()
        if not image:
            return ""
        if not image.startswith(IMAGE_PREFIXES) or len(image) > MAX_IMAGE_CHARS:
            raise ValueError("A picture must be a PNG, JPEG, WebP or GIF under about 3 MB.")
        return image

    def _host_ok(self) -> bool:
        """Only answer requests addressed to this machine (defends against DNS rebinding)."""
        host = (self.headers.get("Host") or "").strip()
        match = re.match(r"^(\[[^\]]+\]|[^:]+)(?::\d+)?$", host)
        name = (match.group(1) if match else "").strip("[]").lower()
        if name in ("127.0.0.1", "localhost", "::1"):
            return True
        self._error("This studio only answers requests addressed to 127.0.0.1.", 403)
        return False

    # ------------------------------ routes -----------------------------

    def do_GET(self) -> None:  # noqa: N802
        if not self._host_ok():
            return
        parsed = urlparse(self.path)
        path = parsed.path
        if path.startswith("/api/"):
            if not self._authorized():
                self._error("Missing studio token.", 403)
                return
            self._api_get(path, parse_qs(parsed.query))
            return
        self._static(path)

    def do_HEAD(self) -> None:  # noqa: N802
        self.do_GET()

    def do_POST(self) -> None:  # noqa: N802
        if not self._host_ok():
            return
        parsed = urlparse(self.path)
        if not self._authorized():
            self._error("Missing studio token.", 403)
            return
        try:
            data = self._body(BODY_LIMITS.get(parsed.path, DEFAULT_BODY_LIMIT))
        except (ValueError, json.JSONDecodeError) as exc:
            self._error(str(exc) or "Invalid JSON.")
            return

        if parsed.path == "/api/jobs":
            repo = str(data.get("repo") or "")
            files = data.get("files") or []
            if not isinstance(files, list):
                self._error("files must be a list.")
                return
            try:
                jobs = self.server.jobs.submit(repo, files[:64])
            except HfError as exc:
                self._error(str(exc))
                return
            self._json({"jobs": jobs}, 201)
            return

        if parsed.path == "/api/jobs/cancel":
            ok = self.server.jobs.cancel(str(data.get("id") or ""))
            self._json({"cancelled": ok})
            return

        if parsed.path == "/api/settings":
            try:
                self._json({"settings": self.server.settings.update(data)})
            except ChatError as exc:
                self._error(str(exc))
            return

        if parsed.path == "/api/attach":
            name = str(data.get("name") or "file")[:160]
            try:
                blob = base64.b64decode(str(data.get("data") or ""), validate=True)
            except ValueError:
                self._error("data must be base64.")
                return
            try:
                text = extract(name, blob)
            except AttachError as exc:
                self._error(str(exc))
                return
            self._json({"name": name, "chars": len(text), "text": text})
            return

        if parsed.path == "/api/settings/test":
            saved = self.server.settings.raw()
            base = str(data.get("base_url") or saved["base_url"])
            typed_key = str(data.get("api_key") or "").strip()
            try:
                result = test_endpoint(base, typed_key or saved["api_key"])
            except ChatError as exc:
                self._error(str(exc))
                return
            self._json({**result, "base_url": base.rstrip("/")})
            return

        if parsed.path == "/api/skills":
            try:
                skill = self.server.skills.add(
                    str(data.get("text") or ""),
                    scope=str(data.get("scope") or "global"),
                    source=str(data.get("source") or "user"),
                    origin=str(data.get("origin") or ""),
                )
                self._json({"skill": skill, "skills": self.server.skills.list()}, 201)
            except SkillError as exc:
                self._error(str(exc))
            return

        if parsed.path == "/api/skills/pull":
            try:
                pulled = resolve_skill(str(data.get("url") or ""))
                self._json(pulled)
            except PullError as exc:
                self._error(str(exc), 502)
            return

        if parsed.path == "/api/skills/update":
            try:
                skill = self.server.skills.update(
                    str(data.get("id") or ""),
                    text=data.get("text"),
                    pinned=data.get("pinned") if isinstance(data.get("pinned"), bool) else None,
                )
                self._json({"skill": skill, "skills": self.server.skills.list()})
            except SkillError as exc:
                self._error(str(exc))
            return

        if parsed.path == "/api/skills/delete":
            deleted = self.server.skills.delete(str(data.get("id") or ""))
            self._json({"deleted": deleted, "skills": self.server.skills.list()})
            return

        if parsed.path == "/api/skills/distill":
            settings = self.server.settings.raw()
            try:
                chat = self.server.chats.get(str(data.get("chat_id") or ""))
                proposals = distill_skills(
                    settings["base_url"], settings["api_key"], settings["model"], chat
                )
                self._json({"proposals": proposals})
            except (ChatError, SkillError) as exc:
                self._error(str(exc), 502)
            return

        if parsed.path == "/api/chats":
            self._json({"chat": self.server.chats.create(self.server.settings.raw()["model"])}, 201)
            return

        if parsed.path == "/api/chat/delete":
            self._json({"deleted": self.server.chats.delete(str(data.get("chat_id") or ""))})
            return

        if parsed.path == "/api/chat":
            self._chat(data)
            return

        if parsed.path == "/api/chat/stream":
            self._chat_stream(data)
            return

        if parsed.path == "/api/reveal":
            target = str(data.get("target") or "models")
            folder = models_dir() if target == "models" else models_dir().parent
            folder.mkdir(parents=True, exist_ok=True)
            try:
                os.startfile(str(folder))  # type: ignore[attr-defined]
            except OSError as exc:
                self._error(f"Could not open the folder: {exc}", 500)
                return
            self._json({"opened": str(folder)})
            return

        self._error("Unknown endpoint.", 404)

    def _api_get(self, path: str, query: dict) -> None:
        if path == "/api/status":
            self._json(
                {
                    "app": {
                        "name": APP_NAME,
                        "version": APP_VERSION,
                        "publisher": PUBLISHER,
                        "license": LICENSE,
                    },
                    "machine": snapshot(),
                    "endpoints": [{"key": e["key"], "name": e["name"], "port": e["port"]} for e in ENDPOINTS],
                    "catalog": CATALOG,
                    "quick_repos": QUICK_REPOS,
                    "ollama": ollama_models(),
                    "downloads": downloaded_files(),
                    "downloads_active": self.server.jobs.active(),
                    "hf_token": bool(
                        os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
                    ),
                    "settings": self.server.settings.get(),
                    "skills": self.server.skills.list(),
                    "chats": self.server.chats.list(),
                    "uptime_s": int(time.time() - self.server.started),
                }
            )
            return

        if path == "/api/health":
            self._json({"endpoints": probe_all(), "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
            return

        if path == "/api/setup":
            self._json({**setup_checks(), "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
            return

        if path == "/api/catalog":
            self._json({"catalog": CATALOG, "quick_repos": QUICK_REPOS})
            return

        if path == "/api/jobs":
            self._json({"jobs": self.server.jobs.list()})
            return

        if path == "/api/settings":
            self._json({"settings": self.server.settings.get()})
            return

        if path == "/api/skills":
            self._json({"skills": self.server.skills.list()})
            return

        if path == "/api/chats":
            self._json({"chats": self.server.chats.list()})
            return

        if path == "/api/chat":
            chat_id = (query.get("id") or [""])[0]
            try:
                self._json({"chat": self.server.chats.get(chat_id)})
            except ChatError as exc:
                self._error(str(exc), 404)
            return

        if path == "/api/hf":
            repo = (query.get("repo") or [""])[0]
            try:
                self._json(inspect_repo(repo))
            except HfError as exc:
                self._error(str(exc), 502)
            return

        self._error("Unknown endpoint.", 404)

    def _chat(self, data: dict) -> None:
        text = str(data.get("text") or "").strip()
        if not text:
            self._error("Write a message first.")
            return
        if len(text) > 8000:
            self._error("Keep one message under 8000 characters.")
            return

        try:
            image = self._clean_image(data.get("image"))
        except ValueError as exc:
            self._error(str(exc))
            return
        context = str(data.get("file_text") or "")[:MAX_TEXT_CHARS]
        file_name = str(data.get("file_name") or "")[:120]

        settings = self.server.settings.raw()
        try:
            chat = self.server.chats.get(str(data.get("chat_id") or ""))
        except ChatError as exc:
            self._error(str(exc), 404)
            return

        marker = (" [image]" if image else "") + (f" [file: {file_name}]" if context else "")
        chat = self.server.chats.append(chat["id"], "user", text + marker)
        use_skills = data.get("use_skills") is not False
        skills = self.server.skills.for_prompt(settings["model"]) if use_skills else []
        messages = build_messages(chat, skills, settings, text, image=image, context=context)
        try:
            reply = chat_completion(settings["base_url"], settings["api_key"], settings["model"], messages)
        except ChatError as exc:
            self._json({"error": str(exc), "chat": chat}, 502)
            return

        chat = self.server.chats.append(chat["id"], "assistant", reply or "(empty answer)")
        self.server.skills.mark_used([s["id"] for s in skills])

        learned = []
        for text_skill in learn_from_turn(text):
            try:
                learned.append(self.server.skills.add(text_skill, source="learned"))
            except SkillError:
                continue

        self._json(
            {
                "chat": chat,
                "reply": reply,
                "learned": learned,
                "applied": [{"id": s["id"], "text": s["text"]} for s in skills],
                "skills": self.server.skills.list(),
                "chats": self.server.chats.list(),
            }
        )

    def _chat_stream(self, data: dict) -> None:
        """Answer a chat message as server-sent events, one delta at a time.

        The reply is stored exactly like /api/chat stores it; a client that
        disconnects (the Stop button) keeps the partial answer, marked as
        stopped, so nothing said is lost.
        """
        text = str(data.get("text") or "").strip()
        if not text:
            self._error("Write a message first.")
            return
        if len(text) > 8000:
            self._error("Keep one message under 8000 characters.")
            return

        try:
            image = self._clean_image(data.get("image"))
        except ValueError as exc:
            self._error(str(exc))
            return
        context = str(data.get("file_text") or "")[:MAX_TEXT_CHARS]
        file_name = str(data.get("file_name") or "")[:120]

        settings = self.server.settings.raw()
        try:
            chat = self.server.chats.get(str(data.get("chat_id") or ""))
        except ChatError as exc:
            self._error(str(exc), 404)
            return

        marker = (" [image]" if image else "") + (f" [file: {file_name}]" if context else "")
        chat = self.server.chats.append(chat["id"], "user", text + marker)
        use_skills = data.get("use_skills") is not False
        skills = self.server.skills.for_prompt(settings["model"]) if use_skills else []
        messages = build_messages(chat, skills, settings, text, image=image, context=context)

        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Connection", "close")
        self.end_headers()

        def emit(payload: dict) -> bool:
            try:
                self.wfile.write(f"data: {json.dumps(payload)}\n\n".encode("utf-8"))
                self.wfile.flush()
                return True
            except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
                return False

        parts: list[str] = []
        stopped = False
        try:
            for delta in chat_completion_stream(
                settings["base_url"], settings["api_key"], settings["model"], messages
            ):
                parts.append(delta)
                if not emit({"delta": delta}):
                    stopped = True
                    break
        except ChatError as exc:
            partial = "".join(parts)
            if partial:
                self.server.chats.append(chat["id"], "assistant", partial + "\n\n(stopped: error)")
            emit({"error": str(exc)})
            emit({"done": True})
            return

        answer = "".join(parts)
        if stopped:
            self.server.chats.append(
                chat["id"], "assistant", (answer + "\n\n(stopped)") if answer else "(stopped)"
            )
            return

        chat = self.server.chats.append(chat["id"], "assistant", answer or "(empty answer)")
        self.server.skills.mark_used([s["id"] for s in skills])

        learned = []
        for text_skill in learn_from_turn(text):
            try:
                learned.append(self.server.skills.add(text_skill, source="learned"))
            except SkillError:
                continue

        emit(
            {
                "done": True,
                "chat": chat,
                "reply": answer,
                "learned": learned,
                "applied": [{"id": s["id"], "text": s["text"]} for s in skills],
                "skills": self.server.skills.list(),
                "chats": self.server.chats.list(),
            }
        )

    def _static(self, path: str) -> None:
        if path in ("", "/"):
            path = "/index.html"
        rel = path.lstrip("/").split("?", 1)[0]
        target = (UI_DIR / rel).resolve()
        if UI_DIR not in target.parents and target != UI_DIR:
            self._error("Not found.", 404)
            return
        if not target.is_file():
            self._error("Not found.", 404)
            return
        if target.name == "index.html":
            html = target.read_text(encoding="utf-8")
            html = html.replace("__STUDIO_TOKEN__", self.server.token)
            self._send(200, html.encode("utf-8"), "text/html; charset=utf-8")
            return
        ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        self._send(200, target.read_bytes(), ctype)


def serve() -> tuple[StudioServer, str, str]:
    """Bind the first free port in 8899–8919 and return (server, url, token).

    The caller decides whether to serve in this thread or a worker thread.
    """
    token = secrets.token_urlsafe(24)
    last_error: OSError | None = None
    for port in range(8899, 8920):
        try:
            server = StudioServer(("127.0.0.1", port), token)
        except OSError as exc:
            last_error = exc
            continue
        return server, f"http://127.0.0.1:{port}/", token
    raise RuntimeError(f"No free local port in 8899–8919: {last_error}")
