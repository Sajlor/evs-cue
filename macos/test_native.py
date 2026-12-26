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
