"""Local preview with Vercel-style clean URLs: python3 tools/serve.py  ->  http://localhost:4321"""
import http.server, functools, os, pathlib
root = str(pathlib.Path(__file__).resolve().parent.parent)
class H(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0].split("#")[0]
        if path != "/" and "." not in os.path.basename(path) and os.path.exists(os.path.join(root, path.lstrip("/") + ".html")):
            self.path = path + ".html"
        super().do_GET()
    def send_error(self, code, message=None, explain=None):
        if code == 404:
            self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
            self.wfile.write(open(os.path.join(root, "404.html"), "rb").read()); return
        super().send_error(code, message, explain)
port = int(os.environ.get("PORT", 4321))
print(f"http://localhost:{port}")
http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(H, directory=root)).serve_forever()
