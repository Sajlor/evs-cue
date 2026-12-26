"""Contract checks for the process launched by SwiftUI."""
import os
import subprocess
import sys
import tempfile
import unittest
from select import select

import requests


class NativeTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.child = subprocess.Popen(
            [sys.executable, "-m", "macos.native"],
            env=dict(os.environ, EVS_DATA=folder.name),
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
        )
        self.addCleanup(self.close)
        self.assertTrue(select([self.child.stdout], [], [], 10)[0])
        port, token = self.child.stdout.readline().strip().split()
        self.url = "http://127.0.0.1:" + port + "/api/"
        self.client = requests.Session()
        self.client.trust_env = False
        self.addCleanup(self.client.close)
        self.token = token

    def close(self):
        self.child.stdin.close()
        self.child.stdout.close()
        try:
            self.assertEqual(self.child.wait(timeout=5), 0)
        except subprocess.TimeoutExpired:
            self.child.kill()
            self.child.wait()
            self.fail("Engine did not exit on EOF")

    def test_native_session(self):
        def read():
            return self.client.get(self.url + "state", timeout=2)

        def post(action, index=0, endpoint="action"):
            return self.client.post(self.url + endpoint, timeout=2,
                                    json={"action": action, "index": index})

        self.assertEqual(read().status_code, 403)
        self.client.headers["X-EVS-Local"] = "streamdeck"
        self.assertEqual(post("clear").status_code, 403)
        self.client.headers["X-EVS-Session"] = self.token
        self.assertEqual(post("clear").status_code, 401)
        self.client.auth = ("admin", self.token)
        for action in ("reboot", "shutdown", "poweroff"):
            self.assertEqual(post(action).status_code, 400)
            self.assertEqual(post(action, endpoint=action).status_code, 404)
        self.assertEqual(post("update", endpoint="update").status_code, 404)
        initial = read().json()
        self.assertEqual(initial["queue"], [])
        for i in range(7):
            self.assertEqual(post("add", i).status_code, 200)
        self.assertEqual(read().json()["queue"], initial["buttons"])
        self.assertEqual(post("next").status_code, 200)
        self.assertEqual(read().json()["queue"], initial["buttons"][1:])
        self.assertEqual(post("clear").status_code, 200)
        self.assertEqual(read().json()["queue"], [])

    def test_xl_and_dashboard_share_one_fifo(self):
        from threading import Event
        from unittest.mock import Mock, patch
        from macos import xl

        self.client.headers["X-EVS-Session"] = self.token
        self.client.auth = ("admin", self.token)

        def dashboard(action):
            response = self.client.post(self.url + "action", timeout=2,
                                        json={"action": action, "index": 0})
            response.raise_for_status()

        def names():
            state = self.client.get(self.url + "state", timeout=2).json()
            return [cue["name"] for cue in state["queue"]]

        deck = Mock()
        deck.deck_type.return_value = "Stream Deck XL"
        deck.key_count.return_value = 32
        stop = Event()
        ready = Mock()
        actions = iter([1, 30, "clear", None])
        counts = []

        def step(_):
            action = next(actions)
            if action is None:
                self.assertEqual(names(), [])
                stop.set()
            elif action == "clear":
                self.assertEqual(names(), ["GREEN"])
                dashboard(action)
            else:
                callback = deck.set_key_callback.call_args.args[0]
                callback(deck, action, True)
                callback(deck, action, False)

        def paint(_, face):
            if face[0] == "next":
                counts.append(face[1])
            return b"key"

        dashboard("add")
        with patch("StreamDeck.DeviceManager.DeviceManager") as manager, \
                patch("macos.poc.time.sleep", step), patch("macos.poc.render", paint):
            manager.return_value.enumerate.return_value = [deck]
            from urllib.parse import urlparse
            xl.connect(urlparse(self.url).port, self.token, stop, ready)
        self.assertEqual(counts, ["NEXT\n1", "NEXT\n2", "NEXT\n1", "NEXT\n0"])
        ready.assert_called_once()
        deck.close.assert_called_once()

    def test_monitor_branding(self):
        from pathlib import Path
        from io import BytesIO
        from PIL import Image

        title = self.url + "monitor-title"
        logo = self.url + "logo"
        image = self.url.removesuffix("api/") + "logo.png"
        self.assertEqual(self.client.post(title, json={"title": "Truck"}, timeout=2).status_code, 403)
        self.client.headers["X-EVS-Session"] = self.token
        self.client.auth = ("admin", self.token)

        def state():
            return self.client.get(self.url + "state", timeout=2).json()

        def name(text):
            return self.client.post(title, json={"title": text}, timeout=2)

        self.assertEqual(name("A" * 51).status_code, 400)
        self.assertEqual(name("  Studio A  ").status_code, 200)
        self.assertEqual(state()["monitor_title"], "Studio A")
        png = Path("static/nep-logo-deck.png").read_bytes()
        jpeg = BytesIO()
        Image.open(BytesIO(png)).convert("RGB").save(jpeg, format="JPEG")
        for payload in [png, jpeg.getvalue()]:
            before = state()["logo_version"]
            result = self.client.post(logo, files={"logo": ("logo", payload)}, timeout=2)
            self.assertEqual(result.status_code, 200)
            self.assertNotEqual(before, state()["logo_version"])
            self.assertEqual(Image.open(BytesIO(self.client.get(image, timeout=2).content)).format, "PNG")
        self.assertEqual(self.client.delete(logo, timeout=2).status_code, 200)
        self.assertFalse(state()["logo"])
        self.assertEqual(name(" ").status_code, 200)
        self.assertEqual(state()["monitor_title"], "EVS Cue")

    def test_native_config(self):
        from deck_layout import cue_keys
        endpoint = self.url + "config"
        self.assertEqual(self.client.post(endpoint, json={}, timeout=2).status_code, 403)
        self.client.headers["X-EVS-Session"] = self.token
        self.client.auth = ("admin", self.token)

        def state():
            return self.client.get(self.url + "state", timeout=2).json()

        original = state()["buttons"][0]
        self.client.post(self.url + "action", json={"action": "add", "index": 0}, timeout=2).raise_for_status()
        config = {
            "buttons": [{"color": "#12ab34", "name": "REPLAY"}],
            "setup_keys": {"32": 0}, "next_keys": {"32": 8}, "clear_keys": {"32": 9},
            "colour_layouts": {str(n): [None, 0] + [None] * (n - 2) for n in (6, 15, 32)}
        }
        self.client.post(endpoint, json=config, timeout=2).raise_for_status()
        saved = state()
        self.assertEqual(saved["queue"], [original])
        for key in config:
            self.assertEqual(saved[key], config[key])
        keys = cue_keys(32, saved["setup_keys"], saved["buttons"], 1,
                        saved["next_keys"], saved["clear_keys"], saved["colour_layouts"])
        self.assertEqual(keys[1], (0, "REPLAY", "#12ab34"))
        self.assertEqual([keys[k][0] for k in (0, 8, 9)], ["setup", "next", "clear"])
        config["clear_keys"]["32"] = 8
        self.assertEqual(self.client.post(endpoint, json=config, timeout=2).status_code, 400)
        self.assertEqual(state()["clear_keys"], {"32": 9})
