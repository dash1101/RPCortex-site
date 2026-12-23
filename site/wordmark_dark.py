#!/usr/bin/env python3
"""Make img/rpcortex-wordmark-sm-dark.png, the nav's wordmark for the light theme: the letters of
img/rpcortex-wordmark-sm.png in near-black, with the flag and the three bars as they are.

    <python with Pillow> site/wordmark_dark.py
"""
import os

from PIL import Image

IMG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "img")
INK = (11, 12, 15)

im = Image.open(os.path.join(IMG, "rpcortex-wordmark-sm.png")).convert("RGBA")
px = im.load()
for y in range(im.height):
    for x in range(im.width):
        r, g, b, a = px[x, y]
        w = min(r, g, b) / 255                 # how white it is: 1 in a letter, less where a letter meets a colour
        if a and w > 70 / 255:                 # the flag is (255, 70, 70); the bars have a channel at 0
            w = (w - 70 / 255) / (1 - 70 / 255) if r > max(g, b) + 8 else w
            px[x, y] = tuple(round(c * (1 - w) + i * w) for c, i in zip((r, g, b), INK)) + (a,)
im.save(os.path.join(IMG, "rpcortex-wordmark-sm-dark.png"), optimize=True)
