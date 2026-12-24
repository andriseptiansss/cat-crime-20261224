import math
import os

S = 2  # draw at 2048, shrink to the 1024 gate size


def draw():
    from PIL import Image, ImageDraw, ImageFilter

    W = 1024 * S
    img = Image.new("RGB", (W, W), (238, 228, 204))
    d = ImageDraw.Draw(img, "RGBA")

    def sc(v):
        return v * S

    def box(x0, y0, x1, y1):
        return [sc(x0), sc(y0), sc(x1), sc(y1)]

    def ell(x0, y0, x1, y1, **kw):
        d.ellipse(box(x0, y0, x1, y1), **kw)

    def circ(cx, cy, r, **kw):
        ell(cx - r, cy - r, cx + r, cy + r, **kw)

    def line(pts, fill, w):
        d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=sc(w), joint="curve")

    def poly(pts, **kw):
        d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)

    def arc(bb, a0, a1, fill, w):
        d.arc(box(*bb), a0, a1, fill=fill, width=sc(w))

    # ---- wall: pale sage, sun patch from a window off-frame left ----
    for y in range(700):
        t = y / 700
        d.line([(0, sc(y)), (W, sc(y))],
               fill=(int(232 - 18 * t), int(236 - 20 * t), int(206 - 22 * t)), width=S)
    poly([(0, 0), (430, 0), (700, 700), (120, 700)], fill=(255, 246, 205, 70))
    poly([(60, 0), (300, 0), (560, 700), (260, 700)], fill=(255, 250, 220, 55))
    # skirting board
    d.rectangle(box(0, 668, 1024, 706), fill=(250, 247, 238))
    line([(0, 668), (1024, 668)], (190, 182, 160), 5)

    # crooked framed print, knocked sideways, no lettering in it
    poly([(688, 70), (928, 108), (900, 300), (660, 262)], fill=(110, 76, 48))
    poly([(708, 92), (906, 124), (884, 278), (686, 246)], fill=(196, 224, 218))
    circ(770, 158, 30, fill=(250, 205, 92))
    poly([(692, 240), (782, 168), (848, 222), (884, 196), (884, 278), (692, 248)],
         fill=(104, 156, 118))

    # a second, smaller frame still straight, for contrast
    d.rounded_rectangle(box(96, 92, 262, 258), radius=sc(8),
                        fill=(214, 232, 226), outline=(110, 76, 48), width=sc(12))
    circ(179, 150, 26, fill=(250, 205, 92))
    poly([(104, 248), (168, 182), (216, 228), (254, 198), (254, 248)], fill=(120, 168, 128))

    # ---- floorboards ----
    for y in range(706, 1024):
        t = (y - 706) / 318
        d.line([(0, sc(y)), (W, sc(y))],
               fill=(int(196 - 46 * t), int(150 - 36 * t), int(102 - 26 * t)), width=S)
    for x in range(-200, 1300, 170):
        line([(512 + (x - 512) * 0.62, 706), (x, 1024)], (146, 106, 68, 130), 4)
    line([(0, 806), (1024, 806)], (146, 106, 68, 80), 3)
    line([(0, 918), (1024, 918)], (146, 106, 68, 80), 3)

    # round rug under the whole incident
    ell(96, 742, 952, 1006, fill=(172, 74, 66))
    ell(132, 764, 916, 988, fill=(196, 96, 80))
    ell(196, 792, 852, 962, fill=(222, 158, 118))
    ell(262, 818, 786, 938, fill=(236, 196, 150))

    # soft shadows
    shadow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse(box(150, 846, 560, 936), fill=(60, 36, 20, 120))
    sd.ellipse(box(560, 820, 972, 922), fill=(60, 36, 20, 120))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
              shadow.filter(ImageFilter.GaussianBlur(sc(14)))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    INK = (38, 40, 52)        # tuxedo cat
    INK_L = (62, 66, 86)
    WHITE = (252, 250, 244)
    PINK = (240, 148, 152)
    SOIL = (74, 50, 32)
    SOIL_L = (102, 72, 44)
    TERRA = (196, 96, 60)
    TERRA_D = (158, 68, 42)
    LEAF = (66, 148, 84)
    LEAF_D = (44, 112, 62)

    # ---- the overturned flowerpot, mouth to the left, still rocking ----
    # motion arcs off the pot: it only just stopped moving
    arc((742, 596, 1006, 856), 300, 38, (90, 80, 66, 150), 8)
    arc((712, 566, 1036, 886), 308, 30, (90, 80, 66, 90), 7)
    # body lying on its side: wide mouth tapering to a narrow base,
    # so it reads as a flowerpot and not a log
    poly([(620, 690), (880, 696), (918, 818), (660, 896)], fill=TERRA)
    poly([(620, 690), (880, 696), (888, 748), (628, 756)], fill=(214, 118, 76))
    poly([(646, 840), (910, 772), (918, 818), (660, 896)], fill=TERRA_D)
    # thick rolled rim band near the mouth
    poly([(628, 684), (700, 686), (722, 894), (654, 902)], fill=TERRA_D)
    poly([(628, 684), (700, 686), (706, 736), (634, 738)], fill=(186, 88, 54))
    line([(636, 742), (708, 744)], (120, 56, 34), 6)
    # base end with its drainage hole
    ell(856, 692, 930, 822, fill=TERRA_D)
    ell(872, 712, 922, 802, fill=(172, 78, 48))
    circ(898, 757, 14, fill=(96, 44, 28))
    # crack running down the pot
    line([(764, 706), (790, 752), (768, 796), (796, 840)], (110, 50, 32), 6)
    line([(790, 752), (830, 768)], (110, 50, 32), 5)
    # a shard that came off
    poly([(872, 884), (934, 864), (948, 904), (892, 920)], fill=TERRA)
    poly([(884, 884), (926, 872), (934, 898), (898, 908)], fill=(214, 118, 76))
    # the saucer, flipped upside down a little way off
    ell(806, 852, 934, 900, fill=TERRA_D)
    ell(822, 852, 918, 888, fill=TERRA)
    ell(852, 856, 888, 876, fill=(214, 118, 76))
    # mouth, dark soil still packed inside
    ell(584, 682, 692, 904, fill=(238, 204, 170))
    ell(600, 700, 682, 888, fill=SOIL)
    ell(614, 720, 672, 868, fill=SOIL_L)

    # ---- soil spill, spreading from the pot straight to the cat ----
    for bb in [(470, 836, 700, 934), (360, 862, 580, 952), (560, 816, 780, 910),
               (286, 892, 470, 962), (640, 862, 850, 936)]:
        ell(*bb, fill=SOIL)
    for bb in [(500, 852, 650, 916), (400, 882, 540, 938)]:
        ell(*bb, fill=SOIL_L)
    # loose clods and grit
    for x, y, r in [(452, 828, 13), (548, 806, 10), (700, 946, 12), (330, 956, 9),
                    (812, 892, 9), (612, 956, 8), (262, 922, 8)]:
        circ(x, y, r, fill=SOIL)
        circ(x - r // 3, y - r // 3, max(3, r // 3), fill=SOIL_L)

    # the plant, uprooted and flopped out of the mouth, big leaves up
    # (kept right of the cat so the body does not swallow it)
    line([(640, 800), (596, 724), (566, 664)], LEAF_D, 14)
    line([(640, 800), (640, 716), (664, 656)], LEAF_D, 12)
    for x, y, ang, ln in [(566, 664, -1.9, 104), (580, 690, -1.2, 112),
                          (664, 656, -0.7, 104), (646, 692, -0.15, 96),
                          (596, 724, -2.4, 84), (690, 716, 0.35, 80)]:
        tip = (x + ln * math.cos(ang), y + ln * math.sin(ang))
        mid = (x + ln * 0.55 * math.cos(ang) - 34 * math.sin(ang),
               y + ln * 0.55 * math.sin(ang) + 34 * math.cos(ang))
        mid2 = (x + ln * 0.45 * math.cos(ang) + 26 * math.sin(ang),
                y + ln * 0.45 * math.sin(ang) - 26 * math.cos(ang))
        poly([(x, y), mid, tip, mid2], fill=LEAF)
        line([(x, y), tip], LEAF_D, 4)
    # pale roots trailing from the stem
    for dx, dy in [(-38, 26), (-14, 40), (16, 36), (40, 20)]:
        line([(640, 802), (640 + dx, 802 + dy)], (226, 208, 172), 5)

    # muddy paw prints in front of the spill, clear of the tape,
    # leading in a neat line to one particular cat
    for x, y, s in [(626, 968, 1.25), (508, 978, 1.15), (396, 966, 1.05)]:
        ell(x - 21 * s, y - 13 * s, x + 21 * s, y + 17 * s, fill=(52, 33, 18, 245))
        for dx, dy in [(-27, -24), (-9, -34), (9, -34), (27, -24)]:
            circ(x + dx * s, y + dy * s, 9 * s, fill=(52, 33, 18, 245))

    # ---- yellow evidence tents, blank, marking the obvious ----
    def tent(cx, cy, s=1.0):
        w, h = 36 * s, 56 * s
        poly([(cx - w, cy), (cx, cy - h), (cx + w, cy)], fill=(250, 204, 48))
        poly([(cx, cy - h), (cx + w, cy), (cx + w * 0.35, cy)], fill=(226, 176, 32))
        line([(cx - w, cy), (cx, cy - h), (cx + w, cy)], (176, 134, 20), 4)
    tent(758, 942, 1.0)    # by the pot mouth
    tent(316, 952, 0.9)    # by the last paw print, next to the cat
    tent(884, 952, 0.95)   # by the shard

    # ---- the cat: tuxedo, sitting tall, chin up, chest out, proud ----
    # tail curled round the front, tip thumping, muddy
    tail = [(212, 796), (158, 836), (146, 884), (196, 920), (300, 934), (420, 928), (506, 902)]
    line(tail, (24, 26, 36), 52)
    line(tail, INK, 42)
    line([(212, 788), (166, 828), (158, 876), (204, 908), (300, 920), (414, 914), (498, 892)],
         INK_L, 20)
    circ(512, 898, 26, fill=INK)
    ell(490, 886, 538, 916, fill=SOIL)  # muddy tail tip, dragged through it

    # body
    ell(196, 498, 540, 902, fill=INK)
    ell(222, 524, 514, 884, fill=(46, 49, 64))
    ell(196, 688, 340, 902, fill=INK)   # haunches
    ell(398, 688, 542, 902, fill=INK)
    # white shirt front, puffed out
    ell(292, 532, 448, 892, fill=WHITE)
    poly([(370, 532), (448, 628), (430, 892), (312, 892), (292, 628)], fill=WHITE)
    # front legs straight down, white socks, one of them muddy
    d.rounded_rectangle(box(304, 696, 364, 888), radius=sc(28), fill=INK)
    d.rounded_rectangle(box(380, 696, 440, 888), radius=sc(28), fill=INK)
    ell(290, 844, 380, 900, fill=WHITE)
    ell(366, 844, 456, 900, fill=WHITE)
    for x in (314, 336, 358, 390, 412, 434):
        line([(x, 864), (x, 886)], (150, 150, 158), 5)
    ell(372, 876, 452, 902, fill=SOIL)  # the muddy sock
    circ(398, 862, 9, fill=SOIL)
    for x in (240, 268, 472, 500):
        line([(x, 852), (x, 878)], INK_L, 5)

    # one paw lifted, mid-gesture, presenting the scene like a tour guide
    line([(470, 648), (584, 574)], INK, 56)
    line([(470, 640), (578, 568)], INK_L, 36)
    circ(610, 560, 44, fill=WHITE)
    for dx, dy in [(-29, -25), (-8, -37), (15, -33), (33, -15)]:
        circ(610 + dx, 560 + dy, 14, fill=WHITE)
        circ(610 + dx, 560 + dy, 6, fill=PINK)
    circ(610, 570, 16, fill=PINK)
    circ(596, 588, 10, fill=SOIL)  # soil on the presenting paw too

    # head, held high
    poly([(232, 262), (244, 82), (372, 178)], fill=INK)
    poly([(508, 262), (496, 82), (368, 178)], fill=INK)
    poly([(258, 232), (266, 132), (340, 188)], fill=PINK)
    poly([(482, 232), (474, 132), (400, 188)], fill=PINK)
    ell(202, 158, 538, 556, fill=INK)
    ell(228, 184, 512, 530, fill=(46, 49, 64))
    # white blaze and muzzle
    poly([(370, 300), (322, 470), (418, 470)], fill=WHITE)
    ell(284, 392, 456, 540, fill=WHITE)
    ell(312, 368, 428, 486, fill=WHITE)
    # nose, and a small smug closed-eye smile below it
    poly([(350, 442), (390, 442), (370, 466)], fill=(222, 104, 112))
    line([(370, 466), (370, 482)], (24, 26, 36), 6)
    arc((330, 462, 370, 506), 15, 125, (24, 26, 36), 6)
    arc((370, 462, 410, 506), 55, 165, (24, 26, 36), 6)
    # soil smudge on one cheek, unexplained
    ell(452, 430, 492, 466, fill=(74, 50, 32, 200))
    circ(486, 478, 7, fill=SOIL)
    # whiskers, fanned wide with pride
    for y0, y1 in [(440, 420), (460, 460), (480, 502)]:
        line([(306, y0), (180, y1)], (255, 255, 255, 230), 5)
        line([(434, y0), (560, y1)], (255, 255, 255, 230), 5)
    # eyes half closed, looking down its nose at whoever is asking
    for cx in (300, 440):
        ell(cx - 54, 282, cx + 54, 402, fill=(255, 255, 248), outline=(18, 20, 28), width=sc(6))
        circ(cx, 352, 38, fill=(92, 168, 96))
        circ(cx, 352, 38, outline=(44, 96, 52), width=sc(5))
        ell(cx - 13, 316, cx + 13, 388, fill=(18, 20, 28))
        circ(cx - 16, 328, 12, fill=(255, 255, 255))
        # heavy proud eyelid over the top third
        poly([(cx - 56, 330), (cx - 40, 276), (cx + 40, 276), (cx + 56, 330),
              (cx + 20, 312), (cx - 20, 312)], fill=INK)
        arc((cx - 56, 276, cx + 56, 402), 185, 355, (18, 20, 28), 8)
    # brows raised, innocent
    arc((248, 240, 352, 312), 200, 335, INK_L, 10)
    arc((388, 240, 492, 312), 205, 340, INK_L, 10)

    # a single leaf landed on its head like a tiny hat. It is keeping it.
    poly([(372, 168), (452, 96), (512, 128), (452, 196), (396, 200)], fill=LEAF)
    poly([(396, 182), (452, 116), (492, 132), (448, 184)], fill=(88, 172, 102))
    line([(386, 188), (498, 126)], LEAF_D, 5)
    line([(372, 168), (340, 196)], LEAF_D, 6)

    # ---- striped tape across the front corners, no lettering ----
    def tape(x0, y0, x1, y1):
        steps = 14
        for i in range(steps):
            t0, t1 = i / steps, (i + 1) / steps
            ax, ay = x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0
            bx, by = x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1
            col = (250, 204, 48) if i % 2 == 0 else (30, 30, 36)
            line([(ax, ay), (bx, by)], col, 30)
    tape(-10, 1002, 238, 962)
    tape(786, 962, 1034, 1002)

    img = img.resize((1024, 1024), Image.LANCZOS)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = draw()
    path = os.path.join(out_dir, "entry.png")
    img.save(path, optimize=True)
    print(path, img.size, os.path.getsize(path))


if __name__ == "__main__":
    main()
