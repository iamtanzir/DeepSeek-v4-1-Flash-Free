"""Local HTTP server for Tanzir AI Studio.

Binds 127.0.0.1 only. Every /api call must carry the per-run token that is
injected into the page, so another local page cannot drive the downloader.
"""

from __future__ import annotations

import hmac
import json
import mimetypes
import os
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
from .catalog import CATALOG, QUICK_REPOS
from .hf import HfError, JobManager, inspect_repo
from .machine import models_dir, snapshot

UI_DIR = Path(__file__).resolve().parent.parent / "ui"
ENDPOINTS = [
    {"key": "ollama", "name": "Ollama", "url": "http://127.0.0.1:11434/api/tags", "port": "11434"},
    {"key": "hidra", "name": "HIDra", "url": "http://127.0.0.1:8081/v1/models", "port": "8081"},
    {"key": "lorea", "name": "LOREA", "url": "http://127.0.0.1:8080/v1/models", "port": "8080"},
    {"key": "n8n", "name": "n8n", "url": "http://127.0.0.1:5678/healthz", "port": "5678"},
]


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
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, data, status: int = 200) -> None:
        self._send(status, json.dumps(data).encode("utf-8"), "application/json; charset=utf-8")

    def _error(self, message: str, status: int = 400) -> None:
        self._json({"error": message}, status)

    def _authorized(self) -> bool:
        token = self.headers.get("X-Studio-Token") or ""
        return bool(token) and hmac.compare_digest(token, self.server.token)

    def _body(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > 1_000_000:
            raise ValueError("Expected a JSON body.")
        raw = self.rfile.read(length)
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object.")
        return data

    # ------------------------------ routes -----------------------------

    def do_GET(self) -> None:  # noqa: N802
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
        parsed = urlparse(self.path)
        if not self._authorized():
            self._error("Missing studio token.", 403)
            return
        try:
            data = self._body()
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
                    "uptime_s": int(time.time() - self.server.started),
                }
            )
            return

        if path == "/api/health":
            self._json({"endpoints": probe_all(), "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
            return

        if path == "/api/catalog":
            self._json({"catalog": CATALOG, "quick_repos": QUICK_REPOS})
            return

        if path == "/api/jobs":
            self._json({"jobs": self.server.jobs.list()})
            return

        if path == "/api/hf":
            repo = (query.get("repo") or [""])[0]
            try:
                self._json(inspect_repo(repo))
            except HfError as exc:
                self._error(str(exc), 502)
            return

        self._error("Unknown endpoint.", 404)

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
