#!/usr/bin/env python3
"""Draw the Cutest Puppy — a code-drawn cartoon puppy portrait.

Writes one 1024x1024 PNG to /output/entry.png using only the Python
standard library: a tiny hand-rolled PNG encoder plus a scanline
rasterizer (ellipses, polygons, bezier strokes) rendered at 2x and
downsampled for smooth edges. No network, no external files.
"""
import math
import os
import struct
import zlib
from binascii import crc32

SS = 2                      # supersampling factor
W = H = 1024
BW, BH = W * SS, H * SS
buf = bytearray(BW * BH * 3)

# ---- palette ---------------------------------------------------------
TOP = (255, 239, 210)       # warm cream sky, top
BOTTOM = (255, 214, 160)    # warm cream sky, bottom
GLOW = (255, 250, 236)
FUR = (233, 184, 114)       # caramel fur
FUR_DARK = (138, 90, 46)    # dark brown (ears, outlines)
FUR_EDGE = (201, 150, 84)   # soft outline tone
FUR_INNER = (201, 138, 75)  # inner ear
LIGHT = (251, 227, 184)     # cream belly / muzzle
NOSE = (46, 27, 16)
TONGUE = (242, 139, 168)
TONGUE_LINE = (214, 110, 140)
BOW = (228, 87, 91)
BOW_DARK = (196, 60, 64)
BLUSH = (245, 163, 163)
PINK = (242, 139, 168)
GOLD = (249, 215, 122)
RUG = (249, 211, 176)
RUG_EDGE = (239, 185, 140)
BONE = (251, 227, 184)


def _blend(base, over, a):
    return tuple(int(round(base[i] * (1.0 - a) + over[i] * a)) for i in range(3))


def _span(y, x0, x1, rgb):
    x0 = max(0, int(x0))
    x1 = min(BW, int(x1))
    if x1 <= x0 or y < 0 or y >= BH:
        return
    buf[(y * BW + x0) * 3:(y * BW + x1) * 3] = bytes(rgb) * (x1 - x0)


def grad_color(y):
    """Background gradient colour at buffer row y."""
    t = y / max(1, BH - 1)
    return tuple(int(round(TOP[i] * (1.0 - t) + BOTTOM[i] * t)) for i in range(3))


def vgrad():
    for y in range(BH):
        buf[y * BW * 3:(y + 1) * BW * 3] = bytes(grad_color(y)) * BW


def ellipse(cx, cy, rx, ry, rgb, alpha=1.0, base_fn=None):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    y0 = max(0, int(math.floor(cy - ry)))
    y1 = min(BH - 1, int(math.ceil(cy + ry)))
    for y in range(y0, y1 + 1):
        dy = (y + 0.5 - cy) / ry
        if abs(dy) > 1.0:
            continue
        dx = rx * math.sqrt(1.0 - dy * dy)
        c = rgb
        if alpha < 1.0:
            base = base_fn(y) if base_fn else (255, 255, 255)
            c = _blend(base, rgb, alpha)
        _span(y, math.ceil(cx - dx), math.floor(cx + dx) + 1, c)


def circle(cx, cy, r, rgb, alpha=1.0, base_fn=None):
    ellipse(cx, cy, r, r, rgb, alpha, base_fn)


def polygon(pts, rgb):
    P = [(x * SS, y * SS) for x, y in pts]
    ys = [p[1] for p in P]
    y0 = max(0, int(math.floor(min(ys))))
    y1 = min(BH - 1, int(math.ceil(max(ys))))
    n = len(P)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x1, y1p = P[i]
            x2, y2p = P[(i + 1) % n]
            if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                xs.append(x1 + (yc - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(y, int(math.ceil(xs[i])), int(math.floor(xs[i + 1])) + 1, rgb)


def rellipse(cx, cy, rx, ry, angle_deg, rgb, steps=64):
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(steps):
        t = 2.0 * math.pi * i / steps
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    polygon(pts, rgb)


def bezier(p0, p1, p2, width, rgb, steps=28):
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        ellipse(x, y, width / 2.0, width / 2.0, rgb)


def thick_line(p0, p1, width, rgb):
    d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    steps = max(1, int(d / max(1.0, width * 0.5)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(p0[0] + (p1[0] - p0[0]) * t,
                p0[1] + (p1[1] - p0[1]) * t, width / 2.0, width / 2.0, rgb)


def heart(cx, cy, r, rgb):
    circle(cx - r * 0.45, cy - r * 0.25, r * 0.55, rgb)
    circle(cx + r * 0.45, cy - r * 0.25, r * 0.55, rgb)
    polygon([(cx - r * 0.95, cy - r * 0.05), (cx + r * 0.95, cy - r * 0.05),
             (cx, cy + r * 1.05)], rgb)


def sparkle(cx, cy, r, rgb):
    polygon([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
             (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
             (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
             (cx - r * 0.28, cy - r * 0.28)], rgb)


def paw(cx, cy, s, rgb):
    ellipse(cx, cy + s * 0.28, s * 0.42, s * 0.34, rgb)
    circle(cx - s * 0.42, cy - s * 0.28, s * 0.2, rgb)
    circle(cx, cy - s * 0.42, s * 0.2, rgb)
    circle(cx + s * 0.42, cy - s * 0.28, s * 0.2, rgb)


def draw():
    # ---- background ----
    vgrad()
    ellipse(512, 470, 440, 410, GLOW, alpha=0.55, base_fn=grad_color)
    # faint paw prints and decorations
    paw(150, 700, 34, (243, 201, 143))
    paw(880, 640, 30, (243, 201, 143))
    paw(130, 320, 28, (243, 201, 143))
    paw(905, 330, 26, (243, 201, 143))
    heart(170, 170, 26, PINK)
    heart(858, 218, 21, PINK)
    sparkle(300, 140, 26, GOLD)
    sparkle(760, 132, 22, GOLD)
    sparkle(884, 486, 18, GOLD)
    sparkle(140, 500, 16, GOLD)

    # ---- rug + floor shadow ----
    ellipse(512, 890, 400, 105, RUG_EDGE)
    ellipse(512, 890, 372, 88, RUG)
    ellipse(512, 900, 300, 45, (232, 168, 124), alpha=0.30,
            base_fn=lambda y: RUG)

    # ---- tail (behind body, wagging up clear of the silhouette) ----
    bezier((694, 828), (806, 772), (848, 636), 58, FUR, steps=30)
    circle(850, 630, 32, LIGHT)

    # ---- bone prop, lower left ----
    rellipse(215, 880, 62, 20, -18, BONE)
    circle(168, 862, 20, BONE)
    circle(168, 898, 20, BONE)
    circle(262, 862, 20, BONE)
    circle(262, 898, 20, BONE)

    # ---- body ----
    ellipse(512, 795, 218, 168, FUR_EDGE)
    ellipse(512, 795, 212, 162, FUR)
    ellipse(512, 835, 128, 105, LIGHT)
    # back paws
    ellipse(348, 908, 72, 36, FUR)
    ellipse(676, 908, 72, 36, FUR)
    thick_line((330, 892), (330, 920), 5, FUR_DARK)
    thick_line((366, 892), (366, 920), 5, FUR_DARK)
    thick_line((658, 892), (658, 920), 5, FUR_DARK)
    thick_line((694, 892), (694, 920), 5, FUR_DARK)
    # front paws
    ellipse(440, 875, 52, 62, LIGHT)
    ellipse(584, 875, 52, 62, LIGHT)
    thick_line((428, 852), (428, 908), 5, FUR_DARK)
    thick_line((452, 852), (452, 908), 5, FUR_DARK)
    thick_line((572, 852), (572, 908), 5, FUR_DARK)
    thick_line((596, 852), (596, 908), 5, FUR_DARK)

    # ---- ears (behind head) ----
    rellipse(300, 470, 80, 158, 24, FUR_DARK)
    rellipse(312, 482, 48, 108, 24, FUR_INNER)
    rellipse(724, 470, 80, 158, -24, FUR_DARK)
    rellipse(712, 482, 48, 108, -24, FUR_INNER)

    # ---- head ----
    ellipse(512, 430, 244, 224, FUR_EDGE)
    ellipse(512, 430, 238, 218, FUR)
    # forehead heart blaze (a tiny cream heart, not a plain oval)
    heart(512, 288, 40, LIGHT)

    # ---- muzzle ----
    ellipse(448, 545, 88, 64, LIGHT)
    ellipse(576, 545, 88, 64, LIGHT)
    ellipse(512, 578, 72, 46, LIGHT)

    # ---- tongue ----
    ellipse(512, 622, 40, 50, TONGUE)
    thick_line((512, 600), (512, 655), 5, TONGUE_LINE)

    # ---- nose ----
    circle(478, 508, 18, NOSE)
    circle(546, 508, 18, NOSE)
    ellipse(512, 518, 44, 30, NOSE)
    ellipse(496, 506, 13, 8, (255, 255, 255), alpha=0.85,
            base_fn=lambda y: NOSE)

    # ---- mouth ----
    bezier((512, 552), (480, 585), (448, 588), 7, NOSE, steps=20)
    bezier((512, 552), (544, 585), (576, 588), 7, NOSE, steps=20)

    # ---- eyes ----
    ellipse(414, 418, 54, 58, NOSE)
    ellipse(610, 418, 54, 58, NOSE)
    ellipse(396, 398, 19, 19, (255, 255, 255))
    ellipse(592, 398, 19, 19, (255, 255, 255))
    ellipse(430, 440, 8, 8, (255, 255, 255))
    ellipse(626, 440, 8, 8, (255, 255, 255))
    # eyelashes, outer top corners
    thick_line((366, 372), (350, 356), 5, NOSE)
    thick_line((378, 364), (366, 344), 5, NOSE)
    thick_line((658, 372), (674, 356), 5, NOSE)
    thick_line((646, 364), (658, 344), 5, NOSE)

    # ---- eyebrows (worried-cute, raised inside) ----
    bezier((378, 338), (412, 322), (448, 336), 7, FUR_DARK, steps=16)
    bezier((576, 336), (612, 322), (646, 338), 7, FUR_DARK, steps=16)

    # ---- blush ----
    ellipse(348, 508, 44, 26, BLUSH, alpha=0.55,
            base_fn=lambda y: FUR)
    ellipse(676, 508, 44, 26, BLUSH, alpha=0.55,
            base_fn=lambda y: FUR)

    # ---- red bow on the right ear ----
    polygon([(716, 300), (668, 272), (668, 330)], BOW)
    polygon([(716, 300), (764, 272), (764, 330)], BOW)
    circle(716, 300, 16, BOW_DARK)


def downsample():
    out = bytearray(W * H * 3)
    for oy in range(H):
        r0 = (2 * oy) * BW * 3
        r1 = (2 * oy + 1) * BW * 3
        o = oy * W * 3
        for ox in range(W):
            i0 = r0 + ox * 6
            i1 = r1 + ox * 6
            out[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3] + 2) // 4
            out[o + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4] + 2) // 4
            out[o + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5] + 2) // 4
            o += 3
    return bytes(out)


def png_bytes(rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes(downsample())
    assert len(data) <= 1048576, f"entry.png too big: {len(data)} bytes"
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    print(f"wrote {out}: {W}x{H}, {len(data)} bytes")


if __name__ == "__main__":
    main()
