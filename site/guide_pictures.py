#!/usr/bin/env python3
"""Take the pictures the guides show, into img/docs/ (needs a Python with playwright and pillow).

    python3 site/guide_pictures.py [--chromium PATH]

  studio.webp   RPC Studio's own copy on this site (studio/?demo), with its pretend board
"""

import argparse
import functools
import http.server
import io
import os
import threading

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--chromium", help="the browser to use, if playwright's own is not installed")
    a = ap.parse_args()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    out = os.path.join(ROOT, "img", "docs")
    os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=a.chromium)
        pg = b.new_page(viewport={"width": 1180, "height": 700}, device_scale_factor=1.4, reduced_motion="reduce", color_scheme="dark")
        pg.goto("http://127.0.0.1:%d/studio/?demo" % srv.server_port)
        pg.wait_for_timeout(1500)
        pg.get_by_role("button", name="Connect a board").click()
        pg.wait_for_timeout(1500)
        pg.get_by_role("button", name="Choose device").click()
        pg.wait_for_timeout(6000)
        pg.keyboard.press("1")
        pg.wait_for_timeout(2500)
        Image.open(io.BytesIO(pg.screenshot())).convert("RGB").save(os.path.join(out, "studio.webp"), quality=82, method=6)
        b.close()
    srv.shutdown()


if __name__ == "__main__":
    main()
