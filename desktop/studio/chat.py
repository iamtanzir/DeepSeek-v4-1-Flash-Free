"""Chat with any OpenAI-compatible model server, and learn from it.

The studio does not ship a model: point it at whatever is running on this
machine (Ollama, llama.cpp, MLX, the Free-LLM router, a remote API). This
module holds the conversation store, the HTTP client, the prompt builder
(which injects learned skills) and skill distillation.
"""

from __future__ import annotations

import json
import re
import threading
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

from .skills import SkillError, extract_skills, prompt_block
from .secret import protect, unprotect

USER_AGENT = "TanzirAIStudio/1.0 (+local desktop app)"
MAX_MESSAGES = 200
MAX_CHATS = 50
DEFAULT_BASE = "http://127.0.0.1:11434/v1"
DEFAULT_MODEL = "deepseek-r1:8b"

BASE_SYSTEM = (
    "You are the assistant inside Tanzir AI Studio, a local model console. "
    "Answer directly and keep code, addresses and commands exact."
)

DISTILL_PROMPT = (
    "Read the conversation below. Extract at most 5 durable rules the user "
    "would want you to follow in future chats (preferences, conventions, "
    "constraints). Reply with one rule per line, each starting with '- ', "
    "short and imperative, or reply 'none'. Conversation:\n\n"
)


class ChatError(RuntimeError):
    pass


# ----------------------------- settings ------------------------------


class SettingsStore:
    """What server and model the chat talks to. Saved on this machine."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self._lock = threading.Lock()
        self._data = self._load()

    def _load(self) -> dict:
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            raw = {}
        data = {
            "base_url": DEFAULT_BASE,
            "model": DEFAULT_MODEL,
            "api_key": "",
            "system_extra": "",
        }
        if isinstance(raw, dict):
            for key in data:
                if isinstance(raw.get(key), str):
                    data[key] = raw[key]
        # The key is stored protected (DPAPI on Windows); keep plaintext in memory.
        data["api_key"] = unprotect(data["api_key"])
        return data

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        on_disk = dict(self._data)
        on_disk["api_key"] = protect(on_disk["api_key"])
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(on_disk, indent=2), encoding="utf-8")
        tmp.replace(self.path)

    def get(self) -> dict:
        with self._lock:
            data = dict(self._data)
        data["api_key"] = "set" if data["api_key"] else ""
        return data

    def update(self, changes: dict) -> dict:
        with self._lock:
            base = changes.get("base_url")
            if base is not None:
                base = str(base).strip().rstrip("/")
                if not re.match(r"^https?://[^\s]+$", base):
                    raise ChatError("The server address must start with http:// or https://.")
                self._data["base_url"] = base
            model = changes.get("model")
            if model is not None:
                model = str(model).strip()
                if not model:
                    raise ChatError("Write the model name the server should answer with.")
                self._data["model"] = model
            key = changes.get("api_key")
            if key is not None:
                self._data["api_key"] = str(key).strip()
            extra = changes.get("system_extra")
            if extra is not None:
                self._data["system_extra"] = str(extra).strip()[:1000]
            self._save()
            data = dict(self._data)
        data["api_key"] = "set" if data["api_key"] else ""
        return data

    def raw(self) -> dict:
        with self._lock:
            return dict(self._data)


# ------------------------------- chats --------------------------------


class ChatStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self._lock = threading.Lock()
        self._items = self._load()

    def _load(self) -> list[dict]:
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []
        items = raw.get("chats") if isinstance(raw, dict) else raw
        if not isinstance(items, list):
            return []
        out = []
        for item in items:
            if not isinstance(item, dict) or not item.get("id"):
                continue
            messages = item.get("messages")
            out.append(
                {
                    "id": str(item["id"]),
                    "title": str(item.get("title") or "New chat")[:80],
                    "model": str(item.get("model") or ""),
                    "messages": [
                        {"role": str(m.get("role")), "content": str(m.get("content") or "")[:20000]}
                        for m in (messages if isinstance(messages, list) else [])
                        if isinstance(m, dict) and m.get("role") in ("user", "assistant")
                    ][-MAX_MESSAGES:],
                    "created": float(item.get("created") or time.time()),
                    "updated": float(item.get("updated") or time.time()),
                }
            )
        return out[:MAX_CHATS]

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"version": 1, "chats": self._items}, indent=2), encoding="utf-8")
        tmp.replace(self.path)

    def list(self) -> list[dict]:
        with self._lock:
            items = [
                {"id": c["id"], "title": c["title"], "model": c["model"], "messages": len(c["messages"]), "updated": c["updated"]}
                for c in self._items
            ]
        items.sort(key=lambda c: -c["updated"])
        return items

    def get(self, chat_id: str) -> dict:
        with self._lock:
            for chat in self._items:
                if chat["id"] == chat_id:
                    return json.loads(json.dumps(chat))
        raise ChatError("That chat no longer exists.")

    def create(self, model: str = "") -> dict:
        now = time.time()
        chat = {"id": uuid.uuid4().hex[:10], "title": "New chat", "model": model, "messages": [], "created": now, "updated": now}
        with self._lock:
            self._items.insert(0, chat)
            self._items = self._items[:MAX_CHATS]
            self._save()
        return json.loads(json.dumps(chat))

    def append(self, chat_id: str, role: str, content: str) -> dict:
        if role not in ("user", "assistant"):
            raise ChatError("Unknown message role.")
        with self._lock:
            for chat in self._items:
                if chat["id"] != chat_id:
                    continue
                chat["messages"].append({"role": role, "content": content[:20000]})
                chat["messages"] = chat["messages"][-MAX_MESSAGES:]
                chat["updated"] = time.time()
                if role == "user" and chat["title"] == "New chat":
                    chat["title"] = " ".join(content.split())[:60] or "New chat"
                self._save()
                return json.loads(json.dumps(chat))
        raise ChatError("That chat no longer exists.")

    def delete(self, chat_id: str) -> bool:
        with self._lock:
            before = len(self._items)
            self._items = [c for c in self._items if c["id"] != chat_id]
            if len(self._items) != before:
                self._save()
                return True
            return False


# ------------------------------ client --------------------------------


def chat_completion(base_url: str, api_key: str, model: str, messages: list[dict], timeout: float = 120.0) -> str:
    """POST to {base}/chat/completions and return the assistant text."""
    url = base_url.rstrip("/") + "/chat/completions"
    body = json.dumps({"model": model, "messages": messages, "stream": False}).encode("utf-8")
    headers = {"Content-Type": "application/json", "User-Agent": USER_AGENT, "Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as res:
            data = json.loads(res.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            detail = exc.read().decode("utf-8", "replace")[:300]
        except OSError:
            pass
        raise ChatError(f"The model server answered HTTP {exc.code}. {detail}".strip()) from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise ChatError(f"Could not reach the model server: {exc}") from exc
    except ValueError as exc:
        raise ChatError("The model server sent something that is not JSON.") from exc
    try:
        return str(data["choices"][0]["message"]["content"] or "")
    except (KeyError, IndexError, TypeError) as exc:
        raise ChatError("The model server answered without a message.") from exc


def chat_completion_stream(
    base_url: str, api_key: str, model: str, messages: list[dict], timeout: float = 120.0
):
    """Yield assistant text deltas from a streaming chat completion.

    POSTs to {base}/chat/completions with stream=true and parses server-sent
    events. A server that ignores the flag and answers plain JSON yields its
    whole message once, so callers do not need a second code path.
    """
    url = base_url.rstrip("/") + "/chat/completions"
    body = json.dumps({"model": model, "messages": messages, "stream": True}).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "User-Agent": USER_AGENT,
        "Accept": "text/event-stream, application/json",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as res:
            ctype = (res.headers.get("Content-Type") or "").lower()
            if "event-stream" not in ctype:
                data = json.loads(res.read().decode("utf-8", "replace"))
                try:
                    yield str(data["choices"][0]["message"]["content"] or "")
                except (KeyError, IndexError, TypeError) as exc:
                    raise ChatError("The model server answered without a message.") from exc
                return
            for raw in res:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                payload = line[5:].strip()
                if payload == "[DONE]":
                    break
                try:
                    chunk = json.loads(payload)
                except ValueError:
                    continue
                for choice in chunk.get("choices") or []:
                    delta = choice.get("delta") or {}
                    text = delta.get("content")
                    if text:
                        yield str(text)
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            detail = exc.read().decode("utf-8", "replace")[:300]
        except OSError:
            pass
        raise ChatError(f"The model server answered HTTP {exc.code}. {detail}".strip()) from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise ChatError(f"Could not reach the model server: {exc}") from exc


def test_endpoint(base_url: str, api_key: str, timeout: float = 4.0) -> dict:
    """Probe {base}/models without saving anything or sending a chat."""
    base = str(base_url or "").strip().rstrip("/")
    if not re.match(r"^https?://[^\s]+$", base):
        raise ChatError("The server address must start with http:// or https://.")
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(
            urllib.request.Request(base + "/models", headers=headers), timeout=timeout
        ) as res:
            data = json.loads(res.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        ms = int((time.perf_counter() - started) * 1000)
        return {"ok": False, "ms": ms, "models": [], "detail": f"Answered HTTP {exc.code} · {ms} ms"}
    except (urllib.error.URLError, TimeoutError, OSError):
        ms = int((time.perf_counter() - started) * 1000)
        return {"ok": False, "ms": ms, "models": [], "detail": f"Unreachable · {ms} ms"}
    except ValueError:
        ms = int((time.perf_counter() - started) * 1000)
        return {"ok": False, "ms": ms, "models": [], "detail": f"Answered with invalid JSON · {ms} ms"}
    ms = int((time.perf_counter() - started) * 1000)
    models = [
        str(item.get("id"))
        for item in (data.get("data") or [])
        if isinstance(item, dict) and item.get("id")
    ][:20]
    return {
        "ok": True,
        "ms": ms,
        "models": models,
        "detail": f"Live · {ms} ms · {len(models)} model{'' if len(models) == 1 else 's'}",
    }


def build_messages(
    chat: dict,
    skills: list[dict],
    settings: dict,
    user_text: str,
    image: str = "",
    context: str = "",
) -> list[dict]:
    """Prompt for one turn.

    ``context`` is attached-document text; it only rides on the live message
    (the stored chat keeps a short marker). ``image`` is a data URL and turns
    the live message into OpenAI-style content parts for a vision model.
    """
    system = BASE_SYSTEM
    if settings.get("system_extra"):
        system += "\n" + settings["system_extra"]
    block = prompt_block(skills)
    if block:
        system += "\n\n" + block
    messages = [{"role": "system", "content": system}]
    for message in chat.get("messages", [])[-40:]:
        messages.append({"role": message["role"], "content": message["content"]})

    live = user_text
    if context:
        live = f"Attached file content:\n```\n{context}\n```\n\n{user_text}"
    if image:
        content: object = [
            {"type": "text", "text": live},
            {"type": "image_url", "image_url": {"url": image}},
        ]
    else:
        content = live
    messages.append({"role": "user", "content": content})
    return messages


def distill_skills(base_url: str, api_key: str, model: str, chat: dict, timeout: float = 120.0) -> list[str]:
    """Ask the model to propose durable rules from a conversation."""
    transcript = "\n".join(f"{m['role']}: {m['content']}" for m in chat.get("messages", [])[-30:])
    if not transcript.strip():
        return []
    messages = [
        {"role": "system", "content": "You extract durable user preferences. Reply with bullet lines only."},
        {"role": "user", "content": DISTILL_PROMPT + transcript},
    ]
    answer = chat_completion(base_url, api_key, model, messages, timeout=timeout)
    proposals = []
    for line in answer.splitlines():
        line = line.strip()
        if not line.startswith(("-", "*", "•")):
            continue
        text = line.lstrip("-*• ").strip()
        if 8 <= len(text) <= 400 and text.lower() != "none":
            proposals.append(text)
        if len(proposals) >= 5:
            break
    return proposals


def learn_from_turn(user_text: str) -> list[str]:
    """Heuristic extraction; no model needed."""
    try:
        return extract_skills(user_text)
    except SkillError:
        return []
