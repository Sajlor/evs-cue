"""Opt-in read-only listener. The private Flask app is never mounted here."""
import ipaddress
import threading
from pathlib import Path

from flask import Flask, abort, jsonify, send_file
from waitress import create_server

ROOT = Path(__file__).resolve().parent
NETWORKS = tuple(map(ipaddress.ip_network, ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")))


def viewer(engine):
    web = Flask("evs_monitor", static_folder=None)

    @web.before_request
    def read_only():
        from flask import request
        if request.method not in ("GET", "HEAD"):
            abort(405)

    @web.after_request
    def headers(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
            "connect-src 'self'; img-src 'self'; frame-ancestors 'none'; base-uri 'none'"
        )
        return response

    @web.get("/")
    @web.get("/monitor")
    def page():
        return send_file(ROOT / "monitor.html")

    @web.get("/monitor.js")
    def script():
        return send_file(ROOT / "monitor.js", mimetype="text/javascript")

    @web.get("/nep.svg")
    def default_logo():
        return send_file(ROOT.parent / "static" / "nep-logo.svg")

    @web.get("/logo.png")
    def logo():
        return engine.logo()

    @web.get("/api/state")
    def state():
        with engine.lock:
            try:
                version = str(engine.logo_path.stat().st_mtime_ns)
            except FileNotFoundError:
                version = None
            return jsonify(queue=engine.queue[:7], count=len(engine.queue),
                           monitor_title=engine.monitor_title, logo_version=version)

    return web


class Sharing:
    def __init__(self, engine):
        self.web = viewer(engine)
        self.lock = threading.Lock()
        self.thread = None

    def change(self, address):
        with self.lock:
            if self.thread:
                self.stop.set()
                self.thread.join()
                self.thread = None
            if address is None:
                return None
            host = ipaddress.IPv4Address(address)
            if not any(host in network for network in NETWORKS):
                raise ValueError("Select a private LAN address")
            try:
                server = create_server(self.web, host=str(host), port=8080, max_request_body_size=1024)
            except OSError:
                server = create_server(self.web, host=str(host), port=0, max_request_body_size=1024)
            self.stop = threading.Event()
            self.thread = threading.Thread(target=self.run, args=(server,), daemon=True)
            self.thread.start()
            return f"http://{host}:{server.effective_port}/monitor"

    def run(self, server):
        try:
            while not self.stop.is_set():
                server.asyncore.loop(timeout=.1, count=1, map=server._map)
        finally:
            server.task_dispatcher.shutdown()
            server.close()
            server.asyncore.close_all(map=server._map)
