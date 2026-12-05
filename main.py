#!/usr/bin/env python3
"""news-image-20261205 — Sum up Saturday 5 December 2026's world news in one image.

Pure Python 3.13 standard library only. Draws a 1024x1024 PNG with a small
built-in 5x7 bitmap font and simple vector pictograms, then writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Stories (all reported on 5 December 2026 — see README.md for sources):
  1. US F-16 down near the Strait of Hormuz; pilot rescued by a drone boat.
  2. Ex-Trump adviser John Bolton sentenced to 6 months in prison.
  3. Papua unrest death toll rises to 64; 11,000+ displaced.
  4. Abu Dhabi Ukraine talks end; US envoys head to Moscow and Dublin.
  5. WEF offers its chair to ECB chief Christine Lagarde.
  6. Blast at Russia's Sarov nuclear research centre kills five.

Deterministic: fixed palette, fixed layout, no randomness, no timestamps,
no network. Two runs produce byte-identical output.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
NAVY = (13, 27, 42)
NAVY2 = (20, 42, 66)
GOLD = (201, 162, 39)
CREAM = (247, 243, 234)
INK = (26, 26, 26)
MUTED = (96, 96, 96)
WHITE = (255, 255, 255)
SKY = (176, 216, 240)
SEA = (38, 110, 160)
GREY = (120, 120, 120)

TAG_COLORS = [
    (178, 34, 34),    # Middle East — brick red
    (31, 78, 140),    # USA — blue
    (204, 85, 0),     # Asia — orange
    (46, 125, 50),    # Europe — green
    (106, 27, 154),   # Economy — purple
    (0, 121, 107),    # Russia — teal
]

# ------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits ("1" = on). Written from scratch for this entry.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}


class Canvas:
    """An RGB pixel buffer with simple drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.set(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def circle(self, cx, cy, r, color, thick=2):
        for a in range(0, 360, 2):
            t = math.radians(a)
            self.fill_circle(cx + int(r * math.cos(t)), cy + int(r * math.sin(t)),
                             thick, color)

    def ellipse(self, cx, cy, rx, ry, color, rot_deg=0, thick=2):
        rot = math.radians(rot_deg)
        for a in range(0, 360, 2):
            t = math.radians(a)
            ex = rx * math.cos(t)
            ey = ry * math.sin(t)
            x = cx + int(ex * math.cos(rot) - ey * math.sin(rot))
            y = cy + int(ex * math.sin(rot) + ey * math.cos(rot))
            self.fill_circle(x, y, thick, color)

    def fill_tri(self, p0, p1, p2, color):
        pts = sorted([p0, p1, p2], key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        if y0 == y2:
            return
        for y in range(y0, y2 + 1):
            if y < y1:
                t1 = (y - y0) / max(1, y1 - y0)
                xa = x0 + (x1 - x0) * t1
            else:
                t1 = (y - y1) / max(1, y2 - y1)
                xa = x1 + (x2 - x1) * t1
            t2 = (y - y0) / max(1, y2 - y0)
            xb = x0 + (x2 - x0) * t2
            lo, hi = sorted((int(xa), int(xb)))
            self.fill_rect(lo, y, hi - lo + 1, 1, color)

    # ------------------------------------------------------------ text
    def text(self, x, y, s, scale, color):
        s = s.upper()  # the built-in 5x7 font covers A-Z, 0-9, punctuation
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def text_centered(self, y, s, scale, color):
        x = (self.w - self.text_width(s, scale)) // 2
        self.text(x, y, s, scale, color)

    def wrap(self, s, max_chars):
        lines, cur = [], ""
        for word in s.split(" "):
            if cur and len(cur) + 1 + len(word) > max_chars:
                lines.append(cur)
                cur = word
            else:
                cur = (cur + " " + word) if cur else word
        if cur:
            lines.append(cur)
        return lines


# -------------------------------------------------------------- pictograms
# Each draws a small scene inside a 120x120 box at (x0, y0).

def pic_jet(c, x0, y0):
    c.fill_rect(x0, y0, 120, 120, SKY)
    c.fill_circle(x0 + 92, y0 + 22, 12, (255, 214, 64))          # sun
    # jet: fuselage, nose, wings, tail
    c.fill_rect(x0 + 22, y0 + 52, 62, 10, (60, 60, 60))          # fuselage
    c.fill_tri((x0 + 84, y0 + 52), (x0 + 84, y0 + 62),
               (x0 + 104, y0 + 57), (60, 60, 60))                # nose
    c.fill_tri((x0 + 38, y0 + 52), (x0 + 58, y0 + 52),
               (x0 + 46, y0 + 30), (90, 90, 90))                 # top wing
    c.fill_tri((x0 + 38, y0 + 62), (x0 + 58, y0 + 62),
               (x0 + 46, y0 + 84), (90, 90, 90))                 # bottom wing
    c.fill_tri((x0 + 22, y0 + 52), (x0 + 30, y0 + 52),
               (x0 + 24, y0 + 36), (90, 90, 90))                 # tail fin
    c.fill_rect(x0 + 16, y0 + 54, 8, 6, (220, 60, 40))           # exhaust flame
    # sea waves
    c.fill_rect(x0, y0 + 96, 120, 24, SEA)
    for wx in range(0, 120, 24):
        c.line(x0 + wx, y0 + 102, x0 + wx + 12, y0 + 98, WHITE, 2)
        c.line(x0 + wx + 12, y0 + 98, x0 + wx + 24, y0 + 102, WHITE, 2)
    # rescue boat
    c.fill_rect(x0 + 46, y0 + 104, 28, 8, (220, 60, 40))


def pic_bars(c, x0, y0):
    c.fill_rect(x0, y0, 120, 120, (232, 232, 228))
    c.fill_rect(x0, y0 + 96, 120, 24, (150, 150, 145))
    for bx in range(8, 120, 20):                                 # prison bars
        c.fill_rect(x0 + bx, y0 + 6, 7, 90, (60, 60, 60))
    # gavel: head + handle
    c.fill_rect(x0 + 66, y0 + 66, 40, 14, (120, 72, 20))
    c.line(x0 + 70, y0 + 80, x0 + 96, y0 + 104, (120, 72, 20), 5)
    c.fill_rect(x0 + 14, y0 + 100, 34, 6, (120, 72, 20))         # sound block


def pic_flame(c, x0, y0):
    c.fill_rect(x0, y0, 120, 120, (40, 40, 44))
    # buildings
    c.fill_rect(x0 + 8, y0 + 66, 30, 54, (90, 90, 96))
    c.fill_rect(x0 + 46, y0 + 78, 28, 42, (110, 110, 116))
    c.fill_rect(x0 + 82, y0 + 58, 30, 62, (90, 90, 96))
    for wy in (76, 92):
        for wx in (14, 26, 52, 64, 88, 100):
            c.fill_rect(x0 + wx, y0 + wy, 6, 6, (255, 214, 64))
    # flame
    c.fill_tri((x0 + 52, y0 + 14), (x0 + 68, y0 + 14),
               (x0 + 60, y0 + 52), (240, 120, 20))
    c.fill_circle(x0 + 60, y0 + 48, 14, (240, 120, 20))
    c.fill_circle(x0 + 60, y0 + 54, 8, (255, 214, 64))
    c.fill_rect(x0, y0 + 112, 120, 8, (70, 70, 76))


def pic_flags(c, x0, y0):
    c.fill_rect(x0, y0, 120, 120, (238, 238, 232))
    # USA flag
    fx = x0 + 8
    for i in range(7):
        c.fill_rect(fx, y0 + 20 + i * 6, 32, 6,
                    (178, 34, 52) if i % 2 == 0 else WHITE)
    c.fill_rect(fx, y0 + 20, 14, 18, (31, 78, 140))
    # Russia flag
    fx = x0 + 44
    c.fill_rect(fx, y0 + 20, 32, 14, WHITE)
    c.fill_rect(fx, y0 + 34, 32, 14, (31, 78, 200))
    c.fill_rect(fx, y0 + 48, 32, 14, (200, 30, 30))
    # Ukraine flag
    fx = x0 + 80
    c.fill_rect(fx, y0 + 20, 32, 21, (0, 91, 187))
    c.fill_rect(fx, y0 + 41, 32, 21, (255, 213, 0))
    # table + olive branch
    c.fill_rect(x0 + 8, y0 + 84, 104, 5, (120, 72, 20))
    c.line(x0 + 20, y0 + 89, x0 + 20, y0 + 108, (120, 72, 20), 4)
    c.line(x0 + 100, y0 + 89, x0 + 100, y0 + 108, (120, 72, 20), 4)
    c.ellipse(x0 + 60, y0 + 100, 22, 8, (46, 125, 50), 0, 2)


def pic_bank(c, x0, y0):
    c.fill_rect(x0, y0, 120, 120, (232, 236, 240))
    # pediment
    c.fill_tri((x0 + 10, y0 + 34), (x0 + 110, y0 + 34),
               (x0 + 60, y0 + 12), (60, 60, 66))
    c.fill_rect(x0 + 10, y0 + 34, 100, 6, (60, 60, 66))
    # columns
    for cx in (18, 42, 66, 90):
        c.fill_rect(x0 + cx, y0 + 44, 12, 52, (240, 240, 236))
        c.fill_rect(x0 + cx - 2, y0 + 42, 16, 4, (60, 60, 66))
        c.fill_rect(x0 + cx - 2, y0 + 94, 16, 4, (60, 60, 66))
    # steps
    c.fill_rect(x0 + 6, y0 + 100, 108, 6, (60, 60, 66))
    c.fill_rect(x0 + 2, y0 + 108, 116, 6, (60, 60, 66))
    # euro sign
    c.fill_circle(x0 + 60, y0 + 23, 7, GOLD)


def pic_atom(c, x0, y0):
    c.fill_rect(x0, y0, 120, 120, (232, 228, 222))
    # starburst
    for a in range(0, 360, 30):
        t = math.radians(a)
        c.line(x0 + 60, y0 + 60,
               x0 + 60 + int(46 * math.cos(t)),
               y0 + 60 + int(46 * math.sin(t)), (240, 120, 20), 3)
    # atom orbits
    c.ellipse(x0 + 60, y0 + 60, 34, 14, (40, 40, 44), 0, 2)
    c.ellipse(x0 + 60, y0 + 60, 34, 14, (40, 40, 44), 60, 2)
    c.ellipse(x0 + 60, y0 + 60, 34, 14, (40, 40, 44), 120, 2)
    c.fill_circle(x0 + 60, y0 + 60, 8, (178, 34, 34))


PICTOGRAMS = {
    "jet": pic_jet,
    "bars": pic_bars,
    "flame": pic_flame,
    "flags": pic_flags,
    "bank": pic_bank,
    "atom": pic_atom,
}

# --------------------------------------------------------------- stories
# headline: one line at scale 2. body: wrapped at scale 1 in the right column.
STORIES = [
    {
        "tag": "MIDDLE EAST",
        "pic": "jet",
        "headline": "F-16 DOWN NEAR HORMUZ",
        "body": "A US F-16 jet went down near the Strait of Hormuz. Its pilot was "
                "rescued by a US drone boat and is in good shape, Trump said.",
    },
    {
        "tag": "USA",
        "pic": "bars",
        "headline": "BOLTON JAILED 6 MONTHS",
        "body": "Ex-Trump adviser John Bolton got 6 months in prison for mishandling "
                "classified files. He must also pay a $2.25M fine.",
    },
    {
        "tag": "ASIA",
        "pic": "flame",
        "headline": "PAPUA UNREST: 64 DEAD",
        "body": "Riots across Indonesia's Papua region killed at least 64 people and "
                "displaced over 11,000 after an independence anniversary.",
    },
    {
        "tag": "EUROPE",
        "pic": "flags",
        "headline": "UKRAINE TALKS MOVE ON",
        "body": "Abu Dhabi peace talks ended with no breakthrough. US envoys now head "
                "to Moscow and Dublin as allies demand a date for talks.",
    },
    {
        "tag": "ECONOMY",
        "pic": "bank",
        "headline": "LAGARDE TO LEAD DAVOS",
        "body": "The World Economic Forum offered its chair to ECB chief Christine "
                "Lagarde. She steps down on 7 February and starts in late March.",
    },
    {
        "tag": "RUSSIA",
        "pic": "atom",
        "headline": "SAROV BLAST KILLS 5",
        "body": "An explosion at Russia's main nuclear weapons research centre in "
                "Sarov killed five employees, officials said.",
    },
]


def build():
    c = Canvas(W, H, NAVY)

    # ---- header
    c.fill_rect(0, 0, W, 168, NAVY)
    c.fill_rect(0, 160, W, 4, GOLD)
    c.text_centered(30, "SATURDAY 5 DECEMBER 2026", 4, WHITE)
    c.text_centered(104, "THE WORLD IN ONE IMAGE", 2, GOLD)

    # ---- six story panels: 2 columns x 3 rows
    px0, py0 = 14, 176
    pw, ph, gap = 492, 250, 12
    for i, s in enumerate(STORIES):
        x = px0 + (i % 2) * (pw + gap)
        y = py0 + (i // 2) * (ph + gap)
        c.fill_rect(x, y, pw, ph, CREAM)
        c.fill_rect(x, y, pw, 32, TAG_COLORS[i])
        c.text(x + 12, y + 12, s["tag"], 1, WHITE)
        # pictogram
        c.fill_rect(x + 14, y + 46, 120, 120, CREAM)
        PICTOGRAMS[s["pic"]](c, x + 14, y + 46)
        c.fill_rect(x + 14, y + 46, 120, 2, TAG_COLORS[i])
        # headline + body
        tx = x + 148
        c.text(tx, y + 48, s["headline"], 2, INK)
        c.fill_rect(tx, y + 70, 330, 2, GOLD)
        body_lines = c.wrap(s["body"], 54)
        for j, line in enumerate(body_lines[:9]):
            c.text(tx, y + 84 + j * 11, line, 1, INK)
        # story number
        c.text(x + pw - 24, y + 12, str(i + 1), 1, WHITE)

    # ---- footer
    c.fill_rect(0, 958, W, 66, NAVY)
    c.fill_rect(0, 958, W, 3, GOLD)
    c.text_centered(984, "MAKE.FUN | SATURDAY 5 DECEMBER 2026", 2, WHITE)
    return c


def write_png(c, path):
    raw = b"".join(b"\x00" + bytes(c.px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    comp = zlib.compress(raw, 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def verify_png(path):
    """Read the file back and check it is a whole, in-limits PNG."""
    with open(path, "rb") as f:
        data = f.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    assert len(data) <= 1048576, "over 1 MiB: %d bytes" % len(data)
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (W, H), "wrong dimensions: %dx%d" % (w, h)
    assert data[-12:] == struct.pack(">I", 0) + b"IEND" + struct.pack(
        ">I", zlib.crc32(b"IEND") & 0xFFFFFFFF), "missing IEND"
    return len(data)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    canvas = build()
    size = write_png(canvas, path)
    checked = verify_png(path)
    assert checked == size, "read-back size mismatch"
    print("WROTE %s %d bytes (verified: PNG %dx%d, under 1 MiB)"
          % (path, size, W, H))


if __name__ == "__main__":
    main()
