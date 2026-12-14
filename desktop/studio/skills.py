"""Skills the studio carries between chats.

A skill is one durable instruction the user taught ("always answer Bangla
questions in Bangla", "use tabs in this repo"). Skills are plain JSON on this
machine, never uploaded, and every one can be edited or deleted from the UI.

Two sources:
- "user": typed or approved by the person.
- "learned": extracted from an exchange (heuristic) or proposed by the model
  (distillation) and accepted.

Scopes:
- "global": applies to every model.
- a model id: applies only when that model is selected.
"""

from __future__ import annotations

import json
import threading
import time
import uuid
from pathlib import Path

MAX_TEXT = 400
MAX_SKILLS = 500


class SkillError(RuntimeError):
    pass


def clean_text(text: str) -> str:
    text = " ".join(str(text or "").split())
    if not text:
        raise SkillError("Write the skill first.")
    if len(text) > MAX_TEXT:
        raise SkillError(f"Keep a skill under {MAX_TEXT} characters.")
    return text


def normalize(text: str) -> str:
    return " ".join(str(text or "").lower().split())


class SkillStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self._lock = threading.Lock()
        self._items = self._load()

    # ------------------------------ disk ------------------------------

    def _load(self) -> list[dict]:
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []
        items = raw.get("skills") if isinstance(raw, dict) else raw
        if not isinstance(items, list):
            return []
        out = []
        for item in items:
            if not isinstance(item, dict) or not item.get("text"):
                continue
            out.append(
                {
                    "id": str(item.get("id") or uuid.uuid4().hex[:10]),
                    "text": str(item["text"])[:MAX_TEXT],
                    "scope": str(item.get("scope") or "global"),
                    "source": item.get("source") if item.get("source") in ("user", "learned", "pulled") else "user",
                    "origin": str(item.get("origin") or "")[:500],
                    "pinned": bool(item.get("pinned")),
                    "uses": int(item.get("uses") or 0),
                    "created": float(item.get("created") or time.time()),
                    "updated": float(item.get("updated") or time.time()),
                }
            )
        return out

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"version": 1, "skills": self._items}
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        tmp.replace(self.path)

    # ------------------------------ api -------------------------------

    def list(self) -> list[dict]:
        with self._lock:
            items = [dict(i) for i in self._items]
        items.sort(key=lambda i: (not i["pinned"], -i["uses"], -i["updated"]))
        return items

    def add(self, text: str, scope: str = "global", source: str = "user", origin: str = "") -> dict:
        text = clean_text(text)
        scope = scope.strip() or "global"
        source = source if source in ("user", "learned", "pulled") else "user"
        origin = str(origin or "")[:500]
        with self._lock:
            for item in self._items:
                if normalize(item["text"]) == normalize(text) and item["scope"] == scope:
                    item["uses"] += 1
                    item["updated"] = time.time()
                    if origin and not item["origin"]:
                        item["origin"] = origin
                    self._save()
                    return dict(item)
            if len(self._items) >= MAX_SKILLS:
                raise SkillError(f"The studio holds at most {MAX_SKILLS} skills; delete a few first.")
            now = time.time()
            item = {
                "id": uuid.uuid4().hex[:10],
                "text": text,
                "scope": scope,
                "source": source,
                "origin": origin,
                "pinned": False,
                "uses": 0,
                "created": now,
                "updated": now,
            }
            self._items.append(item)
            self._save()
            return dict(item)

    def update(self, skill_id: str, text: str | None = None, pinned: bool | None = None) -> dict:
        with self._lock:
            for item in self._items:
                if item["id"] != skill_id:
                    continue
                if text is not None:
                    item["text"] = clean_text(text)
                if pinned is not None:
                    item["pinned"] = bool(pinned)
                item["updated"] = time.time()
                self._save()
                return dict(item)
        raise SkillError("That skill no longer exists.")

    def delete(self, skill_id: str) -> bool:
        with self._lock:
            before = len(self._items)
            self._items = [i for i in self._items if i["id"] != skill_id]
            if len(self._items) != before:
                self._save()
                return True
            return False

    def mark_used(self, ids: list[str]) -> None:
        if not ids:
            return
        wanted = set(ids)
        with self._lock:
            changed = False
            for item in self._items:
                if item["id"] in wanted:
                    item["uses"] += 1
                    changed = True
            if changed:
                self._save()

    def for_prompt(self, model: str = "", limit: int = 12, budget: int = 1200) -> list[dict]:
        """Skills that apply right now, pinned first, then most used, then newest."""
        pool = [i for i in self._items if i["scope"] in ("global", model or "")]
        pool.sort(key=lambda i: (not i["pinned"], -i["uses"], -i["updated"]))
        chosen, used = [], 0
        for item in pool[:limit]:
            used += len(item["text"]) + 2
            if chosen and used > budget:
                break
            chosen.append(dict(item))
        return chosen


TEACH_PATTERNS = (
    "always", "never", "from now on", "remember", "keep in mind", "prefer",
    "don't", "do not", "use ", "avoid", "when i ask", "my rule", "no more",
)

BANGLA_TEACH = ("মনে রাখ", "সবসময়", "কখনো", "আর না", "থেকে এখন")

MAX_LEARNED_PER_TURN = 3


def split_sentences(text: str) -> list[str]:
    chunks = []
    for line in str(text or "").splitlines():
        line = line.strip(" -*>\t")
        if not line:
            continue
        for part in line.replace("।", ".").split("."):
            part = part.strip()
            if part:
                chunks.append(part if part.endswith(("?", "!", ".")) else part + ".")
    return chunks


def extract_skills(text: str) -> list[str]:
    """Pull explicit teaching sentences out of a user message.

    Conservative on purpose: only imperative/always-style sentences, never
    questions, and never longer than a skill slot.
    """
    found = []
    for sentence in split_sentences(text):
        low = sentence.lower()
        if sentence.endswith("?"):
            continue
        hit = any(p in low for p in TEACH_PATTERNS) or any(b in sentence for b in BANGLA_TEACH)
        if not hit:
            continue
        if len(sentence) > MAX_TEXT:
            continue
        if sentence not in found:
            found.append(sentence)
        if len(found) >= MAX_LEARNED_PER_TURN:
            break
    return found


def prompt_block(skills: list[dict]) -> str:
    """The system-prompt fragment for the given skills (empty when none)."""
    if not skills:
        return ""
    lines = "\n".join(f"- {s['text']}" for s in skills)
    return (
        "Skills this user taught you in earlier chats. Follow them unless the "
        "current message overrides one:\n" + lines
    )
