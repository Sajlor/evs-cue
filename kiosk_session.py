"""Own and control only the Chromium process launched for the EVS Cue kiosk."""

import fcntl
import os
import socket
import subprocess
import sys
from pathlib import Path

SOCKET_NAME = 'kiosk.sock'


def control_directory():
    # Both the desktop launcher and the system service run as the same account.
    return Path.home() / '.local' / 'share' / 'evs-cue'


def quit_kiosk(directory=None):
    path = (directory or control_directory()) / SOCKET_NAME
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.settimeout(1)
            client.connect(str(path))
            client.sendall(b'quit\n')
            with client.makefile('rb') as reply:
                return reply.readline(8) == b'ok\n'
    except OSError:
        return False


def stop_browser(browser):
    if browser.poll() is None:
        browser.terminate()
        try:
            browser.wait(timeout=5)
        except subprocess.TimeoutExpired:
            browser.kill()
            browser.wait()


def run_kiosk(command, directory=None):
    directory = directory or control_directory()
    directory.mkdir(parents=True, mode=0o700, exist_ok=True)
    path = directory / SOCKET_NAME
    with (directory / 'kiosk.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 0
        path.unlink(missing_ok=True)
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as listener:
            listener.bind(str(path))
            try:
                os.chmod(path, 0o600)
                listener.listen(1)
                listener.settimeout(.25)
                browser = subprocess.Popen(command)
                try:
                    while browser.poll() is None:
                        try:
                            client, _ = listener.accept()
                        except TimeoutError:
                            continue
                        with client:
                            try:
                                client.settimeout(.5)
                                with client.makefile('rb') as request:
                                    quitting = request.readline(16) == b'quit\n'
                            except OSError:
                                continue
                            if quitting:
                                try:
                                    client.sendall(b'ok\n')
                                except OSError:
                                    pass
                                return 0
                    return browser.returncode
                finally:
                    stop_browser(browser)
            finally:
                path.unlink(missing_ok=True)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('Usage: python3 kiosk_session.py BROWSER [ARGUMENTS]')
    sys.exit(run_kiosk(sys.argv[1:]))
