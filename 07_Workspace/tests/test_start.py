"""One command brings up EIC with its language model: what is there is used, what is missing is fetched whole or not at all, and what cannot be done is said."""
import hashlib
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from bridge import start as B
from bridge.eic import model as M

BODY = bytes(range(256)) * 4000


class Store(BaseHTTPRequestHandler):
    """A place that hands out one file and can go on in the middle of it."""
    asked = []

    def do_GET(self):
        begin = int((self.headers.get("Range") or "bytes=0-")[6:].split("-")[0])
        self.asked.append(begin)
        self.send_response(206 if begin else 200)
        self.send_header("Content-Length", str(len(BODY) - begin))
        self.end_headers()
        self.wfile.write(BODY[begin:])

    def log_message(self, *_):
        pass


class Fetching(unittest.TestCase):
    def setUp(self):
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.path = Path(held.name) / "models" / "voice.gguf"
        store = ThreadingHTTPServer(("127.0.0.1", 0), Store)
        threading.Thread(target=store.serve_forever, daemon=True).start()
        self.addCleanup(store.server_close)
        self.addCleanup(store.shutdown)
        self.url, Store.asked = f"http://127.0.0.1:{store.server_port}/voice.gguf", []

    def fetch(self, **more):
        return B.fetch(self.url, self.path, **{"size": len(BODY), "digest": hashlib.sha256(BODY).hexdigest(), "say": lambda _: None, **more})

    def test_a_file_arrives_whole(self):
        self.assertEqual(self.fetch().read_bytes(), BODY)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_one_that_was_broken_off_goes_on_where_it_stopped(self):
        self.path.parent.mkdir()
        self.path.with_suffix(".gguf.part").write_bytes(BODY[:5000])
        self.assertEqual(self.fetch().read_bytes(), BODY)
        self.assertEqual(Store.asked, [5000])

    def test_a_file_that_is_not_the_right_one_is_thrown_away(self):
        with self.assertRaisesRegex(SystemExit, "is not the file it should be"):
            self.fetch(digest="0" * 64)
        self.assertEqual(list(self.path.parent.iterdir()), [])

    def test_a_file_that_is_too_short_keeps_its_working_name(self):
        with self.assertRaisesRegex(SystemExit, "did not arrive whole"):
            self.fetch(size=len(BODY) + 1)
        self.assertFalse(self.path.exists())

    def test_too_little_room_on_the_disk_is_said_before_anything_is_fetched(self):
        with self.assertRaisesRegex(SystemExit, "free disk space"):
            self.fetch(size=10 ** 18)
        self.assertEqual(Store.asked, [])


class Starting(unittest.TestCase):
    def setUp(self):
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.home = Path(held.name)
        (self.home / "models").mkdir()
        for name, value in (("EIC_HOME", str(self.home)), ("EIC_MODEL_URL", "")):
            holds = patch.dict(os.environ, {name: value})
            holds.start()
            self.addCleanup(holds.stop)
        self.addCleanup(M.forget)

    def test_a_model_that_answers_already_is_used(self):
        with patch.object(M, "found", lambda: object()), patch.object(B.subprocess, "Popen") as started:
            self.assertIsNone(B.voice(lambda _: None))
        started.assert_not_called()

    def test_without_the_program_it_says_how_to_get_it(self):
        with patch.object(M, "found", lambda: None), patch.object(B.shutil, "which", lambda _: None), self.assertRaisesRegex(SystemExit, "brew install llama.cpp"):
            B.voice(lambda _: None)

    def test_it_starts_the_model_and_waits_until_it_answers(self):
        (self.home / "models" / B.MODEL["name"]).write_bytes(b"model")
        server = self.home / "llama-server"
        server.write_text(f"#!{sys.executable}\nimport sys\nfrom http.server import *\nclass H(BaseHTTPRequestHandler):\n    def do_GET(self):\n        self.send_response(200); self.end_headers(); self.wfile.write(b'ok')\n    def log_message(self, *a): pass\n"
                          "print(sys.argv[1:], flush=True)\nHTTPServer(('127.0.0.1', int(sys.argv[sys.argv.index('--port') + 1])), H).serve_forever()\n")
        server.chmod(0o755)
        with patch.object(M, "found", lambda: None), patch.object(B.shutil, "which", lambda _: str(server)), patch.object(B, "PORT", 8897):
            running = B.voice(lambda _: None, wait=20)
        self.addCleanup(running.wait)
        self.addCleanup(running.terminate)
        self.assertIsNone(running.poll())
        self.assertIn(B.MODEL["name"], (self.home / "models" / "server.log").read_text())

    def test_one_that_does_not_start_is_said_with_the_place_of_its_words(self):
        (self.home / "models" / B.MODEL["name"]).write_bytes(b"model")
        server = self.home / "llama-server"
        server.write_text(f"#!{sys.executable}\nraise SystemExit('not enough memory')\n")
        server.chmod(0o755)
        with patch.object(M, "found", lambda: None), patch.object(B.shutil, "which", lambda _: str(server)), patch.object(B, "PORT", 8898), self.assertRaisesRegex(SystemExit, "did not start.*server.log"):
            B.voice(lambda _: None, wait=20)
        self.assertIn("not enough memory", (self.home / "models" / "server.log").read_text())


if __name__ == "__main__":
    unittest.main()
