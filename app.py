"""
Stamp: watermark + dietary badges for product photos, ready for Shopify.

Drop in photos, tick each sweet's badges (GF, VG, V, DF, Halal), and export
them all at once. The images are drawn in your browser; this small server just
remembers your settings and logo, and saves the finished files to a folder.

Runs locally at http://127.0.0.1:8768 using only Python's standard library.
"""

import json
import os
import re
import subprocess
import sys
import threading
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HOST = "127.0.0.1"
PORT = int(os.environ.get("STAMP_PORT", "8768"))
BASE = Path(__file__).resolve().parent
WORK = Path(os.environ.get("STAMP_DIR", BASE / "workspace"))
ASSETS = WORK / "assets"
EXPORTS = WORK / "exports"
STATIC = BASE / "static"
SETTINGS = WORK / "settings.json"
for d in (ASSETS, EXPORTS):
    d.mkdir(parents=True, exist_ok=True)

ASSET_KINDS = {"logo", "badge-gf", "badge-vg", "badge-v", "badge-df", "badge-halal"}
EXTS = {"jpg": "image/jpeg", "png": "image/png", "webp": "image/webp"}
MAX_UPLOAD = 40 * 1024 * 1024


def slug(s):
    s = re.sub(r"\.[a-z0-9]{2,4}$", "", (s or "").strip().lower())
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:80] or "image"


def asset_path(kind):
    return ASSETS / f"{kind}.png"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_json(self, data, code=200):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, path, ctype):
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            return self.send_file(STATIC / "index.html", "text/html; charset=utf-8")
        if u.path == "/api/settings":
            try:
                s = json.loads(SETTINGS.read_text())
            except (FileNotFoundError, ValueError):
                s = {}
            s["assets"] = sorted(k for k in ASSET_KINDS if asset_path(k).exists())
            s["exportDir"] = str(EXPORTS)
            return self.send_json(s)
        m = re.fullmatch(r"/assets/([a-z-]+)\.png", u.path)
        if m and m.group(1) in ASSET_KINDS and asset_path(m.group(1)).exists():
            return self.send_file(asset_path(m.group(1)), "image/png")
        self.send_json({"error": "Not found"}, 404)

    def read_body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_UPLOAD:
            raise ValueError("File is empty or too big (40 MB max)")
        return self.rfile.read(n)

    def do_POST(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path == "/api/settings":
                data = json.loads(self.read_body())
                data.pop("assets", None)
                data.pop("exportDir", None)
                SETTINGS.write_text(json.dumps(data, indent=2))
                return self.send_json({"ok": True})
            if u.path == "/api/asset":
                kind = q.get("kind", "")
                if kind not in ASSET_KINDS:
                    return self.send_json({"error": "Unknown asset"}, 400)
                if q.get("remove"):
                    asset_path(kind).unlink(missing_ok=True)
                    return self.send_json({"ok": True})
                body = self.read_body()
                if not body.startswith(b"\x89PNG"):
                    return self.send_json({"error": "Send the image as PNG"}, 400)
                asset_path(kind).write_bytes(body)
                return self.send_json({"ok": True})
            if u.path == "/api/export":
                ext = q.get("ext", "jpg")
                if ext not in EXTS:
                    return self.send_json({"error": "Unknown format"}, 400)
                body = self.read_body()
                folder = EXPORTS / (q.get("batch") if re.fullmatch(r"\d{8}-\d{4}", q.get("batch", "")) else datetime.now().strftime("%Y%m%d-%H%M"))
                folder.mkdir(parents=True, exist_ok=True)
                name = slug(q.get("name"))
                out = folder / f"{name}.{ext}"
                i = 2
                while out.exists() and q.get("overwrite") != "1":
                    out = folder / f"{name}-{i}.{ext}"
                    i += 1
                out.write_bytes(body)
                return self.send_json({"file": out.name, "folder": str(folder), "bytes": len(body)})
            if u.path == "/api/open":
                target = EXPORTS
                b = q.get("batch", "")
                if re.fullmatch(r"\d{8}-\d{4}", b) and (EXPORTS / b).is_dir():
                    target = EXPORTS / b
                if sys.platform == "darwin":
                    subprocess.Popen(["open", str(target)])
                elif os.name == "nt":
                    os.startfile(str(target))  # noqa
                else:
                    subprocess.Popen(["xdg-open", str(target)])
                return self.send_json({"ok": True, "folder": str(target)})
        except ValueError as e:
            return self.send_json({"error": str(e)}, 400)
        except OSError as e:
            return self.send_json({"error": f"Couldn't save: {e.strerror}"}, 500)
        self.send_json({"error": "Not found"}, 404)


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    url = f"http://{HOST}:{PORT}"
    print(f"Stamp is running at {url}  (Ctrl+C to stop)")
    print(f"Finished images go to: {EXPORTS}")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBye!")


if __name__ == "__main__":
    main()
