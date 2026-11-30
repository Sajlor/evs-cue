import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from kiosk_session import SOCKET_NAME, quit_kiosk, run_kiosk


def stop_child(child):
    if child.poll() is None:
        child.terminate()
        child.wait(timeout=5)


class KioskSessionTest(unittest.TestCase):
    def test_quit_stops_only_the_kiosk_child(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            self.assertFalse(quit_kiosk(directory))
            command = [sys.executable, '-c', 'import time; time.sleep(10)']
            ordinary_browser = subprocess.Popen(command)
            self.addCleanup(stop_child, ordinary_browser)
            with ThreadPoolExecutor(max_workers=1) as pool:
                kiosk = pool.submit(run_kiosk, command, directory)
                deadline = time.monotonic() + 5
                while not quit_kiosk(directory):
                    if time.monotonic() >= deadline:
                        self.fail('The kiosk control socket did not accept the quit command.')
                    time.sleep(.02)
                self.assertEqual(kiosk.result(timeout=5), 0)
            self.assertIsNone(ordinary_browser.poll())
            self.assertFalse((directory / SOCKET_NAME).exists())
            self.assertFalse(quit_kiosk(directory))
            self.assertEqual(run_kiosk([sys.executable, '-c', 'pass'], directory), 0)
