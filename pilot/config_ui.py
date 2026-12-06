"""Run picker: python3 pilot/config_ui.py, then open the printed URL (port 8765, or the next free one).

Serves config.html and models.json; Save writes pilot/runs/<name>.json (never overwrites).
"""
import json
import re
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
PORT = 8765


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(HERE), **kw)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.path = "/config.html"
        if self.path not in ("/config.html", "/models.json"):
            return self.send_error(404)
        super().do_GET()

    def do_POST(self):
        if self.path != "/save":
            return self.send_error(404)
        cfg = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        name = cfg.get("name", "")
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", name):
            return self._reply(400, {"error": "name: lowercase letters, digits, - and _ only"})
        path = RUNS / f"{name}.json"
        if path.exists():
            return self._reply(409, {"error": f"runs/{name}.json already exists; pick another name"})
        RUNS.mkdir(exist_ok=True)
        path.write_text(json.dumps(cfg, indent=2) + "\n")
        self._reply(200, {"path": f"pilot/runs/{name}.json",
                          "command": f"modal run pilot/train_grpo.py --config pilot/runs/{name}.json"})

    def _reply(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    for port in range(PORT, PORT + 20):
        try:
            server = HTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    print(f"Run picker at http://127.0.0.1:{port}  (Ctrl+C to stop)", flush=True)
    server.serve_forever()
