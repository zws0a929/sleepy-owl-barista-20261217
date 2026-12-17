"""Brewed to Perfection: a sleepy owl barista's first latte art.

A single 1024x1024 picture, standard library only.  In a cosy
morning cafe a tiny owl in an apron -- one eye half-shut, feathers
ruffled, a paper hat sliding sideways -- pours steamed milk from a
steel pitcher into a big ceramic mug.  The latte art was meant to
be a heart; it has come out hilariously crooked, one lobe huge and
the other a shrug, tilted like it is falling asleep too.  A FIRST
DAY sign hangs behind the counter.

Drawn with a small scanline rasteriser (spans, ellipses, polygons,
strokes, a 5x7 bitmap font) and a hand-rolled PNG encoder.
"""

import math
import os
import struct
import zlib

S = 1024
WALL = (243, 222, 190)
WALL_LOW = (232, 199, 156)
WOOD = (146, 94, 56)
WOOD_DARK = (110, 68, 40)
COUNTER = (96, 60, 38)
COUNTER_TOP = (176, 120, 74)
TEAL = (52, 128, 126)
TEAL_DARK = (38, 98, 100)
CREAM = (250, 240, 220)
OWL = (146, 98, 62)
OWL_DARK = (110, 70, 42)
OWL_LIGHT = (214, 172, 122)
BELLY = (240, 218, 178)
APRON = (250, 246, 236)
APRON_TRIM = (196, 72, 60)
BEAK = (238, 150, 44)
INK = (44, 32, 26)
WHITE = (255, 255, 255)
STEEL = (198, 206, 214)
STEEL_DARK = (132, 144, 156)
COFFEE = (96, 54, 32)
MILK = (252, 246, 232)
MUG = (196, 72, 60)
MUG_DARK = (156, 52, 44)
SUN = (250, 196, 80)
SKY = (178, 220, 232)
LEAF = (84, 150, 84)

# Glyphs as seven rows of five bits, top row first.
FONT = {
    "A": (14, 17, 17, 31, 17, 17, 17),
    "C": (14, 17, 16, 16, 16, 17, 14),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "I": (14, 4, 4, 4, 4, 4, 14),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    " ": (0, 0, 0, 0, 0, 0, 0),
}


class Scene:
    def __init__(self):
        self.pixels = bytearray(bytes(WALL) * S * S)

    def run(self, y, x0, x1, colour):
        if 0 <= y < S:
            x0 = max(0, x0)
            x1 = min(S - 1, x1)
            if x1 >= x0:
                at = (y * S + x0) * 3
                self.pixels[at:at + (x1 - x0 + 1) * 3] = \
                    bytes(colour) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, colour):
        for y in range(y0, y1 + 1):
            self.run(y, x0, x1, colour)

    def ellipse(self, cx, cy, rx, ry, colour):
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            if t >= 0:
                dx = int(rx * math.sqrt(t))
                self.run(cy + dy, cx - dx, cx + dx, colour)

    def disc(self, cx, cy, r, colour):
        self.ellipse(cx, cy, r, r, colour)

    def rrect(self, x0, y0, x1, y1, r, colour):
        self.rect(x0 + r, y0, x1 - r, y1, colour)
        self.rect(x0, y0 + r, x1, y1 - r, colour)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.disc(cx, cy, r, colour)

    def poly(self, points, colour):
        for y in range(min(p[1] for p in points),
                       max(p[1] for p in points) + 1):
            nodes = []
            for i, (xa, ya) in enumerate(points):
                xb, yb = points[(i + 1) % len(points)]
                if ya != yb and (ya <= y < yb or yb <= y < ya):
                    nodes.append(xa + (y - ya) * (xb - xa) / (yb - ya))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.run(y, int(nodes[i]), int(nodes[i + 1]), colour)

    def stroke(self, x0, y0, x1, y1, width, colour):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            self.disc(x0 + (x1 - x0) * i // steps,
                      y0 + (y1 - y0) * i // steps, width // 2, colour)

    def curve(self, points, width, colour):
        for a, b in zip(points, points[1:]):
            self.stroke(a[0], a[1], b[0], b[1], width, colour)

    def label(self, cx, y, text, scale, colour):
        width = len(text) * 6 * scale - scale
        x = cx - width // 2
        for ch in text:
            for gy, bits in enumerate(FONT[ch]):
                for gx in range(5):
                    if bits & (16 >> gx):
                        self.rect(x + gx * scale, y + gy * scale,
                                  x + gx * scale + scale - 1,
                                  y + gy * scale + scale - 1, colour)
            x += 6 * scale


def paint(g):
    # Cafe wall, wainscot, and a round morning window.
    g.rect(0, 560, S - 1, 760, WALL_LOW)
    g.disc(196, 216, 142, WOOD)
    g.disc(196, 216, 124, SKY)
    g.disc(150, 168, 42, SUN)
    g.ellipse(248, 286, 66, 30, LEAF)
    g.ellipse(150, 300, 58, 24, (104, 168, 96))
    g.rect(188, 92, 204, 340, WOOD)
    g.rect(72, 208, 320, 224, WOOD)
    # Hanging sign and a shelf of jars.
    g.stroke(700, 0, 700, 92, 8, WOOD_DARK)
    g.stroke(900, 0, 900, 92, 8, WOOD_DARK)
    g.rrect(624, 92, 976, 216, 24, TEAL)
    g.rrect(640, 108, 960, 200, 18, TEAL_DARK)
    g.label(800, 132, "FIRST DAY", 5, CREAM)
    g.rect(596, 330, 976, 348, WOOD)
    for x, colour in ((632, MUG), (712, TEAL), (792, SUN), (872, OWL_LIGHT)):
        g.rrect(x, 262, x + 56, 330, 10, colour)
        g.rect(x + 8, 246, x + 48, 264, WOOD_DARK)
    # Bunting across the top.
    g.curve([(0, 40), (180, 96), (380, 70), (560, 110), (760, 66),
             (1024, 96)], 5, WOOD_DARK)
    for x, y, colour in ((110, 74, MUG), (280, 82, SUN), (470, 88, TEAL),
                         (650, 88, MUG), (830, 76, SUN), (960, 88, TEAL)):
        g.poly([(x - 30, y), (x + 30, y), (x, y + 58)], colour)

    # Counter the owl stands behind, its top catching the light.
    g.rect(0, 760, S - 1, S - 1, COUNTER)
    g.rect(0, 736, S - 1, 776, COUNTER_TOP)
    for x in range(60, S, 150):
        g.rect(x, 800, x + 8, S - 1, WOOD_DARK)

    # The owl: ruffled ear tufts, round body, cream belly.
    g.poly([(268, 330), (300, 210), (368, 300)], OWL_DARK)
    g.poly([(492, 300), (548, 196), (566, 332)], OWL_DARK)
    g.poly([(330, 268), (372, 176), (404, 262)], OWL)
    g.ellipse(420, 540, 196, 252, OWL)
    g.ellipse(420, 606, 138, 182, BELLY)
    # Belly scallops.
    for row, y in enumerate((560, 624, 688)):
        for x in (352, 420, 488):
            g.ellipse(x + (16 if row % 2 else -16), y, 30, 16, OWL_LIGHT)
    # Apron with straps, trim and a pocket holding a spoon.
    g.poly([(316, 520), (524, 520), (552, 796), (288, 796)], APRON)
    g.poly([(316, 520), (524, 520), (532, 576), (308, 576)], APRON_TRIM)
    g.stroke(330, 524, 316, 470, 16, APRON)
    g.stroke(510, 524, 524, 470, 16, APRON)
    g.rrect(372, 664, 468, 756, 14, (238, 230, 212))
    g.stroke(448, 664, 472, 606, 10, STEEL_DARK)
    g.ellipse(476, 596, 16, 22, STEEL)
    # Face: one eye wide with effort, one half-shut with sleep.
    g.ellipse(356, 392, 62, 68, CREAM)
    g.ellipse(484, 392, 62, 68, CREAM)
    g.disc(368, 404, 26, INK)
    g.disc(378, 394, 9, WHITE)
    g.ellipse(484, 410, 30, 13, INK)
    g.rect(448, 372, 520, 404, CREAM)
    g.stroke(448, 404, 520, 404, 9, INK)
    g.stroke(300, 322, 402, 306, 13, OWL_DARK)
    g.stroke(452, 316, 536, 330, 13, OWL_DARK)
    g.poly([(420, 438), (392, 462), (448, 462)], BEAK)
    g.ellipse(316, 462, 30, 18, (240, 168, 140))
    g.ellipse(524, 462, 30, 18, (240, 168, 140))
    # Paper hat sliding sideways, and a stray feather.
    g.poly([(330, 262), (470, 214), (516, 288), (376, 322)], WHITE)
    g.poly([(330, 262), (470, 214), (486, 248), (352, 292)], (232, 226, 212))
    g.ellipse(586, 330, 16, 44, OWL_LIGHT)
    # Left wing braced on the counter; right wing lifts the pitcher.
    g.ellipse(252, 620, 58, 140, OWL_DARK)
    g.stroke(540, 560, 676, 470, 76, OWL_DARK)
    g.disc(684, 464, 42, OWL)

    # Steel milk pitcher, tilted, pouring a thin white stream.
    g.poly([(660, 400), (800, 356), (846, 470), (724, 540), (652, 496)], STEEL)
    g.poly([(660, 400), (800, 356), (818, 404), (686, 452)], STEEL_DARK)
    g.poly([(800, 356), (872, 396), (818, 404)], STEEL)
    g.curve([(724, 540), (660, 560), (640, 470)], 16, STEEL_DARK)
    g.curve([(862, 402), (846, 500), (820, 586)], 13, MILK)
    g.disc(852, 452, 10, MILK)
    g.disc(838, 540, 8, MILK)

    # The mug, huge and red, on a saucer; coffee surface on top.
    g.ellipse(820, 934, 196, 34, CREAM)
    g.ellipse(820, 928, 160, 26, (226, 212, 186))
    g.poly([(648, 640), (972, 640), (936, 918), (684, 918)], MUG)
    g.poly([(648, 640), (724, 640), (706, 918), (684, 918)], MUG_DARK)
    g.curve([(964, 690), (1020, 730), (1004, 830), (944, 862)], 34, MUG_DARK)
    g.ellipse(810, 642, 164, 52, CREAM)
    g.ellipse(810, 642, 146, 44, COFFEE)
    # The crooked heart: one proud lobe, one apologetic, all tilted.
    g.disc(762, 626, 40, MILK)
    g.disc(842, 614, 24, MILK)
    g.poly([(726, 640), (866, 622), (788, 694)], MILK)
    g.disc(884, 648, 11, MILK)
    g.disc(728, 660, 8, MILK)
    # Steam curls, and sleepy Z's drifting from the half-shut eye.
    g.curve([(724, 584), (706, 552), (712, 522), (732, 496)], 9, WHITE)
    g.curve([(884, 584), (900, 552), (894, 522), (876, 496)], 9, WHITE)
    for x, y, s in ((566, 286, 4), (596, 232, 5)):
        g.stroke(x, y, x + 6 * s, y, s, TEAL_DARK)
        g.stroke(x + 6 * s, y, x, y + 7 * s, s, TEAL_DARK)
        g.stroke(x, y + 7 * s, x + 6 * s, y + 7 * s, s, TEAL_DARK)
    # Scattered beans on the counter.
    for x, y in ((120, 820), (196, 862), (96, 902), (560, 856), (620, 904)):
        g.ellipse(x, y, 26, 17, COFFEE)
        g.stroke(x - 18, y - 8, x + 18, y + 8, 6, WOOD_DARK)


def encode(g):
    raw = bytearray()
    for y in range(S):
        raw.append(0)
        raw += g.pixels[y * S * 3:(y + 1) * S * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR", struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 6)) +
            chunk(b"IEND", b""))


def main():
    scene = Scene()
    paint(scene)
    os.makedirs("/output", exist_ok=True)
    fd = os.open("/output/entry.png", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    with os.fdopen(fd, "wb") as fh:
        fh.write(encode(scene))


if __name__ == "__main__":
    main()
