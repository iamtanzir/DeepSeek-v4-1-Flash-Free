"""Hugging Face repository inspection and resumable downloads.

Only the model host named in the UI is contacted. No telemetry, no background
traffic. Downloads stream to ``<models dir>/<owner>/<repo>/<file>`` and resume
from a ``.part`` file when the same file is requested again.
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .machine import models_dir

API = "https://huggingface.co/api/models/{repo}?blobs=true"
RESOLVE = "https://huggingface.co/{repo}/resolve/main/{file}"
USER_AGENT = "TanzirAIStudio/1.0 (+local desktop app)"
REPO_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*/[A-Za-z0-9][A-Za-z0-9._-]*$")
CHUNK = 1024 * 1024


class HfError(RuntimeError):
    pass


def valid_repo(repo: str) -> bool:
    return bool(REPO_RE.match(repo or ""))


def _request(url: str, headers: dict | None = None) -> urllib.request.Request:
    merged = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
    if token:
        merged["Authorization"] = f"Bearer {token}"
    if headers:
        merged.update(headers)
    return urllib.request.Request(url, headers=merged)


def inspect_repo(repo: str, timeout: float = 20.0) -> dict:
    if not valid_repo(repo):
        raise HfError("Repository must look like owner/name.")
    try:
        with urllib.request.urlopen(_request(API.format(repo=repo)), timeout=timeout) as res:
            data = json.loads(res.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 401:
            raise HfError("This repository is gated. Set HF_TOKEN in the environment first.") from exc
        if exc.code == 404:
            raise HfError(f"No repository named {repo}.") from exc
        raise HfError(f"The model host answered HTTP {exc.code}.") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise HfError("Could not reach the model host. Check the connection.") from exc

    files = []
    for sibling in data.get("siblings") or []:
        name = sibling.get("rfilename") or ""
        size = sibling.get("size")
        if name:
            files.append({"name": name, "size": int(size) if size else None})
    files.sort(key=lambda f: (-(f["size"] or 0), f["name"]))
    total = sum(f["size"] or 0 for f in files)

    card = data.get("cardData") or {}
    return {
        "repo": data.get("id") or repo,
        "downloads": data.get("downloads"),
        "likes": data.get("likes"),
        "gated": bool(data.get("gated")),
        "license": card.get("license") or "",
        "tags": [t for t in (data.get("tags") or []) if isinstance(t, str)][:12],
        "files": files,
        "total_bytes": total,
    }


def _safe_rel(repo: str, filename: str) -> Path:
    owner, name = repo.split("/", 1)
    parts = [p for p in filename.split("/") if p not in ("", ".", "..")]
    if not parts:
        raise HfError("Invalid file name.")
    return Path(owner) / name / Path(*parts)


class JobManager:
    def __init__(self, workers: int = 2) -> None:
        self._jobs: dict[str, dict] = {}
        self._cancel: dict[str, threading.Event] = {}
        self._lock = threading.Lock()
        self._pool = ThreadPoolExecutor(max_workers=workers, thread_name_prefix="download")

    def submit(self, repo: str, files: list[str]) -> list[dict]:
        if not valid_repo(repo):
            raise HfError("Repository must look like owner/name.")
        cleaned = []
        for name in files:
            if not isinstance(name, str) or not name.strip():
                continue
            if ".." in name.split("/"):
                raise HfError("File name may not escape the model folder.")
            cleaned.append(name.strip())
        if not cleaned:
            raise HfError("Pick at least one file.")

        created = []
        for name in cleaned:
            job_id = uuid.uuid4().hex[:10]
            dest = models_dir() / _safe_rel(repo, name)
            job = {
                "id": job_id,
                "repo": repo,
                "file": name,
                "dest": str(dest),
                "expected": None,
                "done": 0,
                "state": "queued",
                "error": "",
                "started": time.time(),
                "finished": None,
                "speed_bps": 0.0,
            }
            event = threading.Event()
            with self._lock:
                self._jobs[job_id] = job
                self._cancel[job_id] = event
            self._pool.submit(self._run, job_id, event)
            created.append(job)
        return created

    def _run(self, job_id: str, event: threading.Event) -> None:
        with self._lock:
            job = self._jobs[job_id]
        job["state"] = "running"
        started = time.time()
        try:
            dest = Path(job["dest"])
            dest.parent.mkdir(parents=True, exist_ok=True)
            part = dest.with_name(dest.name + ".part")
            offset = part.stat().st_size if part.exists() else 0
            job["done"] = offset
            headers = {"Range": f"bytes={offset}-"} if offset else {}
            url = RESOLVE.format(repo=job["repo"], file=urllib.parse.quote(job["file"]))
            with urllib.request.urlopen(_request(url, headers), timeout=30) as res:
                status = getattr(res, "status", 200)
                if offset and status != 206:
                    offset = 0
                    job["done"] = 0
                length = res.headers.get("Content-Length")
                if length:
                    job["expected"] = offset + int(length)
                mode = "ab" if offset else "wb"
                last = started
                last_done = offset
                with open(part, mode) as fh:
                    while True:
                        if event.is_set():
                            job["state"] = "cancelled"
                            job["finished"] = time.time()
                            return
                        chunk = res.read(CHUNK)
                        if not chunk:
                            break
                        fh.write(chunk)
                        offset += len(chunk)
                        job["done"] = offset
                        now = time.time()
                        if now - last >= 0.5:
                            job["speed_bps"] = (offset - last_done) / max(now - last, 0.001)
                            last, last_done = now, offset
            part.replace(dest)
            job["done"] = offset
            job["state"] = "done"
            job["speed_bps"] = 0.0
            job["finished"] = time.time()
            if job["expected"] and offset != job["expected"]:
                job["state"] = "error"
                job["error"] = f"Size mismatch: got {offset} of {job['expected']} bytes."
        except urllib.error.HTTPError as exc:
            job["state"] = "error"
            job["error"] = f"HTTP {exc.code}"
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            job["state"] = "error"
            job["error"] = str(exc)[:200] or exc.__class__.__name__

    def cancel(self, job_id: str) -> bool:
        event = self._cancel.get(job_id)
        if not event:
            return False
        event.set()
        with self._lock:
            job = self._jobs.get(job_id)
            if job and job["state"] in ("queued", "running"):
                job["state"] = "cancelled"
                job["finished"] = time.time()
        return True

    def list(self) -> list[dict]:
        with self._lock:
            jobs = [dict(j) for j in self._jobs.values()]
        jobs.sort(key=lambda j: j["started"], reverse=True)
        return jobs

    def active(self) -> int:
        with self._lock:
            return sum(1 for j in self._jobs.values() if j["state"] in ("queued", "running"))
