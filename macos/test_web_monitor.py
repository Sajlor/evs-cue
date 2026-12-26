import ipaddress
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import requests
from macos.web_monitor import Sharing


class ViewerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.engine = SimpleNamespace(
            lock=threading.RLock(), logo_path=Path(folder.name) / "logo.png",
            queue=[{"name": str(i), "color": "#ffffff"} for i in range(10)],
            monitor_title="Studio A")
        self.share = Sharing(self.engine)
        self.addCleanup(self.share.change, None)

    def test_isolated_view(self):
        client = self.share.web.test_client()
        self.assertEqual(client.get("/api/state").json, {
            "monitor_title": "Studio A", "count": 10, "logo_version": None,
            "queue": self.engine.queue[:7]})
        for path in ["/config", "/api/sharing", "/api/action", "/api/config",
                     "/api/update", "/api/logo", "/api/monitor-title"]:
            self.assertEqual(client.get(path).status_code, 404)
            self.assertEqual(client.post(path, json={"action": "clear"}).status_code, 405)
        self.assertEqual(client.delete("/logo.png").status_code, 405)
        self.assertEqual(len(self.engine.queue), 10)
        for path in ["/", "/monitor", "/monitor.js", "/nep.svg"]:
            with client.get(path) as result:
                self.assertEqual(result.status_code, 200)
                self.assertEqual(result.headers["Cache-Control"], "no-store")

    def test_only_private_interfaces(self):
        for addr in ["0.0.0.0", "127.0.0.1", "8.8.8.8", "::"]:
            with self.assertRaises(ValueError):
                self.share.change(addr)

    def test_live_updates_and_stop(self):
        with patch("macos.web_monitor.NETWORKS", (ipaddress.ip_network("127.0.0.0/8"),)):
            url = self.share.change("127.0.0.1").replace("/monitor", "/api/state")
        with requests.Session() as session:
            session.trust_env = False
            self.assertEqual(session.get(url, timeout=2).json()["count"], 10)
            self.engine.queue.clear()
            self.assertEqual(session.get(url, timeout=2).json()["count"], 0)
            self.share.change(None)
            with self.assertRaises(requests.ConnectionError):
                session.get(url, timeout=2)
