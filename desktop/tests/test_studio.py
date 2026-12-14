"""Offline tests for the studio's skill memory and chat plumbing.

Run from the repo root:
    python -m unittest discover -s desktop/tests -v

No model and no network: a tiny stub server stands in for the OpenAI API.
"""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from studio.chat import (  # noqa: E402
    ChatError,
    ChatStore,
    SettingsStore,
    build_messages,
    chat_completion,
    distill_skills,
)
from studio.skills import SkillError, SkillStore, extract_skills, prompt_block  # noqa: E402


class StubModel(BaseHTTPRequestHandler):
    """Answers /chat/completions like an OpenAI-compatible server."""

    replies: list[str] = []
    seen: list[dict] = []

    def log_message(self, fmt, *args):  # keep the test output quiet
        pass

    def do_POST(self):  # noqa: N802
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        StubModel.seen.append({"auth": self.headers.get("Authorization"), "body": body})
        reply = StubModel.replies.pop(0) if StubModel.replies else "stub answer"
        payload = json.dumps(
            {"choices": [{"message": {"role": "assistant", "content": reply}}]}
        ).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


class StubServerCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), StubModel)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}/v1"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        StubModel.replies = []
        StubModel.seen = []


class SkillStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "skills.json"
        self.store = SkillStore(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_and_list(self):
        skill = self.store.add("Always answer in Bangla when I write Bangla")
        self.assertEqual(skill["source"], "user")
        self.assertEqual(len(self.store.list()), 1)

    def test_empty_rejected(self):
        with self.assertRaises(SkillError):
            self.store.add("   ")

    def test_too_long_rejected(self):
        with self.assertRaises(SkillError):
            self.store.add("x" * 500)

    def test_duplicate_is_bumped_not_duplicated(self):
        first = self.store.add("Use tabs in this repo")
        again = self.store.add("use   TABS in this repo")
        self.assertEqual(first["id"], again["id"])
        self.assertEqual(len(self.store.list()), 1)
        self.assertEqual(again["uses"], 1)

    def test_same_text_other_scope_is_separate(self):
        self.store.add("Be brief", scope="global")
        self.store.add("Be brief", scope="qwen3-coder:30b")
        self.assertEqual(len(self.store.list()), 2)

    def test_for_prompt_scopes_and_orders(self):
        pinned = self.store.add("Never use emoji in code")
        self.store.update(pinned["id"], pinned=True)
        self.store.add("Prefer tables for comparisons")
        self.store.add("Only for this model", scope="m1")
        ids = [s["text"] for s in self.store.for_prompt("m1")]
        self.assertEqual(ids[0], "Never use emoji in code")
        self.assertIn("Only for this model", ids)
        self.assertNotIn("Only for this model", [s["text"] for s in self.store.for_prompt("m2")])

    def test_persists_across_instances(self):
        self.store.add("Keep commands exact")
        again = SkillStore(self.path)
        self.assertEqual([s["text"] for s in again.list()], ["Keep commands exact"])

    def test_delete(self):
        skill = self.store.add("Temporary rule")
        self.assertTrue(self.store.delete(skill["id"]))
        self.assertFalse(self.store.delete(skill["id"]))
        self.assertEqual(self.store.list(), [])

    def test_prompt_block(self):
        self.assertEqual(prompt_block([]), "")
        block = prompt_block([{"text": "Be exact"}])
        self.assertIn("Be exact", block)
        self.assertIn("Skills this user taught you", block)


class ExtractTests(unittest.TestCase):
    def test_teaching_sentence(self):
        found = extract_skills("Please always use PowerShell on this machine. Also never delete files.")
        self.assertEqual(len(found), 2)
        self.assertIn("always use PowerShell", found[0])
        self.assertIn("never delete files", found[1])

    def test_questions_are_not_skills(self):
        self.assertEqual(extract_skills("Should I always use tabs?"), [])

    def test_plain_chat_is_not_a_skill(self):
        self.assertEqual(extract_skills("What is the capital of France"), [])

    def test_bangla_teaching(self):
        found = extract_skills("মনে রাখো আমি বাংলায় উত্তর চাই।")
        self.assertTrue(found)

    def test_at_most_three(self):
        text = "Always a. Never b. Remember c. From now on d."
        self.assertLessEqual(len(extract_skills(text)), 3)


class ChatStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = ChatStore(Path(self.tmp.name) / "chats.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_append_sets_title_and_persists(self):
        chat = self.store.create("m")
        self.store.append(chat["id"], "user", "How do I resume a download?")
        self.store.append(chat["id"], "assistant", "Use the .part file.")
        again = ChatStore(self.store.path)
        loaded = again.get(chat["id"])
        self.assertEqual(loaded["title"], "How do I resume a download?")
        self.assertEqual(len(loaded["messages"]), 2)

    def test_unknown_chat(self):
        with self.assertRaises(ChatError):
            self.store.get("nope")


class SettingsTests(unittest.TestCase):
    def test_defaults_and_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = SettingsStore(Path(tmp) / "settings.json")
            self.assertEqual(settings.get()["model"], "deepseek-r1:8b")
            with self.assertRaises(ChatError):
                settings.update({"base_url": "ftp://x"})
            updated = settings.update({"base_url": "http://127.0.0.1:4000/v1/", "api_key": "secret"})
            self.assertEqual(updated["base_url"], "http://127.0.0.1:4000/v1")
            self.assertEqual(updated["api_key"], "set")
            self.assertEqual(settings.raw()["api_key"], "secret")


class MessagesTests(unittest.TestCase):
    def test_skills_go_into_the_system_prompt(self):
        chat = {"messages": [{"role": "user", "content": "a"}, {"role": "assistant", "content": "b"}]}
        skills = [{"text": "Always cite the file path"}]
        messages = build_messages(chat, skills, {"system_extra": ""}, "next")
        self.assertEqual(messages[0]["role"], "system")
        self.assertIn("Always cite the file path", messages[0]["content"])
        self.assertEqual(messages[-1], {"role": "user", "content": "next"})
        self.assertEqual([m["role"] for m in messages[1:]], ["user", "assistant", "user"])

    def test_no_skills_no_block(self):
        messages = build_messages({"messages": []}, [], {}, "hi")
        self.assertNotIn("Skills this user", messages[0]["content"])


class ClientTests(StubServerCase):
    def test_completion_and_auth(self):
        StubModel.replies = ["hello from the stub"]
        reply = chat_completion(self.base, "key-1", "m", [{"role": "user", "content": "hi"}])
        self.assertEqual(reply, "hello from the stub")
        self.assertEqual(StubModel.seen[0]["auth"], "Bearer key-1")
        self.assertEqual(StubModel.seen[0]["body"]["model"], "m")

    def test_unreachable_server(self):
        with self.assertRaises(ChatError):
            chat_completion("http://127.0.0.1:9/v1", "", "m", [{"role": "user", "content": "x"}], timeout=2)

    def test_distill_parses_bullets(self):
        StubModel.replies = ["- Always keep commands exact\n- Prefer tables\nnone of this"]
        chat = {"messages": [{"role": "user", "content": "always keep commands exact"}]}
        proposals = distill_skills(self.base, "", "m", chat)
        self.assertEqual(proposals, ["Always keep commands exact", "Prefer tables"])

    def test_distill_empty_chat(self):
        self.assertEqual(distill_skills(self.base, "", "m", {"messages": []}), [])


if __name__ == "__main__":
    unittest.main()
