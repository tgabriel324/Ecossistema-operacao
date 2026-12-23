#!/usr/bin/env python3
"""Front vivo local. Uso: python3 app/servidor.py 8765"""
import json, sys
from urllib.parse import urlparse
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nivel_mercado import DB, Security, dashboard_state, render_dashboard
BASE = Path(__file__).resolve().parents[1]

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype, head=False):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if not head: self.wfile.write(body)
    def _get(self, head=False):
        path = urlparse(self.path).path
        if path not in ("/", "/api/estado", "/saude"):
            self._send(404, b'{"erro":"rota nao encontrada"}', "application/json", head)
            return
        # Estado exemplo local, rotulado, sem dado real. O token do
        # sistema so existe dentro deste processo localhost.
        db = DB(BASE / "estado-exemplo.db")
        try:
            sec = Security(db)
            token = sec.issue_token("sistema", issuer_secret=sec._auth_secret,
                                    role="operador")
            state = dashboard_state(db, security=sec, actor="sistema",
                                    role="operador", auth_token=token)
        finally: db.close()
        if path == "/api/estado":
            self._send(200, json.dumps(state, ensure_ascii=False).encode(),
                       "application/json; charset=utf-8", head)
        elif path == "/saude":
            self._send(200, b'{"ok":true,"rotulo":"exemplo local"}', "application/json", head)
        else:
            self._send(200, render_dashboard(state).encode(),
                       "text/html; charset=utf-8", head)
    def do_GET(self): self._get()
    def do_HEAD(self): self._get(head=True)
    def _method_not_allowed(self):
        self._send(405, b'{"erro":"metodo nao permitido"}', "application/json")
    do_POST = _method_not_allowed
    do_PUT = _method_not_allowed
    do_PATCH = _method_not_allowed
    do_DELETE = _method_not_allowed
    def log_message(self, *args): pass

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    if not 1 <= port <= 65535: raise SystemExit("porta invalida")
    print(f"Front vivo local exemplo em http://127.0.0.1:{port}")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
