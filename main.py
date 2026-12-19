#!/usr/bin/env python3
"""Night Shift Operator mission patch v3: the wide-awake owl.

A retro-futuristic shield patch drawn entirely with the Python standard
library. An owl operator with enormous amber eyes wears an orange headset
with a mic boom, wings on a glowing console, under retro sunset bands.
Two short phrases only, in huge block letters: NIGHT OPS / WIDE AWAKE.

Rendered on a 2048x2048 canvas and box-downsampled to a crisp 1024x1024
PNG. Deterministic: every run produces a byte-identical entry.png.
"""

import math
import os
import struct
import zlib

SS = 2                 # supersampling factor
W = 1024 * SS          # canvas width  (design space is 1024x1024)
H = 1024 * SS          # canvas height
pixels = bytearray(W * H * 3)
clip_span = None       # optional per-row (x0, x1) spans in canvas coords

# Palette: deep navy field, cream, retro orange/red/teal, amber eyes.
BG = (13, 16, 32)
NAVY = (16, 27, 58)
NAVY2 = (22, 38, 78)
CREAM = (250, 240, 214)
ORANGE = (244, 124, 32)
RED = (205, 48, 44)
TEAL = (18, 96, 104)
TEAL_D = (11, 58, 68)
AMBER = (255, 176, 32)
INK = (10, 12, 24)
MINT = (96, 255, 196)
PINK = (255, 120, 140)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        if clip_span is not None:
            span = clip_span[y]
            if span is None or x < span[0] or x > span[1]:
                return
        i = (y * W + x) * 3
        pixels[i:i + 3] = bytes(color)


def rect(x, y, w, h, color):
    x, y, w, h = int(x * SS), int(y * SS), int(w * SS), int(h * SS)
    for yy in range(y, y + h):
        if clip_span is not None:
            span = clip_span[yy] if 0 <= yy < H else None
            if span is None:
                continue
            x0, x1 = max(x, span[0]), min(x + w - 1, span[1])
        else:
            x0, x1 = x, x + w - 1
        for xx in range(max(x0, 0), min(x1, W - 1) + 1):
            i = (yy * W + xx) * 3
            pixels[i:i + 3] = bytes(color)


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for xx in range(int(cx - dx), int(cx + dx) + 1):
            put(xx, yy, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def polygon(points, color):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for xx in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                put(xx, yy, color)


def thick_line(x1, y1, x2, y2, width, color):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color)


def arc(cx, cy, r, a0, a1, width, color):
    steps = max(8, int(abs(a1 - a0) * r * SS / 4))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), width / 2, color)


def shield_points(inset):
    """Shield outline: flat top, straight sides, sweeping to a bottom point."""
    x0, x1, top = 196 + inset, 828 - inset, 84 + inset
    pts = [(x0 + 40, top), (x1 - 40, top), (x1, top + 40), (x1, 500)]
    for i in range(1, 25):                     # right sweep to bottom point
        t = i / 24
        x = x1 + (512 - x1) * t * t
        y = 500 + (952 - inset - 500) * t
        pts.append((x, y))
    for i in range(23, -1, -1):                # left sweep back up
        t = i / 24
        x = x0 + (512 - x0) * t * t
        y = 500 + (952 - inset - 500) * t
        pts.append((x, y))
    pts.append((x0, top + 40))
    return pts


def make_clip(points):
    """Per-row single span for a convex-ish polygon (the inner shield)."""
    pts = [(x * SS, y * SS) for x, y in points]
    spans = [None] * H
    ys = [p[1] for p in pts]
    for yy in range(max(0, int(min(ys))), min(H - 1, int(max(ys))) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        if len(nodes) >= 2:
            spans[yy] = (int(min(nodes)), int(max(nodes)))
    return spans


# 5x7 block font, only the glyphs this patch needs. Spelling checked:
# "NIGHT OPS" and "WIDE AWAKE".
FONT = {
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    " ": ["00000"] * 7,
}


def text_width(s, scale, tracking):
    return len(s) * (5 * scale + tracking) - tracking


def draw_text(s, cx, y, scale, tracking, color, shadow=None):
    x = cx - text_width(s, scale, tracking) / 2
    for ch in s:
        glyph = FONT[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "1":
                    if shadow:
                        rect(x + col * scale + scale * 0.35,
                             y + row * scale + scale * 0.35,
                             scale, scale, shadow)
                    rect(x + col * scale, y + row * scale, scale, scale, color)
        x += 5 * scale + tracking


def star(cx, cy, r, color):
    polygon([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
             (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
             (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
             (cx - r * 0.28, cy - r * 0.28)], color)


def draw():
    global clip_span
    rect(0, 0, 1024, 1024, BG)
    # Halftone dots on the backdrop, outside the patch.
    for gy in range(28, 1024, 56):
        for gx in range(28 + (28 if (gy // 56) % 2 else 0), 1024, 56):
            circle(gx, gy, 3, (30, 38, 70))

    # Shield patch: cream border, orange keyline, navy field.
    polygon(shield_points(0), CREAM)
    polygon(shield_points(16), ORANGE)
    polygon(shield_points(30), NAVY)
    clip_span = make_clip(shield_points(30))

    # Retro sunset bands behind the owl, clipped to the shield.
    for i, (yy, col) in enumerate([(300, RED), (356, ORANGE),
                                   (412, AMBER), (468, TEAL)]):
        rect(180, yy, 664, 34, col)
    rect(180, 84, 664, 216, NAVY)              # keep the top field clean
    rect(180, 502, 664, 470, NAVY2)            # lower field

    # Stars, crescent moon, ringed planet, dashed orbit.
    for sx, sy, sr in [(300, 210, 10), (716, 196, 12), (652, 268, 8),
                       (356, 286, 8), (756, 320, 9), (272, 380, 8),
                       (770, 470, 8), (262, 520, 7), (742, 590, 7)]:
        star(sx, sy, sr, CREAM)
    # Moon and planet sit low at the sides, clear of the NIGHT OPS line.
    circle(288, 300, 24, AMBER)
    circle(301, 292, 21, NAVY)                 # crescent cut
    circle(736, 300, 20, PINK)
    arc(736, 300, 34, math.radians(195), math.radians(345), 6, CREAM)
    arc(736, 300, 34, math.radians(15), math.radians(165), 6, CREAM)
    for i in range(26):                        # dashed orbit, lower sweep only
        a = math.radians(15 + i * 6)
        if i % 2 == 0:
            circle(512 + 330 * math.cos(a), 470 + 300 * math.sin(a), 5, MINT)

    # Top lettering.
    draw_text("NIGHT OPS", 512, 128, 9, 16, CREAM, shadow=RED)

    # Owl ear tufts and head silhouette.
    polygon([(330, 330), (300, 214), (408, 272)], TEAL_D)
    polygon([(694, 330), (724, 214), (616, 272)], TEAL_D)
    ellipse(512, 452, 232, 216, TEAL_D)
    ellipse(512, 452, 232, 216, TEAL_D)
    # Cream face discs: the emblem. Two huge eyes inside them.
    circle(422, 438, 118, CREAM)
    circle(602, 438, 118, CREAM)
    for ex in (422, 602):
        circle(ex, 438, 84, AMBER)
        circle(ex, 438, 40, INK)
        circle(ex - 26, 408, 15, CREAM)        # catchlight
        circle(ex + 20, 466, 8, CREAM)
    # Beak.
    polygon([(478, 540), (546, 540), (512, 596)], ORANGE)
    polygon([(478, 540), (546, 540), (512, 566)], RED)

    # Headset: bold orange band, ear cups, mic boom to the beak.
    arc(512, 452, 238, math.radians(180), math.radians(360), 30, ORANGE)
    arc(512, 452, 238, math.radians(180), math.radians(360), 10, RED)
    for ex in (274, 750):
        rect(ex - 34, 408, 68, 128, ORANGE)
        rect(ex - 34, 408, 68, 22, RED)
        circle(ex, 478, 17, CREAM)
        circle(ex, 478, 8, TEAL_D)
    thick_line(750, 520, 640, 596, 15, ORANGE)  # mic boom
    circle(628, 600, 20, RED)
    circle(628, 600, 9, CREAM)

    # Body and chest panel with a live signal trace.
    polygon([(392, 640), (632, 640), (668, 800), (356, 800)], TEAL_D)
    rect(446, 664, 132, 74, INK)
    pts = [(456, 701), (482, 701), (494, 678), (508, 724), (520, 701),
           (544, 701), (554, 686), (564, 701)]
    for i in range(len(pts) - 1):
        thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 7, MINT)
    for i, col in enumerate([RED, AMBER, MINT]):
        circle(470 + i * 42, 766, 13, col)

    # Wings reaching to the console.
    polygon([(404, 650), (300, 730), (330, 806), (420, 760)], TEAL)
    polygon([(620, 650), (724, 730), (694, 806), (604, 760)], TEAL)

    # Console desk with glowing keys.
    polygon([(286, 800), (738, 800), (776, 862), (248, 862)], INK)
    rect(286, 800, 452, 12, TEAL)
    key_cols = [MINT, AMBER, PINK, CREAM]
    for row in range(2):
        for col in range(10):
            rect(322 + col * 40, 824 + row * 22, 26, 12,
                 key_cols[(col + row) % 4])

    clip_span = None

    # Red ribbon banner across the shield point, folded ends.
    polygon([(150, 852), (238, 826), (238, 946), (150, 920), (186, 886)], RED)
    polygon([(874, 852), (786, 826), (786, 946), (874, 920), (838, 886)], RED)
    rect(224, 816, 576, 118, RED)
    rect(224, 816, 576, 14, ORANGE)
    rect(224, 920, 576, 14, ORANGE)
    draw_text("WIDE AWAKE", 512, 838, 11, 13, CREAM, shadow=INK)


def write_png(path):
    # Box-downsample 2048 -> 1024.
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            i = (y * 1024 + x) * 3
            for c in range(3):
                s = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * W + x * SS) * 3 + c
                    for dx in range(SS):
                        s += pixels[base + dx * 3]
                out[i + c] = s // (SS * SS)
    raw = b"".join(b"\x00" + bytes(out[y * 3072:(y + 1) * 3072])
                   for y in range(1024))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


if __name__ == "__main__":
    draw()
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    size = write_png(os.path.join(output_dir, "entry.png"))
    print(f"entry.png written: {size} bytes, 1024x1024")
