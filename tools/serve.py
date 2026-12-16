#!/usr/bin/env python3
"""Local preview with the same extensionless URLs GitHub Pages serves.

    python3 tools/serve.py      then open http://localhost:8123
"""
import http.server, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, p):
        f = super().translate_path(p)
        return f + ".html" if not os.path.exists(f) and os.path.exists(f + ".html") else f
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", 8123), H).serve_forever()
