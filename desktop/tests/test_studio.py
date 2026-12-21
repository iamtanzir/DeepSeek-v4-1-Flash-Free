"""Offline tests for the studio's skill memory and chat plumbing.

Run from the repo root:
    python -m unittest discover -s desktop/tests -v

No model and no network: a tiny stub server stands in for the OpenAI API.
"""

from __future__ import annotations

import base64
import io
import json
import os
import sys
import tempfile
import threading
import unittest
import zipfile
from unittest import mock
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
    chat_completion_stream,
    distill_skills,
    test_endpoint,
)
from studio import pull
from studio.attach import MAX_FILE_BYTES, AttachError, extract  # noqa: E402
from studio.machine import setup_checks  # noqa: E402
from studio.secret import PLAIN_PREFIX, protect, unprotect  # noqa: E402
from studio.skills import SkillError, SkillStore, extract_skills, prompt_block  # noqa: E402


class StubModel(BaseHTTPRequestHandler):
    """Answers /chat/completions like an OpenAI-compatible server."""

    replies: list[str] = []
    seen: list[dict] = []
    force_plain: bool = False

    def log_message(self, fmt, *args):  # keep the test output quiet
        pass

    def do_GET(self):  # noqa: N802
        StubModel.seen.append({"auth": self.headers.get("Authorization"), "body": None})
        payload = json.dumps({"data": [{"id": "stub-model-a"}, {"id": "stub-model-b"}]}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_POST(self):  # noqa: N802
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        StubModel.seen.append({"auth": self.headers.get("Authorization"), "body": body})
        reply = StubModel.replies.pop(0) if StubModel.replies else "stub answer"

        if body.get("stream") and not StubModel.force_plain:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            half = len(reply) // 2
            for piece in (reply[:half], reply[half:]):
                frame = {"choices": [{"delta": {"content": piece}}]}
                self.wfile.write(f"data: {json.dumps(frame)}\n\n".encode("utf-8"))
                self.wfile.flush()
            self.wfile.write(b"data: [DONE]\n\n")
            return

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
        StubModel.force_plain = False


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


class SecretTests(unittest.TestCase):
    def test_round_trip(self):
        stored = protect("hf_secret_value")
        self.assertNotEqual(stored, "hf_secret_value")
        self.assertEqual(unprotect(stored), "hf_secret_value")

    def test_empty(self):
        self.assertEqual(protect(""), "")
        self.assertEqual(unprotect(""), "")

    def test_legacy_plaintext_still_reads(self):
        self.assertEqual(unprotect("old style key"), "old style key")

    def test_windows_uses_dpapi(self):
        if sys.platform != "win32":
            self.skipTest("DPAPI is Windows-only")
        self.assertTrue(protect("k").startswith("dpapi:"))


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

    def test_key_is_not_written_in_clear(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "settings.json"
            settings = SettingsStore(path)
            settings.update({"api_key": "super-secret-key"})
            text = path.read_text(encoding="utf-8")
            if sys.platform == "win32":
                self.assertNotIn("super-secret-key", text)
                self.assertIn("dpapi:", text)
            else:
                self.assertIn(PLAIN_PREFIX + "super-secret-key", text)
            self.assertEqual(SettingsStore(path).raw()["api_key"], "super-secret-key")


class ServerSecurityTests(unittest.TestCase):
    def setUp(self):
        import http.client
        import threading

        from studio.server import StudioServer

        self.http = http.client
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.environ.get("TANZIR_STUDIO_DATA")
        os.environ["TANZIR_STUDIO_DATA"] = self.tmp.name
        self.server = StudioServer(("127.0.0.1", 0), "test-token")
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        if self.old is None:
            os.environ.pop("TANZIR_STUDIO_DATA", None)
        else:
            os.environ["TANZIR_STUDIO_DATA"] = self.old
        self.tmp.cleanup()

    def _get(self, path, headers=None):
        conn = self.http.HTTPConnection("127.0.0.1", self.port, timeout=5)
        conn.request("GET", path, headers=headers or {})
        res = conn.getresponse()
        body = res.read()
        conn.close()
        return res, body

    def _post(self, path, body, headers=None):
        conn = self.http.HTTPConnection("127.0.0.1", self.port, timeout=10)
        payload = json.dumps(body).encode("utf-8")
        sent = {"Content-Type": "application/json", "X-Studio-Token": "test-token"}
        sent.update(headers or {})
        conn.request("POST", path, body=payload, headers=sent)
        res = conn.getresponse()
        data = res.read()
        conn.close()
        return res, data

    def test_attach_route_extracts_text(self):
        payload = base64.b64encode(b"hello doc").decode("ascii")
        res, body = self._post("/api/attach", {"name": "notes.txt", "data": payload})
        self.assertEqual(res.status, 200)
        self.assertEqual(json.loads(body)["text"], "hello doc")

    def test_attach_route_needs_the_token(self):
        res, _ = self._post("/api/attach", {"name": "a.txt", "data": ""}, headers={"X-Studio-Token": "nope"})
        self.assertEqual(res.status, 403)

    def test_chat_rejects_a_fake_image(self):
        _, body = self._post("/api/chats", {})
        chat = json.loads(body)["chat"]
        res, body = self._post(
            "/api/chat", {"chat_id": chat["id"], "text": "hi", "image": "javascript:alert(1)"}
        )
        self.assertEqual(res.status, 400)
        self.assertIn(b"picture", body)

    def test_foreign_host_is_refused(self):
        res, _ = self._get("/", headers={"Host": "evil.example"})
        self.assertEqual(res.status, 403)

    def test_loopback_host_serves_with_csp(self):
        res, body = self._get("/")
        self.assertEqual(res.status, 200)
        self.assertIn(b"Tanzir AI Studio", body)
        self.assertIn("frame-ancestors 'none'", res.getheader("Content-Security-Policy") or "")
        self.assertEqual(res.getheader("X-Frame-Options"), "DENY")

    def test_api_needs_the_token(self):
        res, _ = self._get("/api/settings")
        self.assertEqual(res.status, 403)
        res, body = self._get("/api/settings", headers={"X-Studio-Token": "test-token"})
        self.assertEqual(res.status, 200)
        self.assertIn(b"base_url", body)

    def test_wrong_token_is_refused(self):
        res, _ = self._get("/api/settings", headers={"X-Studio-Token": "nope"})
        self.assertEqual(res.status, 403)


class SetupCheckTests(unittest.TestCase):
    def test_quick_checks_shape(self):
        result = setup_checks(quick=True)
        keys = [item["key"] for item in result["checks"]]
        self.assertEqual(
            keys,
            ["python", "webview2", "git", "long_paths", "disk", "data_dir", "gpu"],
        )
        for item in result["checks"]:
            self.assertIn(item["state"], {"ok", "warn", "missing"})
            self.assertTrue(item["detail"])
        self.assertEqual(result["total"], len(result["checks"]))
        self.assertLessEqual(result["ready"], result["total"])


class AttachTests(unittest.TestCase):
    def _zip(self, files: dict) -> bytes:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            for name, data in files.items():
                zf.writestr(name, data)
        return buf.getvalue()

    def test_text_file(self):
        self.assertEqual(extract("notes.md", b"# Title\nbody"), "# Title\nbody")

    def test_docx_paragraphs(self):
        doc = (
            b'<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            b"<w:body><w:p><w:r><w:t>Hello Word</w:t></w:r></w:p>"
            b"<w:p><w:r><w:t>Second </w:t></w:r><w:r><w:t>line</w:t></w:r></w:p></w:body></w:document>"
        )
        text = extract("a.docx", self._zip({"word/document.xml": doc}))
        self.assertEqual(text, "Hello Word\nSecond line")

    def test_xlsx_sheets(self):
        shared = (
            b'<?xml version="1.0"?><sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            b"<si><t>Name</t></si><si><t>Score</t></si></sst>"
        )
        sheet = (
            b'<?xml version="1.0"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            b'<sheetData><row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c></row>'
            b'<row r="2"><c r="A2" t="inlineStr"><is><t>Rana</t></is></c><c r="B2"><v>42</v></c></row>'
            b"</sheetData></worksheet>"
        )
        wb = (
            b'<?xml version="1.0"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            b'<sheets><sheet name="Scores" sheetId="1"/></sheets></workbook>'
        )
        text = extract(
            "b.xlsx",
            self._zip(
                {
                    "xl/sharedStrings.xml": shared,
                    "xl/workbook.xml": wb,
                    "xl/worksheets/sheet1.xml": sheet,
                }
            ),
        )
        self.assertIn("## Scores", text)
        self.assertIn("Name\tScore", text)
        self.assertIn("Rana\t42", text)

    def test_pptx_slides(self):
        slide = (
            b'<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
            b'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            b"<p:cSld><p:spTree><p:sp><p:txBody><a:p><a:r><a:t>Title here</a:t></a:r></a:p>"
            b"<a:p><a:r><a:t>Bullet</a:t></a:r></a:p></p:txBody></p:sp></p:spTree></p:cSld></p:sld>"
        )
        text = extract("c.pptx", self._zip({"ppt/slides/slide1.xml": slide}))
        self.assertIn("## Slide 1", text)
        self.assertIn("Title here", text)
        self.assertIn("Bullet", text)

    def test_unsupported_suffix_is_refused(self):
        with self.assertRaises(AttachError):
            extract("archive.zip", b"PK\x03\x04")

    def test_pdf_is_refused_honestly(self):
        with self.assertRaises(AttachError):
            extract("doc.pdf", b"%PDF-1.4")

    def test_size_cap(self):
        with self.assertRaises(AttachError):
            extract("big.txt", b"x" * (MAX_FILE_BYTES + 1))

    def test_broken_docx_is_refused(self):
        with self.assertRaises(AttachError):
            extract("broken.docx", b"not a zip")


class StreamRouteTests(StubServerCase):
    """POST /api/chat/stream end to end: SSE out, the reply stored."""

    def setUp(self):
        super().setUp()
        import http.client
        import threading

        from studio.server import StudioServer

        self.http = http.client
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.environ.get("TANZIR_STUDIO_DATA")
        os.environ["TANZIR_STUDIO_DATA"] = self.tmp.name
        self.server = StudioServer(("127.0.0.1", 0), "test-token")
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.server.settings.update({"base_url": self.base, "model": "stub-model"})

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        if self.old is None:
            os.environ.pop("TANZIR_STUDIO_DATA", None)
        else:
            os.environ["TANZIR_STUDIO_DATA"] = self.old
        self.tmp.cleanup()
        super().tearDown()

    def _post(self, path, body):
        conn = self.http.HTTPConnection("127.0.0.1", self.port, timeout=10)
        payload = json.dumps(body).encode("utf-8")
        conn.request(
            "POST",
            path,
            body=payload,
            headers={"Content-Type": "application/json", "X-Studio-Token": "test-token"},
        )
        res = conn.getresponse()
        data = res.read()
        conn.close()
        return res, data

    def test_stream_route_sends_deltas_then_done(self):
        StubModel.replies = ["streamed answer"]
        _, body = self._post("/api/chats", {})
        chat = json.loads(body)["chat"]
        res, body = self._post("/api/chat/stream", {"chat_id": chat["id"], "text": "hi"})
        self.assertEqual(res.status, 200)
        self.assertIn("text/event-stream", res.getheader("Content-Type") or "")
        text = body.decode("utf-8")
        self.assertIn('"delta"', text)
        self.assertIn('"done": true', text)
        self.assertIn('"reply": "streamed answer"', text)
        saved = self.server.chats.get(chat["id"])
        self.assertEqual(saved["messages"][-1]["role"], "assistant")
        self.assertEqual(saved["messages"][-1]["content"], "streamed answer")

    def test_stream_route_reports_unreachable_server(self):
        _, body = self._post("/api/chats", {})
        chat = json.loads(body)["chat"]
        self.server.settings.update({"base_url": "http://127.0.0.1:9/v1"})
        res, body = self._post("/api/chat/stream", {"chat_id": chat["id"], "text": "hi"})
        self.assertEqual(res.status, 200)
        text = body.decode("utf-8")
        self.assertIn('"error"', text)
        self.assertIn('"done": true', text)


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

    def test_image_makes_content_parts(self):
        data_url = "data:image/png;base64,AAAA"
        messages = build_messages({"messages": []}, [], {}, "look", image=data_url)
        parts = messages[-1]["content"]
        self.assertEqual(parts[0], {"type": "text", "text": "look"})
        self.assertEqual(parts[1]["image_url"]["url"], data_url)

    def test_context_rides_on_the_live_message_only(self):
        chat = {"messages": [{"role": "user", "content": "earlier"}]}
        messages = build_messages(chat, [], {}, "summarize", context="a,b\n1,2")
        self.assertIn("Attached file content", messages[-1]["content"])
        self.assertTrue(messages[-1]["content"].endswith("summarize"))
        self.assertEqual(messages[1]["content"], "earlier")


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

    def test_stream_yields_deltas_in_order(self):
        StubModel.replies = ["hello world"]
        deltas = list(
            chat_completion_stream(self.base, "key-2", "m", [{"role": "user", "content": "hi"}])
        )
        self.assertEqual("".join(deltas), "hello world")
        self.assertGreaterEqual(len(deltas), 2)
        self.assertEqual(StubModel.seen[0]["auth"], "Bearer key-2")
        self.assertTrue(StubModel.seen[0]["body"]["stream"])

    def test_stream_falls_back_to_plain_json(self):
        StubModel.force_plain = True
        StubModel.replies = ["plain answer"]
        deltas = list(
            chat_completion_stream(self.base, "", "m", [{"role": "user", "content": "hi"}])
        )
        self.assertEqual(deltas, ["plain answer"])

    def test_endpoint_lists_models(self):
        result = test_endpoint(self.base, "key-9")
        self.assertTrue(result["ok"])
        self.assertEqual(result["models"], ["stub-model-a", "stub-model-b"])
        self.assertEqual(StubModel.seen[0]["auth"], "Bearer key-9")

    def test_endpoint_unreachable_is_not_an_exception(self):
        result = test_endpoint("http://127.0.0.1:9/v1", "", timeout=2)
        self.assertFalse(result["ok"])
        self.assertEqual(result["models"], [])

    def test_endpoint_rejects_bad_address(self):
        with self.assertRaises(ChatError):
            test_endpoint("ftp://127.0.0.1:9/v1", "")


class PullTests(unittest.TestCase):
    PAGE = (
        '<nav><a href="https://github.com/mdskills/mdskills">site</a></nav>'
        '<main><a href="https://github.com/acme/cool-skill">skill repo</a></main>'
    )
    SKILL = """---
name: cool
description: a test skill
---
# Cool skill
- Always check the return value before using it
- Never log secrets or tokens
1. Prefer small functions with one job
This long prose paragraph keeps going and going and it should be skipped because it reads like a paragraph and ends with a period.
"""

    def fake_fetch(self, url, limit=pull.MAX_BYTES):
        if url.startswith("https://skillsllm.com") or url.startswith("https://www.mdskills.ai"):
            return self.PAGE
        if url == "https://raw.githubusercontent.com/acme/cool-skill/main/SKILL.md":
            return self.SKILL
        raise pull.PullError(f"HTTP 404 for {url}")

    def test_skillsllm_page_resolves_to_rules(self):
        with mock.patch("studio.pull._fetch", side_effect=self.fake_fetch):
            out = pull.resolve("https://skillsllm.com/skill/cool-skill")
        self.assertEqual(out["repo"], "acme/cool-skill")
        self.assertIn("Always check the return value before using it", out["rules"])
        self.assertIn("Never log secrets or tokens", out["rules"])
        self.assertNotIn("This long prose paragraph", " ".join(out["rules"]))

    def test_mdskills_page_resolves(self):
        with mock.patch("studio.pull._fetch", side_effect=self.fake_fetch):
            out = pull.resolve("https://www.mdskills.ai/skills/cool-skill")
        self.assertEqual(out["repo"], "acme/cool-skill")

    def test_github_repo_resolves(self):
        with mock.patch("studio.pull._fetch", side_effect=self.fake_fetch):
            out = pull.resolve("https://github.com/acme/cool-skill")
        self.assertTrue(out["rules"])

    def test_http_is_refused(self):
        with self.assertRaises(pull.PullError):
            pull.resolve("http://skillsllm.com/skill/x")

    def test_file_scheme_is_refused(self):
        with self.assertRaises(pull.PullError):
            pull._fetch("file:///C:/Windows/win.ini")

    def test_size_cap(self):
        class FakeResponse:
            def __init__(self, data):
                self.data = data

            def read(self, n=-1):
                return self.data[:n] if n and n > 0 else self.data

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

        with mock.patch("urllib.request.urlopen", return_value=FakeResponse(b"a" * 2048)):
            with self.assertRaises(pull.PullError):
                pull._fetch("https://example.com/big.md", limit=1024)

    def test_rules_are_capped_and_deduped(self):
        text = "\n".join(f"- Rule number {i} should be kept here" for i in range(20))
        rules = pull.parse_rules(text)
        self.assertLessEqual(len(rules), pull.MAX_PROPOSALS)
        self.assertEqual(len(rules), len(set(rules)))

    def test_origin_persists_on_skills(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "skills.json"
            store = SkillStore(path)
            store.add("Pulled rule from a directory", source="pulled", origin="https://skillsllm.com/skill/x")
            again = SkillStore(path).list()[0]
            self.assertEqual(again["source"], "pulled")
            self.assertEqual(again["origin"], "https://skillsllm.com/skill/x")


if __name__ == "__main__":
    unittest.main()

