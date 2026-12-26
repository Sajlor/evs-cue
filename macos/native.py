"""Private M2 engine. The parent owns stdin and receives one startup line."""
import os
import secrets
import sys
import threading
from pathlib import Path

from waitress import create_server
from werkzeug.wrappers import Response


def main():
    os.environ.setdefault("EVS_DATA", str(Path.home() / "Library/Application Support/EVS Cue"))
    password = secrets.token_hex(32)
    os.environ["EVS_CONFIG_PASSWORD"] = password
    import app as engine
    from flask import request, jsonify
    from macos.web_monitor import Sharing
    app = engine.app
    sharing = Sharing(engine)

    @app.post("/api/sharing")
    def share():
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or "address" not in body:
            return Response(status=400)
        try:
            return jsonify(url=sharing.change(body["address"]))
        except (ValueError, TypeError, OSError):
            return Response(status=400)


    def local(environ, start_response):
        route = (environ["REQUEST_METHOD"], environ["PATH_INFO"])
        if route not in {
            ("POST", "/api/sharing"), ("GET", "/api/state"), ("POST", "/api/action"),
            ("POST", "/api/config"), ("POST", "/api/monitor-title"), ("GET", "/logo.png"),
            ("POST", "/api/logo"), ("DELETE", "/api/logo"),
        }:
            return Response(status=404)(environ, start_response)
        # Keep the Pi worker's loopback exception outside this private API.
        environ.pop("HTTP_X_EVS_LOCAL", None)
        if not secrets.compare_digest(environ.get("HTTP_X_EVS_SESSION", "").encode(), password.encode()):
            return Response(status=403)(environ, start_response)
        return app(environ, start_response)

    server = create_server(local, host="127.0.0.1", port=0)
    threading.Thread(target=server.run, daemon=True).start()
    print(f"{server.effective_port} {password}", flush=True)
    sys.stdin.buffer.read(1)  # EOF also covers abrupt parent exit.
    sharing.change(None)
    server.task_dispatcher.shutdown()


if __name__ == "__main__":
    main()
