"""Serves SnippetBundles/ for Play mode, as Unity's own page server can't hand out parts of a file and .bee needs that.
python tools/bundle_server.py   ->  http://localhost:42170/<file>.bee   (stop with Ctrl+C)
python tools/bundle_server.py 20  hands them out at 20 Mbit/s, to see what players on a slow line see"""
import http.server, os, re, sys, time

RATE = float(sys.argv[1]) * 125_000 if len(sys.argv) > 1 else 0  # bytes a second

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "SnippetBundles")

class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def answer(self, body):
        name = self.path.split("?")[0].lstrip("/")
        path = os.path.join(ROOT, name)
        if not re.fullmatch(r"[\w.-]+\.bee", name) or not os.path.isfile(path):
            self.send_response(404); self.send_header("Content-Length", "0"); self.end_headers(); return
        size = os.path.getsize(path); first, last = 0, size - 1
        part = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if part and (part[1] or part[2]):
            if part[1]: first = int(part[1]); last = min(int(part[2] or last), size - 1)
            else: first = max(0, size - int(part[2]))
            if first > last:
                self.send_response(416); self.send_header("Content-Range", f"bytes */{size}"); self.send_header("Content-Length", "0"); self.end_headers(); return
            self.send_response(206); self.send_header("Content-Range", f"bytes {first}-{last}/{size}")
        else: self.send_response(200)
        self.send_header("Accept-Ranges", "bytes"); self.send_header("ETag", f'"{size:x}-{int(os.path.getmtime(path)):x}"'); self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Content-Length", str(last - first + 1)); self.end_headers()
        if not body: return
        with open(path, "rb") as f:
            f.seek(first); left = last - first + 1
            while left:
                data = f.read(min(left, 1 << 16 if RATE else 1 << 20))
                if not data: break
                self.wfile.write(data); left -= len(data)
                if RATE: time.sleep(len(data) / RATE)
    def do_GET(self): self.answer(True)
    def do_HEAD(self): self.answer(False)

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 42170), Handler).serve_forever()
