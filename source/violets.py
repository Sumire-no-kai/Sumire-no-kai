"""Renders the violet header in assets/: python source/violets.py

violets.html ray-marches the flowers with WebGL2 in headless Chrome and posts each frame back here. The frames are then
placed on GitHub's light and dark page colours and encoded as looping WebP, plus one still each for reduced motion.
Needs Chrome (set CHROME if it is not found) and libwebp's img2webp and cwebp.
"""
import http.server
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "assets"
FRAMES, SIZE, SCALED, FRAME_MS = 96, (1692, 520), (1280, 393), 62
PAGES = {"light": (255, 255, 255), "dark": (13, 17, 23)}
CHROME = os.environ.get("CHROME") or next(
    (p for p in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", shutil.which("google-chrome"), shutil.which("chromium")) if p and Path(p).exists()), None)


def render(folder):
    done, errors = threading.Event(), []

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write((HERE / "violets.html").read_bytes())

        def do_POST(self):
            body = self.rfile.read(int(self.headers["Content-Length"]))
            self.send_response(204)
            self.end_headers()
            if self.path.startswith("/frame/"):
                (folder / f"{int(self.path[7:]):03d}.png").write_bytes(body)
            elif self.path == "/log":
                errors.append(body.decode())
                done.set()
            else:
                done.set()

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/?n={FRAMES}&aa=2&w={SIZE[0]}&h={SIZE[1]}"
    profile = tempfile.mkdtemp()
    chrome = subprocess.Popen([CHROME, "--headless=new", "--enable-gpu", "--no-first-run", "--remote-debugging-port=0", f"--user-data-dir={profile}", url],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        finished = done.wait(600)
    finally:
        chrome.terminate()
        chrome.wait()
        server.shutdown()
        shutil.rmtree(profile, ignore_errors=True)
    frames = sorted(folder.glob("*.png"))
    if errors or not finished or len(frames) != FRAMES:
        raise SystemExit(f"Rendered {len(frames)} of {FRAMES} frames. {' '.join(errors)}")
    return frames


def flatten(job):
    frame, name, folder = job
    image = Image.open(frame).convert("RGBA")
    page = Image.new("RGBA", image.size, PAGES[name] + (255,))
    page.alpha_composite(image)
    page.convert("RGB").resize(SCALED, Image.LANCZOS).save(folder / name / frame.name, compress_level=1)


def encode(job):
    name, folder = job
    frames = sorted((folder / name).glob("*.png"))
    subprocess.run(["img2webp", "-loop", "0", "-min_size", "-lossy", "-q", "60", "-m", "3", "-d", str(FRAME_MS), *frames, "-o", OUT / f"violets-{name}.webp"], check=True, capture_output=True)
    subprocess.run(["cwebp", "-quiet", "-q", "82", frames[0], "-o", OUT / f"violets-still-{name}.webp"], check=True)


if not CHROME:
    raise SystemExit("Chrome not found. Set CHROME to its executable.")
OUT.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as temp, ThreadPoolExecutor(6) as pool:
    folder = Path(temp)
    raw = folder / "raw"
    for path in (raw, *(folder / name for name in PAGES)):
        path.mkdir()
    frames = render(raw)
    list(pool.map(flatten, [(frame, name, folder) for frame in frames for name in PAGES]))
    list(pool.map(encode, [(name, folder) for name in PAGES]))
