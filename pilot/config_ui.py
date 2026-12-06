"""Local pages: python3 pilot/config_ui.py, then open the printed URL (port 8765, or the next free one).

Serves pilot/web/ (run picker at /, episode viewer, policy explainer), models.json, and pilot/logs/
so the episode viewer can open logs: /web/episode_viewer.html?src=/logs/<path>.jsonl
Save in the run picker writes pilot/runs/<name>.json (never overwrites).
"""
import json
import posixpath
import re
import urllib.parse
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
            self.path = "/web/run_picker.html"
        path = posixpath.normpath(urllib.parse.unquote(self.path.split("?", 1)[0]))
        if not (path == "/models.json" or path.startswith(("/web/", "/logs/"))):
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
    url = f"http://127.0.0.1:{port}"
    print(f"Run picker:       {url}\nEpisode viewer:   {url}/web/episode_viewer.html\n"
          f"Policy explainer: {url}/web/policy_explainer.html\n(Ctrl+C to stop)", flush=True)
    server.serve_forever()
