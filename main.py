"""Cat crime scene: wordless comedy.

Standard library only: the scene is drawn into a pixel buffer with
small shape helpers (rectangles, ellipses, polygons, thick lines) and
written out as a PNG with zlib + struct, so it runs in any bare
Python 3 sandbox with nothing to install. No text anywhere.
"""

import math
import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self, color):
        self.px = bytearray(bytes(color) * W * H)

    def rect(self, x0, y0, x1, y1, color):
        x0, x1 = max(0, x0), min(W, x1)
        if x1 <= x0:
            return
        row = bytes(color) * (x1 - x0)
        for y in range(max(0, y0), min(H, y1)):
            i = (y * W + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(int(cx - dx), y, int(cx + dx) + 1, y + 1, color)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                self.rect(int(a), y, int(b) + 1, y + 1, color)

    def line(self, x1, y1, x2, y2, width, color):
        steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
        for s in range(steps + 1):
            x = x1 + (x2 - x1) * s / steps
            y = y1 + (y2 - y1) * s / steps
            self.ellipse(x, y, width / 2, width / 2, color)

    def save_png(self, path):
        raw = b"".join(
            b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3])
            for y in range(H))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        with open(path, "wb") as fh:
            fh.write(png)


# Palette
WALL = (233, 226, 214)
FLOOR = (196, 164, 128)
FLOOR_DARK = (170, 138, 104)
BLACK = (38, 36, 42)
WHITE = (255, 252, 246)
PINK = (240, 150, 158)
GREEN_EYE = (62, 160, 92)
TERRA = (192, 96, 58)
TERRA_DARK = (158, 72, 40)
SOIL = (84, 58, 38)
SOIL_DARK = (62, 42, 26)
LEAF = (74, 158, 84)
LEAF_DARK = (50, 124, 62)
YELLOW = (250, 205, 40)
INK = (30, 28, 34)


def draw_cat(c):
    # Tail sweeping right, white tip, soil on the end.
    c.line(520, 845, 655, 878, 58, BLACK)
    c.line(655, 878, 700, 822, 54, BLACK)
    c.line(700, 822, 694, 772, 50, WHITE)
    c.ellipse(696, 784, 19, 15, SOIL)
    # Body: proud upright tuxedo.
    c.ellipse(395, 695, 205, 235, BLACK)
    c.ellipse(395, 725, 118, 175, WHITE)          # shirt front
    c.ellipse(238, 855, 100, 78, BLACK)           # haunches
    c.ellipse(552, 855, 100, 78, BLACK)
    c.rect(322, 715, 375, 900, BLACK)             # front legs
    c.rect(418, 715, 471, 900, BLACK)
    c.ellipse(348, 902, 50, 29, WHITE)            # socks
    c.ellipse(444, 902, 50, 29, WHITE)
    c.ellipse(360, 895, 18, 10, SOIL)             # soil on one sock
    for x in (330, 348, 366, 426, 444, 462):
        c.line(x, 888, x, 912, 5, (190, 185, 180))
    # One paw raised, presenting the scene.
    c.line(540, 635, 648, 528, 56, BLACK)
    c.ellipse(662, 510, 45, 41, WHITE)
    c.ellipse(648, 522, 16, 11, SOIL)
    for x in (640, 662, 684):
        c.line(x, 484, x, 510, 5, (190, 185, 180))
    # Head.
    c.polygon([(278, 322), (262, 158), (392, 248)], BLACK)   # ears
    c.polygon([(512, 322), (528, 158), (398, 248)], BLACK)
    c.polygon([(296, 292), (286, 198), (368, 256)], PINK)
    c.polygon([(494, 292), (504, 198), (422, 256)], PINK)
    c.ellipse(395, 390, 178, 156, BLACK)
    c.ellipse(395, 462, 102, 76, WHITE)           # muzzle
    c.polygon([(395, 240), (352, 330), (438, 330)], WHITE)   # blaze
    # Big innocent green eyes, looking straight at the viewer.
    for cx in (328, 462):
        c.ellipse(cx, 382, 44, 50, WHITE)
        c.ellipse(cx, 388, 27, 38, GREEN_EYE)
        c.ellipse(cx, 388, 13, 30, INK)
        c.ellipse(cx - 10, 368, 8, 11, WHITE)
    c.polygon([(378, 446), (412, 446), (395, 466)], PINK)    # nose
    c.line(395, 466, 395, 480, 6, INK)
    c.line(395, 480, 374, 488, 6, INK)
    c.line(395, 480, 416, 488, 6, INK)
    c.ellipse(478, 452, 17, 12, SOIL)             # soil on cheek
    for dy in (-14, 0, 14):                       # whiskers
        c.line(282, 452 + dy, 182, 442 + dy * 2, 5, WHITE)
        c.line(508, 452 + dy, 608, 442 + dy * 2, 5, WHITE)
    # A leaf stuck on his head like a hat.
    c.polygon([(395, 238), (470, 168), (520, 190), (462, 258)], LEAF)
    c.line(405, 232, 505, 188, 6, LEAF_DARK)


def draw_pot_and_soil(c):
    # Soil spill spreading left toward the cat.
    c.ellipse(790, 905, 215, 48, SOIL)
    c.ellipse(640, 928, 130, 32, SOIL)
    c.ellipse(905, 878, 95, 30, SOIL_DARK)
    for x, y, r in ((585, 892, 14), (548, 922, 9), (950, 920, 12),
                    (705, 955, 9), (845, 950, 11), (765, 868, 10)):
        c.ellipse(x, y, r, r * 0.6, SOIL_DARK)
    # Uprooted plant lying right of the pot, roots showing.
    c.line(905, 845, 965, 760, 16, LEAF_DARK)
    for x, y, rx, ry in ((975, 735, 52, 26), (925, 705, 44, 24),
                         (985, 790, 46, 24), (940, 770, 40, 22)):
        c.ellipse(x, y, rx, ry, LEAF)
    for dx in (-26, -8, 12, 30):                  # roots
        c.line(900, 850, 900 + dx, 895, 6, (214, 196, 160))
    # Terracotta pot on its side, mouth toward the spill.
    c.polygon([(700, 700), (862, 738), (845, 878), (685, 842)], TERRA)
    c.polygon([(700, 700), (862, 738), (855, 782), (695, 746)], TERRA_DARK)
    c.ellipse(698, 772, 36, 74, WHITE)            # rim highlight
    c.ellipse(698, 772, 28, 64, TERRA_DARK)       # open mouth
    c.ellipse(696, 772, 18, 50, SOIL)             # soil inside
    # Crack down the pot body.
    c.line(790, 742, 772, 792, 6, SOIL_DARK)
    c.line(772, 792, 798, 838, 6, SOIL_DARK)
    c.line(772, 792, 742, 818, 5, SOIL_DARK)
    # Broken shards and the upturned saucer.
    c.polygon([(620, 862), (672, 848), (660, 882)], TERRA)
    c.polygon([(905, 905), (955, 892), (945, 922)], TERRA_DARK)
    c.ellipse(575, 878, 62, 17, TERRA)
    c.ellipse(575, 872, 46, 12, TERRA_DARK)


def draw_evidence(c):
    # Muddy paw prints leading away from the pot.
    for x, y in ((600, 955), (505, 975), (415, 958), (322, 980)):
        c.ellipse(x, y, 20, 15, SOIL_DARK)
        for dx in (-20, -7, 7, 20):
            c.ellipse(x + dx, y - 22, 7, 9, SOIL_DARK)
    # Three blank yellow evidence tents.
    for x, y, s in ((668, 952, 1.0), (878, 958, 0.85), (150, 928, 0.75)):
        w, h = int(52 * s), int(62 * s)
        c.polygon([(x - w, y), (x, y - h), (x + w, y)], YELLOW)
        c.polygon([(x, y - h), (x + w, y), (x + int(w * 0.45), y)],
                  (222, 176, 28))
    # Yellow-and-black tape across the front corner.
    c.polygon([(0, 985), (430, 1024), (0, 1024)], YELLOW)
    for i in range(7):
        x = i * 62
        c.polygon([(x, 985 + i * 6), (x + 30, 988 + i * 6),
                   (x + 8, 1024), (x - 22, 1024)], INK)


def main():
    c = Canvas(WALL)
    # Crooked painting on the wall.
    c.polygon([(70, 96), (318, 62), (340, 292), (92, 326)], (110, 78, 48))
    c.polygon([(94, 116), (300, 88), (318, 274), (114, 302)],
              (176, 205, 228))
    c.ellipse(205, 168, 40, 40, (250, 205, 80))
    c.polygon([(114, 302), (200, 212), (272, 292), (318, 274)],
              (116, 176, 108))
    # Floor.
    c.rect(0, 862, W, H, FLOOR)
    c.rect(0, 862, W, 880, FLOOR_DARK)
    for y in (912, 962):
        c.line(0, y, W, y, 4, FLOOR_DARK)
    c.ellipse(405, 922, 275, 40, (178, 146, 110))  # shadow
    draw_pot_and_soil(c)
    draw_cat(c)
    draw_evidence(c)
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    c.save_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
