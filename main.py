#!/usr/bin/env python3
"""One image: the cat who definitely didn't touch the sofa.

Pure-standard-library raster render, deterministic. Writes entry.png
into MAKEFUN_OUTPUT_DIR, or /output when that is set, else beside
this file. No text anywhere in the picture.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        row = bytes(c) * (min(W, x1) - max(0, x0))
        px[base + max(0, x0) * 3: base + min(W, x1) * 3] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        rect(cx - dx, y, cx + dx + 1, y + 1, c)


def ring(cx, cy, rx, ry, c, thick=8, a0=0, a1=360):
    steps = max(60, int((a1 - a0) * 2))
    for s in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * s / steps)
        ellipse(int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)),
                thick // 2 + 1, thick // 2 + 1, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, c)


def line(x0, y0, x1, y1, c, thick=5):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(n + 1):
        ellipse(int(x0 + (x1 - x0) * s / n), int(y0 + (y1 - y0) * s / n),
                thick // 2 + 1, thick // 2 + 1, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, c)


random.seed(7)
# wall and floor
rect(0, 0, W, 700, (246, 238, 226))
rect(0, 700, W, H, (214, 183, 148))
for x in range(0, W, 128):
    line(x, 700, x - 60, H, (196, 164, 128), 3)
# crooked picture frame
poly([(700, 90), (930, 70), (940, 270), (710, 290)], (120, 90, 60))
poly([(716, 102), (916, 84), (925, 256), (726, 274)], (255, 252, 245))
ellipse(820, 170, 50, 50, (250, 205, 120))
# rug
ellipse(520, 875, 430, 115, (176, 92, 84))
ellipse(520, 875, 370, 85, (196, 116, 104))

# sofa
SOFA = (88, 122, 140)
DARK = (64, 96, 112)
LIGHT = (116, 152, 168)
rrect(110, 330, 700, 640, 60, SOFA)
rrect(110, 330, 700, 470, 60, LIGHT)
rrect(150, 540, 410, 660, 40, LIGHT)
rrect(420, 540, 680, 660, 40, LIGHT)
rrect(80, 450, 200, 700, 55, SOFA)
rrect(620, 450, 740, 700, 55, SOFA)
rrect(110, 630, 710, 730, 30, DARK)
for lx in (160, 640):
    rect(lx, 725, lx + 26, 775, (90, 64, 40))

# evidence 1: cat-shaped dent in the left cushion
DENT = (58, 88, 104)
ellipse(295, 598, 90, 52, DENT)
ellipse(295, 540, 50, 45, DENT)
poly([(258, 512), (270, 468), (296, 500)], DENT)
poly([(300, 500), (326, 468), (334, 514)], DENT)
ring(295, 598, 90, 52, (40, 66, 80), 6, 20, 160)

# evidence 2: claw scratches on arm and back
for i in range(4):
    x0 = 645 + i * 22
    line(x0, 470, x0 - 34, 600, (240, 244, 240), 7)
    line(x0, 470, x0 - 34, 600, (52, 78, 92), 2)
for i in range(3):
    x0 = 500 + i * 26
    line(x0, 360, x0 - 26, 460, (240, 244, 240), 6)

# evidence 3: toppled cushion, stuffing spilling
poly([(430, 800), (640, 760), (690, 880), (480, 930)], LIGHT)
for i in range(14):
    cx = 640 + random.randint(-10, 70)
    cy = 800 + random.randint(-20, 60)
    r = random.randint(12, 30)
    ellipse(cx, cy, r, r // 2, (255, 250, 238))

# evidence 4: orange fur on the sofa and a trail to the cat
FUR = (240, 150, 60)
for _ in range(90):
    x = random.randint(130, 700)
    y = random.randint(360, 680)
    ring(x + 13, y + 6, 13, 6, FUR, 4, 200, 340)
for t in range(26):
    x = 560 + t * 9 + random.randint(-14, 14)
    y = 800 + int(40 * math.sin(t / 4)) + random.randint(-8, 8)
    ring(x + 15, y + 7, 15, 7, FUR, 5, 200, 340)

# the cat, bolt upright beside the sofa, halo of innocence
CX, CY = 845, 690
CAT = (245, 156, 66)
CATD = (214, 120, 40)
CREAM = (255, 240, 220)
ring(CX + 5, CY + 135, 125, 75, CATD, 34, 10, 200)
ellipse(CX, CY + 65, 95, 125, CAT)
ellipse(CX, CY + 98, 55, 88, CREAM)
for yy in range(CY - 30, CY + 130, 42):
    ring(CX - 62, yy + 22, 33, 22, CATD, 9, 250, 330)
    ring(CX + 62, yy + 22, 33, 22, CATD, 9, 210, 290)
ellipse(CX - 28, CY + 178, 24, 28, CAT)
ellipse(CX + 28, CY + 178, 24, 28, CAT)
ellipse(CX, CY - 130, 105, 105, CAT)
poly([(CX - 92, CY - 190), (CX - 78, CY - 300), (CX - 18, CY - 225)], CAT)
poly([(CX + 92, CY - 190), (CX + 78, CY - 300), (CX + 18, CY - 225)], CAT)
poly([(CX - 78, CY - 205), (CX - 72, CY - 268), (CX - 34, CY - 222)],
     (250, 180, 175))
poly([(CX + 78, CY - 205), (CX + 72, CY - 268), (CX + 34, CY - 222)],
     (250, 180, 175))
ellipse(CX, CY - 76, 58, 39, CREAM)
for ex in (CX - 46, CX + 46):
    ellipse(ex, CY - 150, 30, 35, (255, 255, 255))
    ellipse(ex, CY - 155, 17, 27, (52, 44, 40))
    ellipse(ex + 1, CY - 167, 7, 9, (255, 255, 255))
ring(CX - 48, CY - 202, 34, 22, CATD, 8, 200, 330)
ring(CX + 48, CY - 202, 34, 22, CATD, 8, 210, 340)
poly([(CX - 12, CY - 102), (CX + 12, CY - 102), (CX, CY - 86)],
     (232, 110, 120))
ring(CX - 13, CY - 81, 13, 15, (120, 70, 50), 5, 20, 140)
ring(CX + 13, CY - 81, 13, 15, (120, 70, 50), 5, 40, 160)
for s in (-1, 1):
    for i, dy in enumerate((-92, -78, -64)):
        line(CX + s * 42, CY + dy, CX + s * 140, CY + dy - 14 + i * 14,
             (255, 255, 255), 4)
ring(CX, CY - 325, 72, 20, (250, 205, 80), 13)
for dx, dy, r in ((-38, -262, 20), (-14, -276, 24), (12, -264, 18)):
    ellipse(CX + dx, CY + dy, r, r // 2, (255, 250, 238))


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
               for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
if not out_dir and os.path.isdir("/output"):
    out_dir = "/output"
if out_dir:
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
else:
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
assert png.startswith(b"\x89PNG\r\n\x1a\n") and len(png) > 1000
with open(out, "wb") as f:
    f.write(png)
print(out)
