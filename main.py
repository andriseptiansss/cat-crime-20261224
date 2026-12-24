#!/usr/bin/env python3
"""Proud, muddy, innocent.

A wordless comic panel: a flower pot lies toppled in spilled soil on
the left, a trail of muddy paw prints crosses the floor, and on the
right the cat sits with chin high and chest out, radiating innocence.
Standard library only -- shapes rasterised at 2x and box-downscaled,
PNG encoded by hand with zlib and struct.
"""

import math
import os
import random
import struct
import zlib

OUT = 1024
SCALE = 2
DIM = OUT * SCALE


def _mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Painter:
    """Tiny scanline rasteriser over an RGB bytearray."""

    def __init__(self, dim, colour):
        self.dim = dim
        self.buf = bytearray(bytes(colour) * dim * dim)

    def _row(self, y, xa, xb, colour):
        if 0 <= y < self.dim:
            xa = max(0, int(xa))
            xb = min(self.dim - 1, int(xb))
            if xb >= xa:
                at = (y * self.dim + xa) * 3
                self.buf[at:at + (xb - xa + 1) * 3] = bytes(colour) * (xb - xa + 1)

    def box(self, x, y, w, h, colour):
        for yy in range(int(y), int(y + h)):
            self._row(yy, x, x + w - 1, colour)

    def disc(self, cx, cy, rx, ry, colour):
        top = int(cy - ry)
        for yy in range(top, int(cy + ry) + 1):
            frac = (yy - cy) / ry
            if -1.0 <= frac <= 1.0:
                half = rx * math.sqrt(1.0 - frac * frac)
                self._row(yy, cx - half, cx + half, colour)

    def ball(self, cx, cy, r, colour):
        self.disc(cx, cy, r, r, colour)

    def shape(self, points, colour):
        lo = int(min(p[1] for p in points))
        hi = int(max(p[1] for p in points))
        count = len(points)
        for yy in range(lo, hi + 1):
            hits = []
            for i in range(count):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % count]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    hits.append(x0 + (yy - y0) / (y1 - y0) * (x1 - x0))
            hits.sort()
            for i in range(0, len(hits) - 1, 2):
                self._row(yy, hits[i], hits[i + 1], colour)

    def stroke(self, x0, y0, x1, y1, width, colour):
        length = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(length / max(1.0, width * 0.22)))
        for i in range(steps + 1):
            t = i / steps
            self.ball(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, colour)

    def curve(self, points, width, colour):
        for i in range(len(points) - 1):
            self.stroke(points[i][0], points[i][1],
                        points[i + 1][0], points[i + 1][1], width, colour)

    def shrink(self):
        """Box-downscale the 2x buffer to the final 1024x1024."""
        result = bytearray(OUT * OUT * 3)
        src, stride = self.buf, self.dim * 3
        for y in range(OUT):
            upper = 2 * y * stride
            lower = upper + stride
            dest = y * OUT * 3
            for x in range(OUT):
                a = upper + 6 * x
                b = lower + 6 * x
                d = dest + 3 * x
                result[d] = (src[a] + src[a + 3] + src[b] + src[b + 3]) >> 2
                result[d + 1] = (src[a + 1] + src[a + 4] + src[b + 1] + src[b + 4]) >> 2
                result[d + 2] = (src[a + 2] + src[a + 5] + src[b + 2] + src[b + 5]) >> 2
        return result


def u(v):
    return v * SCALE


# palette: sage wall, terracotta floor, grey cat, clay pot
WALL_A = (214, 228, 205)
WALL_B = (188, 210, 182)
TILE = (198, 132, 96)
TILE_LINE = (172, 106, 74)
GREY = (128, 138, 152)
GREY_DARK = (98, 108, 124)
GREY_PALE = (226, 231, 236)
CLAY = (190, 96, 62)
CLAY_DARK = (156, 72, 44)
SOIL = (92, 62, 40)
SOIL_DARK = (66, 42, 26)
LEAF = (74, 148, 84)
LEAF_DARK = (52, 116, 64)
INK = (40, 42, 52)
WHITE = (255, 255, 252)
NOSE = (232, 128, 138)


def paw_print(p, cx, cy, size, angle, colour):
    """One muddy print: main pad plus four toe beans, rotated a touch."""
    ca, sa = math.cos(angle), math.sin(angle)
    p.disc(u(cx), u(cy), u(size), u(size * 0.78), colour)
    for dx, dy in [(-1.15, -0.85), (-0.4, -1.2), (0.4, -1.2), (1.15, -0.85)]:
        ox = (dx * ca - dy * sa) * size
        oy = (dx * sa + dy * ca) * size
        p.disc(u(cx + ox), u(cy + oy), u(size * 0.42), u(size * 0.52), colour)


def leaf(p, x, y, length, angle, colour):
    tip_x = x + length * math.cos(angle)
    tip_y = y + length * math.sin(angle)
    mid_x = x + length * 0.5 * math.cos(angle)
    mid_y = y + length * 0.5 * math.sin(angle)
    spread = length * 0.30
    perp = angle + math.pi / 2
    p.shape([(u(x), u(y)),
             (u(mid_x + spread * math.cos(perp)), u(mid_y + spread * math.sin(perp))),
             (u(tip_x), u(tip_y)),
             (u(mid_x - spread * math.cos(perp)), u(mid_y - spread * math.sin(perp)))],
            colour)
    p.stroke(u(x), u(y), u(tip_x), u(tip_y), u(4), LEAF_DARK)


def render():
    rng = random.Random(20261224)
    p = Painter(DIM, WALL_A)

    # sage wall, gentle gradient, then the tiled floor
    floor_y = 640
    for y in range(u(floor_y)):
        p.box(0, y, DIM, 1, _mix(WALL_A, WALL_B, y / u(floor_y)))
    p.box(0, u(floor_y - 16), DIM, u(16), (172, 194, 166))
    p.box(0, u(floor_y), DIM, DIM - u(floor_y), TILE)
    for ty in range(floor_y + 64, OUT, 72):
        p.box(0, u(ty), DIM, u(4), TILE_LINE)
    for row, ty in enumerate(range(floor_y, OUT, 72)):
        offset = 90 if row % 2 else 0
        for tx in range(offset, OUT, 180):
            p.box(u(tx), u(ty), u(4), u(72), TILE_LINE)

    # arched window letting in a slab of daylight
    p.disc(u(512), u(268), u(150), u(150), (146, 116, 84))
    p.box(u(362), u(268), u(300), u(240), (146, 116, 84))
    p.disc(u(512), u(268), u(132), u(132), (206, 232, 238))
    p.box(u(380), u(268), u(264), u(222), (206, 232, 238))
    p.ball(u(574), u(206), u(40), (252, 224, 140))  # sun
    p.disc(u(452), u(300), u(64), u(26), WHITE)     # cloud
    p.disc(u(500), u(282), u(48), u(30), WHITE)
    p.box(u(504), u(140), u(16), u(350), (146, 116, 84))
    p.box(u(380), u(300), u(264), u(14), (146, 116, 84))
    p.box(u(348), u(500), u(328), u(20), (164, 132, 96))  # sill

    # ground shadows
    p.disc(u(268), u(892), u(230), u(40), (176, 110, 78))
    p.disc(u(742), u(900), u(216), u(42), (176, 110, 78))

    # ---- spilled soil fanning out of the pot ----
    p.disc(u(330), u(876), u(196), u(48), SOIL)
    p.disc(u(210), u(902), u(132), u(34), SOIL)
    p.disc(u(452), u(900), u(104), u(28), SOIL)
    p.disc(u(320), u(858), u(118), u(30), (110, 76, 50))
    for _ in range(90):  # gritty speckles, fixed seed = same every run
        gx = rng.gauss(330, 150)
        gy = rng.gauss(884, 26)
        if 60 < gx < 620 and 812 < gy < 952:
            p.ball(u(gx), u(gy), u(rng.uniform(2.5, 6)),
                   SOIL_DARK if rng.random() < 0.6 else (134, 96, 62))
    # a few escaped pebbles
    for px, py, pr in [(540, 930, 10), (128, 940, 12), (486, 862, 8)]:
        p.disc(u(px), u(py), u(pr), u(pr * 0.7), (150, 138, 126))

    # ---- the toppled clay pot, mouth spilling toward the cat ----
    p.shape([(u(168), u(726)), (u(352), u(700)), (u(372), u(832)),
             (u(196), u(858))], CLAY)
    p.shape([(u(186), u(822)), (u(366), u(798)), (u(372), u(832)),
             (u(196), u(858))], CLAY_DARK)  # shaded underside
    p.shape([(u(300), u(706)), (u(330), u(702)), (u(346), u(838)),
             (u(316), u(842))], (214, 132, 92))  # sunlit band
    p.disc(u(182), u(792), u(34), u(68), CLAY_DARK)   # pot base
    p.disc(u(180), u(792), u(22), u(52), CLAY)
    p.disc(u(360), u(766), u(40), u(70), CLAY_DARK)   # rim
    p.disc(u(362), u(766), u(30), u(58), SOIL_DARK)   # soil still inside
    p.disc(u(358), u(742), u(18), u(30), SOIL)
    # hairline crack zig-zagging down the clay
    p.curve([(u(258), u(718)), (u(244), u(756)), (u(268), u(788)),
             (u(250), u(826))], u(5), CLAY_DARK)

    # ---- the plant, leaning out of the wreck at a drunken angle ----
    stem = [(372, 748), (430, 692), (478, 626), (500, 556)]
    p.curve([(u(x), u(y)) for x, y in stem], u(13), LEAF_DARK)
    leaf(p, 500, 556, 118, -1.15, LEAF)
    leaf(p, 496, 566, 104, -0.35, LEAF)
    leaf(p, 482, 620, 108, -2.05, LEAF)
    leaf(p, 452, 668, 96, -0.15, (88, 164, 96))
    leaf(p, 420, 700, 84, -2.5, (88, 164, 96))
    # one brave little flower still holding on
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        p.ball(u(512 + 26 * math.cos(a)), u(528 + 26 * math.sin(a)), u(20),
               (244, 160, 180))
    p.ball(u(512), u(528), u(15), (250, 206, 92))
    # a fallen leaf on the tiles
    leaf(p, 150, 918, 76, 0.25, LEAF_DARK)

    # ---- muddy paw prints: the evidence trail, pot to cat ----
    trail = [(438, 948, 19, 0.5), (512, 912, 19, 0.35), (572, 952, 20, 0.55),
             (634, 918, 20, 0.3)]
    for cx, cy, size, ang in trail:
        paw_print(p, cx, cy, size, ang, SOIL_DARK)

    # ---- the cat: seated tall at right, chin up, chest out ----
    # tail wrapped neatly around the front, muddy tip
    p.curve([(u(862), u(852)), (u(880), u(896)), (u(806), u(922)),
             (u(706), u(922))], u(46), GREY)
    p.ball(u(700), u(920), u(24), GREY_DARK)
    p.ball(u(692), u(926), u(15), SOIL)  # mud on the tail tip

    # haunches + upright torso
    p.disc(u(646), u(806), u(96), u(96), GREY)
    p.disc(u(842), u(806), u(96), u(96), GREY)
    p.disc(u(744), u(712), u(148), u(196), GREY)
    p.disc(u(744), u(738), u(84), u(138), GREY_PALE)  # proud pale chest
    # tabby stripes on the flanks
    for sx, sy, ex in [(622, 636, 664), (612, 706, 656),
                       (866, 636, 824), (876, 706, 832)]:
        p.stroke(u(sx), u(sy), u(ex), u(sy + 22), u(15), GREY_DARK)

    # hind paws, both suspiciously muddy
    p.disc(u(640), u(898), u(58), u(26), GREY)
    p.disc(u(852), u(898), u(58), u(26), GREY)
    p.disc(u(622), u(904), u(34), u(17), SOIL)
    p.disc(u(868), u(904), u(34), u(17), SOIL)
    # front legs planted straight, like a statue of innocence
    p.stroke(u(700), u(768), u(694), u(888), u(50), GREY)
    p.stroke(u(788), u(768), u(794), u(888), u(50), GREY)
    p.disc(u(694), u(894), u(38), u(21), GREY)
    p.disc(u(794), u(894), u(38), u(21), GREY)
    p.disc(u(686), u(902), u(20), u(10), SOIL)  # muddy toes
    p.disc(u(802), u(902), u(20), u(10), SOIL)

    # ears, tall and unbothered
    p.shape([(u(640), u(386)), (u(656), u(252)), (u(738), u(336))], GREY)
    p.shape([(u(848), u(386)), (u(832), u(252)), (u(750), u(336))], GREY)
    p.shape([(u(664), u(360)), (u(674), u(292)), (u(720), u(338))], NOSE)
    p.shape([(u(824), u(360)), (u(814), u(292)), (u(768), u(338))], NOSE)

    # head held high
    p.ball(u(744), u(446), u(146), GREY)
    p.disc(u(744), u(508), u(96), u(74), GREY_PALE)  # muzzle
    for sx in (706, 744, 782):  # forehead stripes
        p.stroke(u(sx), u(312), u(sx), u(350), u(13), GREY_DARK)
    for sx, sy, ex in [(612, 462, 650), (618, 504, 654),
                       (876, 462, 838), (870, 504, 834)]:
        p.stroke(u(sx), u(sy), u(ex), u(sy + 8), u(11), GREY_DARK)
    # a smudge of soil on one cheek -- the only confession
    p.disc(u(656), u(540), u(17), u(10), SOIL)
    p.ball(u(640), u(528), u(6), SOIL)
    p.ball(u(674), u(552), u(5), SOIL_DARK)

    # eyes gazing up and away, pure as snow
    for ex in (690, 798):
        p.disc(u(ex), u(440), u(37), u(45), WHITE)
        p.disc(u(ex + 12), u(426), u(22), u(30), (70, 150, 170))
        p.disc(u(ex + 14), u(424), u(11), u(20), INK)
        p.ball(u(ex + 8), u(412), u(8), WHITE)
        p.ball(u(ex + 20), u(442), u(4), WHITE)
    # serene, slightly smug closed-mouth smile
    p.shape([(u(728), u(504)), (u(760), u(504)), (u(744), u(521))], NOSE)
    pts = [(744 + 30 * math.cos(a), 528 + 16 * math.sin(a))
           for a in [i * math.pi / 24 for i in range(25)]]
    p.curve([(u(x), u(y)) for x, y in pts], u(6), INK)
    # whiskers, immaculate
    for wy, tilt in [(492, -12), (514, 0), (536, 12)]:
        p.stroke(u(692), u(wy), u(596), u(wy + tilt), u(5), WHITE)
        p.stroke(u(796), u(wy), u(892), u(wy + tilt), u(5), WHITE)

    return p.shrink()


def png_bytes(rgb):
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)

    scanlines = bytearray()
    stride = OUT * 3
    for y in range(OUT):
        scanlines.append(0)
        scanlines += rgb[y * stride:(y + 1) * stride]
    header = struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(scanlines), 9))
            + chunk(b"IEND", b""))


def main():
    data = png_bytes(render())
    try:
        os.makedirs("/output", exist_ok=True)
        target = "/output/entry.png"
        with open(target, "wb") as fh:
            fh.write(data)
    except OSError:
        target = os.path.join(os.getcwd(), "entry.png")
        with open(target, "wb") as fh:
            fh.write(data)
    print("wrote %s (%d bytes)" % (target, len(data)))


if __name__ == "__main__":
    main()
