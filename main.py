#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint — entry program.

Renders one image, /output/entry.png (1024x1024, PNG, deterministic),
presenting the FIRST NOTE badge as it appears in the Detail Passport
section of a SYMPHONY Prelude profile page:

  * the FIRST NOTE stamp itself, large and unmistakable, centre frame
  * NAME: amber-stork-98
  * PRELUDE PASS: No. 0847
  * 8-NOTE MELODY: C E G A G E D C, drawn as real staff notation

Pure Python standard library only (zlib PNG encoder, hand-drawn 5x7
bitmap font): no network, no environment, no randomness, no time, no
third-party packages — the same bytes come out of every run.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
NAVY = (11, 16, 38)        # page background
NAVY2 = (16, 23, 52)       # panel background
NAVY3 = (22, 30, 66)       # seal disc
GOLD = (232, 184, 75)      # primary gold
GOLD_LT = (245, 214, 122)   # light gold
GOLD_DK = (176, 132, 40)    # dark gold edge
WHITE = (244, 241, 230)     # main text
MUTED = (154, 163, 199)     # secondary text
LINE = (58, 68, 110)        # hairlines

# ------------------------------------------------------------------- font
# 5x7 bitmap font: each glyph is 7 rows of 5 bits ('#' on, '.' off).
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
}


def text_width(s, scale):
    """Pixel width of s at the given scale (1px tracking per glyph)."""
    return len(s) * (5 * scale + scale) - scale


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * w * h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0); y0 = max(0, y0)
        x1 = min(self.w, x1); y1 = min(self.h, y1)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:(y * self.w + x1) * 3] = bytes(color) * (x1 - x0)

    def hline(self, x0, x1, y, color, thick=1):
        for t in range(thick):
            self.rect(x0, y + t, x1, y + t + 1, color)

    def vline(self, x, y0, y1, color, thick=1):
        for t in range(thick):
            self.rect(x + t, y0, x + t + 1, y1, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0); dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.set(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy; x0 += sx
            if e2 <= dx:
                err += dx; y0 += sy

    def disc(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int((r * r - dy * dy) ** 0.5) if r * r - dy * dy >= 0 else 0
            self.rect(cx - dx, y, cx + dx + 1, y + 1, color)

    def ring(self, cx, cy, r, color, thick=1, inner=(19, 26, 58)):
        # solid ring: outer disc in ring colour, inner disc in `inner`
        self.disc(cx, cy, r, color)
        self.disc(cx, cy, r - thick, inner)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            dy = (y - cy) / ry
            dx = int(rx * (1 - dy * dy) ** 0.5) if 1 - dy * dy >= 0 else 0
            self.rect(cx - dx, y, cx + dx + 1, y + 1, color)

    def poly(self, pts, color):
        # scanline fill for a simple polygon
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, color)

    def diamond(self, cx, cy, r, color):
        self.poly([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], color)

    def text(self, x, y, s, scale, color):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '#':
                        self.rect(cx + col * scale, y + row * scale,
                                  cx + col * scale + scale,
                                  y + row * scale + scale, color)
            cx += 5 * scale + scale
        return cx

    def text_centred(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)


# ------------------------------------------------------------------- image
def build():
    c = Canvas(W, H, NAVY)

    # faint staff lines across the whole page, like sheet music paper
    for y in range(150, H, 96):
        c.hline(0, W, y, (14, 20, 44), 2)

    # double gold frame
    c.rect(14, 14, W - 14, 24, GOLD_DK)
    c.rect(14, H - 24, W - 14, H - 14, GOLD_DK)
    c.rect(14, 14, 24, H - 14, GOLD_DK)
    c.rect(W - 24, 14, W - 14, H - 14, GOLD_DK)
    c.rect(30, 30, W - 30, 32, GOLD)
    c.rect(30, H - 32, W - 30, H - 30, GOLD)
    c.rect(30, 30, 32, H - 30, GOLD)
    c.rect(W - 32, 30, W - 30, H - 30, GOLD)

    # ---- header: SYMPHONY PRELUDE / PROFILE
    c.text(70, 52, "SYMPHONY PRELUDE", 4, GOLD_LT)
    c.text(W - 70 - text_width("PROFILE", 3), 58, "PROFILE", 3, MUTED)
    c.text(70, 104, "PROFILE  /  DETAIL PASSPORT", 3, GOLD)
    c.hline(70, W - 70, 140, LINE, 2)

    # ---- the FIRST NOTE stamp (seal), centre (512, 352)
    cx, cy, r = 512, 352, 188
    c.disc(cx, cy, r, NAVY3)
    c.disc(cx, cy, r - 26, (19, 26, 58))
    c.ring(cx, cy, r, GOLD, 9, inner=NAVY3)
    c.ring(cx, cy, r - 18, GOLD_DK, 3, inner=NAVY3)
    c.ring(cx, cy, r - 34, GOLD, 2)
    # small diamonds flanking the note
    c.diamond(cx - 128, cy - 52, 10, GOLD)
    c.diamond(cx + 128, cy - 52, 10, GOLD)
    # big eighth-note glyph: head + stem + flag
    c.ellipse(cx - 8, cy - 6, 36, 27, GOLD_LT)
    c.ellipse(cx - 8, cy - 6, 24, 17, GOLD)
    c.rect(cx + 20, cy - 128, cx + 32, cy - 2, GOLD_LT)
    c.poly([(cx + 32, cy - 128), (cx + 96, cy - 96),
            (cx + 96, cy - 58), (cx + 32, cy - 88)], GOLD_LT)
    # ribbon across the seal with the badge name
    c.poly([(cx - 196, cy + 84), (cx + 196, cy + 84),
            (cx + 176, cy + 140), (cx - 176, cy + 140)], GOLD)
    c.poly([(cx - 196, cy + 84), (cx - 224, cy + 112),
            (cx - 196, cy + 140)], GOLD_DK)
    c.poly([(cx + 196, cy + 84), (cx + 224, cy + 112),
            (cx + 196, cy + 140)], GOLD_DK)
    c.text_centred(cx, cy + 96, "FIRST NOTE", 5, NAVY)
    # earned line under the seal
    c.text_centred(cx, cy + 214, "SOUNDCHECK  -  CHECKED IN", 2, GOLD_LT)

    # ---- details panel
    px0, px1, py0, py1 = 70, 954, 606, 906
    c.rect(px0, py0, px1, py1, NAVY2)
    c.rect(px0, py0, px1, py0 + 3, GOLD)
    c.rect(px0, py1 - 3, px1, py1, GOLD)
    c.rect(px0, py0, px0 + 3, py1, GOLD)
    c.rect(px1 - 3, py0, px1, py1, GOLD)

    # row 1: NAME (values start at x=360 so the 12-char label never touches them)
    c.text(106, 640, "NAME", 3, GOLD)
    c.text(360, 632, "amber-stork-98", 6, WHITE)
    c.hline(106, px1 - 36, 694, LINE, 2)
    # row 2: PRELUDE PASS
    c.text(106, 726, "PRELUDE PASS", 3, GOLD)
    c.text(360, 718, "No. 0847", 6, WHITE)
    c.hline(106, px1 - 36, 780, LINE, 2)
    # row 3: MELODY — real staff notation, C E G A G E D C
    c.text(106, 822, "MELODY", 3, GOLD)
    staff_x0, staff_x1 = 360, 918
    staff_top, step = 800, 10          # 5 lines, 10px apart
    for i in range(5):
        c.hline(staff_x0, staff_x1, staff_top + i * step, MUTED, 2)
    # pitch -> y: E4 bottom line (840); one step = 5px; C4 = 850 (ledger)
    notes = [("C", 850), ("E", 840), ("G", 830), ("A", 825),
             ("G", 830), ("E", 840), ("D", 845), ("C", 850)]
    n = len(notes)
    for i, (name, ny) in enumerate(notes):
        nx = staff_x0 + 34 + i * ((staff_x1 - staff_x0 - 68) // (n - 1))
        if ny == 850:  # ledger line through C4
            c.hline(nx - 16, nx + 16, ny, MUTED, 2)
        c.ellipse(nx, ny, 12, 9, WHITE)
        c.rect(nx + 9, ny - 34, nx + 13, ny + 2, WHITE)  # stem up
        c.text_centred(nx + 5, 862, name, 2, GOLD_LT)

    # ---- footer caption (one line, addressed to the viewer)
    c.text_centred(512, 934,
                   "FIRST NOTE stamp - Detail Passport: name, Pass No. and melody above.",
                   2, MUTED)
    c.text_centred(512, 968, "SYMPHONY PRELUDE - BNB CHAIN", 2, GOLD_DK)
    return c


# --------------------------------------------------------------------- png
def write_png(canvas, path):
    raw = b""
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw += b"\x00" + bytes(canvas.px[y * stride:(y + 1) * stride])
    data = zlib.compress(raw, 9)

    def chunk(tag, payload):
        out = struct.pack(">I", len(payload)) + tag + payload
        return out + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                      8, 2, 0, 0, 0))
    png += chunk(b"IDAT", data)
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    canvas = build()
    size = write_png(canvas, "/output/entry.png")
    print("wrote /output/entry.png %dx%d %d bytes" % (W, H, size))


if __name__ == "__main__":
    main()
