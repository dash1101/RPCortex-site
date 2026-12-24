#!/usr/bin/env python3
"""Make img/og.png, the 1200 x 630 picture shown when somebody shares a link, from site/og.html.

    <python with Playwright> site/og.py [path to a Chromium]
"""
import os
import sys

from playwright.sync_api import sync_playwright

SITE = os.path.dirname(os.path.abspath(__file__))
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=sys.argv[1] if len(sys.argv) > 1 else None)
    page = browser.new_page(viewport={"width": 1200, "height": 630}, color_scheme="dark")
    page.goto("file://" + os.path.join(SITE, "og.html"))
    page.evaluate("document.fonts.ready")
    page.screenshot(path=os.path.join(os.path.dirname(SITE), "img", "og.png"))
    browser.close()
