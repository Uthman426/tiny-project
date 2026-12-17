"""One test class per flag state, through real HTTP. Delete with the flag."""
import os
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen

import app
import flags

OLD, NEW = "<li>33.34</li>", "<li>34.00</li>"


class Server(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "flags.json"
        previous = os.environ.get("FLAGS_FILE")
        os.environ["FLAGS_FILE"] = str(self.file)
        self.addCleanup(lambda: os.environ.pop("FLAGS_FILE") if previous is None
                        else os.environ.update(FLAGS_FILE=previous))
        server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.base = f"http://127.0.0.1:{server.server_port}"

    def get(self, extra=""):
        with urlopen(f"{self.base}/?total=100&people=3{extra}") as response:
            return response.read().decode()

    def assert_old(self, page):
        self.assertIn(OLD, page)
        self.assertNotIn(NEW, page)

    def assert_new(self, page):
        self.assertIn(NEW, page)
        self.assertNotIn(OLD, page)


class Off(Server):
    def test_nobody_gets_it(self):
        flags.set_state("off")
        self.assert_old(self.get())
        self.assert_old(self.get("&preview=1"))

    def test_default_when_file_is_missing(self):
        self.assertFalse(self.file.exists())
        self.assert_old(self.get("&preview=1"))

    def test_broken_or_unknown_values_mean_off(self):
        for text in ["", "{", "[]", "{}", '{"round_up": true}', '{"round_up": "ON"}']:
            with self.subTest(text=text):
                self.file.write_text(text)
                self.assert_old(self.get("&preview=1"))


class Preview(Server):
    def test_only_preview_requests_get_it(self):
        flags.set_state("preview")
        self.assert_old(self.get())
        self.assert_new(self.get("&preview=1"))


class On(Server):
    def test_everybody_gets_it(self):
        flags.set_state("on")
        self.assert_new(self.get())


class Switching(Server):
    def test_changes_apply_without_restart(self):
        for value, check in [("on", self.assert_new), ("off", self.assert_old)]:
            flags.set_state(value)
            check(self.get())


if __name__ == "__main__":
    unittest.main()
