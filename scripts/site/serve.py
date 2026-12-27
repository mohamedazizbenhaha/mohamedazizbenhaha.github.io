"""Local preview: the static files plus the rewrites of _redirects, as Netlify serves them. python scripts/site/serve.py [port]"""

import functools
import http.server
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
RULES = dict(line.split()[:2] for line in (ROOT / "_redirects").read_text(encoding="utf-8").splitlines() if line.startswith("/"))


class Handler(http.server.SimpleHTTPRequestHandler):
    def send_head(self):
        self.path = RULES.get(self.path.split("?")[0].rstrip("/"), self.path)
        return super().send_head()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8770
    http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=ROOT)).serve_forever()
