"""Textless cover: two agents, blue and orange, each pass an identical page into one small GPU card.

    python3 docs/make_cover.py       # writes docs/devto-cover.<hash>.jpg and docs/builder-cover.<hash>.jpg
"""

import hashlib
import pathlib

from PIL import Image, ImageDraw

SURFACE = (26, 26, 25)
TILE = (40, 40, 38)
PAPER = (236, 233, 222)
MUTED = (128, 127, 120)
BLUE = (57, 135, 229)
ORANGE = (217, 89, 38)
GREEN = (46, 125, 82)
GREEN_D = (32, 92, 60)
GOLD = (201, 162, 39)

S = 2
OUT = pathlib.Path(__file__).parent


def scene(w, h):
    img = Image.new("RGB", (w * S, h * S), SURFACE)
    d = ImageDraw.Draw(img)
    cx, cy = w * S // 2, h * S // 2
    u = h * S / 578

    def R(x0, y0, x1, y1):
        return [cx + x0 * u, cy + y0 * u, cx + x1 * u, cy + y1 * u]

    for x in range(0, w * S, int(46 * u)):
        d.line([x, 0, x, h * S], fill=(31, 31, 30), width=1)
    for y in range(0, h * S, int(46 * u)):
        d.line([0, y, w * S, y], fill=(31, 31, 30), width=1)

    def agent(x, col):
        d.rounded_rectangle(R(x - 50, -30, x + 50, 110), radius=22 * u, fill=PAPER)
        d.rounded_rectangle(R(x - 70, -140, x + 70, -40), radius=30 * u, fill=PAPER)
        d.rounded_rectangle(R(x - 52, -118, x + 52, -62), radius=18 * u, fill=SURFACE)
        d.ellipse(R(x - 30, -100, x - 12, -82), fill=col)
        d.ellipse(R(x + 12, -100, x + 30, -82), fill=col)
        d.line(R(x, -140, x, -170), fill=PAPER, width=int(6 * u))
        d.ellipse(R(x - 12, -184, x + 12, -160), fill=col)

    def page(x, y, col):
        d.rectangle(R(x, y, x + 70, y + 90), fill=PAPER)
        for i in range(4):
            d.rectangle(R(x + 12, y + 16 + i * 17, x + 58 - (i % 2) * 14, y + 24 + i * 17), fill=col if i == 0 else MUTED)

    agent(-470, BLUE)
    agent(470, ORANGE)
    # identical pages travelling toward the card
    page(-360, 20, BLUE)
    page(-250, 60, BLUE)
    page(180, 20, ORANGE)
    page(290 - 220, 60, ORANGE)
    # one GPU card in the middle
    d.rounded_rectangle(R(-200, 140, 200, 250), radius=14 * u, fill=GREEN)
    d.rectangle(R(200, 130, 222, 260), fill=MUTED)
    for i in range(14):
        x = -170 + i * 22
        d.rectangle(R(x, 250, x + 13, 266), fill=GOLD)
    d.ellipse(R(40, 150, 130, 240), fill=GREEN_D)
    d.ellipse(R(54, 164, 116, 226), fill=TILE)
    d.ellipse(R(77, 187, 93, 203), fill=PAPER)
    for i in range(3):
        d.rectangle(R(-170 + i * 50, 170, -136 + i * 50, 204), fill=(24, 60, 42))
    return img.resize((w, h), Image.LANCZOS)


for name, (w, h) in {"devto-cover": (1376, 578), "builder-cover": (1200, 675)}.items():
    im = scene(w, h)
    tmp = OUT / f"{name}.tmp.jpg"
    im.save(tmp, quality=90)
    digest = hashlib.sha256(tmp.read_bytes()).hexdigest()[:8]
    dst = OUT / f"{name}.{digest}.jpg"
    tmp.rename(dst)
    print("wrote", dst.name, f"{w}x{h}")
