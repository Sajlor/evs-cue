"""Probe the copied app with no development environment or real user settings."""
import base64
import json
from pathlib import Path
import select
import subprocess
import sys
import tempfile
from urllib.request import build_opener, ProxyHandler, Request

app = Path(sys.argv[1]).resolve()
runtime = app / "Contents/Resources/Runtime"
worker = runtime / "CueWorker"
opener = build_opener(ProxyHandler({}))


def run(home, repeat):
    env = {"HOME": home, "LANG": "en_US.UTF-8", "PATH": "/usr/bin:/bin"}
    if not repeat:
        subprocess.run([worker, "probe"], cwd=home, env=env, check=True, timeout=60)
    p = subprocess.Popen([worker, "engine"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         env=env, cwd=home, text=True)
    try:
        assert select.select([p.stdout], [], [], 45)[0], "Engine timed out"
        port, token = p.stdout.readline().strip().split()
        def api(route, **body):
            header = {"X-EVS-Session": token, "Content-Type": "application/json",
                      "Authorization": "Basic " + base64.b64encode(("admin:" + token).encode()).decode()}
            request = Request(f"http://127.0.0.1:{port}/api/{route}",
                              data=json.dumps(body).encode() if body else None, headers=header)
            with opener.open(request, timeout=5) as response:
                return json.load(response)
        state = api("state")
        assert state["queue"] == []
        if repeat:
            assert state["monitor_title"] == "Beta test"
        else:
            api("monitor-title", title="Beta test")
            api("action", action="add", index=0)
            api("action", action="add", index=1)
            assert api("state")["queue"] == state["buttons"][:2]
            api("action", action="next")
            assert api("state")["queue"] == state["buttons"][1:2]
            api("action", action="clear")
            assert api("state")["queue"] == []
            api("action", action="add", index=2)
    finally:
        p.stdin.close()
        try:
            assert p.wait(timeout=10) == 0
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            raise


with tempfile.TemporaryDirectory() as home:
    run(home, False)
    run(home, True)
print("Bundled engine, queue, configuration persistence and restart passed.")
