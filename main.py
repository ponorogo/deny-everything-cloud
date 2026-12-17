#!/usr/bin/env python3
"""The Upgrade: Five-Star Cloud.

An editorial cartoon drawn procedurally with Pillow: a golden retriever
sits like a king on a mountain of exploded sofa-cushion fluff, smugly
testing its comfort with one paw. A little rating sign planted in the
fluff reads five stars. Nothing happened here. It is an upgrade.

Drawn at 2x and downscaled to 1024x1024 for clean edges.
Writes $MAKEFUN_OUTPUT_DIR/entry.png, defaulting to /output/entry.png.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample factor
W = H = 1024
rng = random.Random(20261217)

# ---- limited, punchy palette -------------------------------------------
INK      = (43, 32, 38)      # near-black plum outline
WALL     = (23, 107, 104)    # deep teal
WALL_D   = (17, 84, 83)
ARCH     = (250, 222, 168)   # warm cream spotlight arch
FLOOR    = (146, 86, 52)     # warm wood
FLOOR_D  = (116, 64, 38)
RUG      = (154, 44, 62)     # burgundy
RUG_L    = (196, 84, 92)
SOFA     = (205, 74, 52)     # rust red
SOFA_D   = (164, 52, 40)
SOFA_L   = (228, 105, 74)
SOFA_IN  = (92, 30, 32)      # dark cushion interior
FLUFF    = (255, 252, 244)
FLUFF_SH = (206, 220, 232)   # cool shadow in the stuffing
FLUFF_D  = (168, 188, 206)
GOLD     = (232, 164, 62)    # retriever gold
GOLD_L   = (248, 199, 105)
GOLD_D   = (196, 122, 38)
GOLD_XD  = (158, 90, 28)
CREAM    = (252, 228, 178)   # muzzle / chest
NOSE     = (52, 34, 34)
EYE      = (46, 28, 22)
SIGN     = (255, 246, 220)
WOOD     = (122, 76, 42)
STAR     = (245, 166, 35)

img = Image.new("RGB", (W * S, H * S), WALL)
d = ImageDraw.Draw(img, "RGBA")


def X(v):
    return v * S


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


def ellipse(cx, cy, rx, ry, fill, outline=None, ow=5):
    d.ellipse([X(cx - rx), X(cy - ry), X(cx + rx), X(cy + ry)],
              fill=fill, outline=outline, width=int(ow * S) if outline else 1)


def rrect(box, rad, fill, outline=None, ow=5):
    d.rounded_rectangle([X(box[0]), X(box[1]), X(box[2]), X(box[3])],
                        radius=X(rad), fill=fill, outline=outline,
                        width=int(ow * S) if outline else 1)


def smooth_poly(points, fill, outline=None, ow=5, closed=True):
    """Catmull-Rom smoothed polygon."""
    p = list(points)
    if closed:
        ext = [p[-1]] + p + [p[0], p[1]]
    else:
        ext = [p[0]] + p + [p[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for t in [j / 14 for j in range(14)]:
            t2, t3 = t * t, t * t * t
            out.append((
                0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
                0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)))
    if closed:
        d.polygon(pts(out), fill=fill)
        if outline:
            d.line(pts(out + [out[0]]), fill=outline, width=int(ow * S),
                   joint="curve")
    else:
        d.line(pts(out), fill=fill, width=int(ow * S), joint="curve")
    return out


def thick_line(points, fill, w=6):
    d.line(pts(points), fill=fill, width=int(w * S), joint="curve")
    for x, y in (points[0], points[-1]):
        ellipse(x, y, w / 2, w / 2, fill)


def arc(cx, cy, rx, ry, a0, a1, fill, w=5):
    d.arc([X(cx - rx), X(cy - ry), X(cx + rx), X(cy + ry)], a0, a1,
          fill=fill, width=int(w * S))


def cloud(circles, fill=FLUFF, ow=5, shade=True):
    """Union of rimmed circles = a scalloped fluff mass."""
    for cx, cy, r in circles:
        ellipse(cx, cy, r, r * 0.92, INK)
    for cx, cy, r in circles:
        ellipse(cx, cy, r - ow, (r - ow) * 0.92, fill)
    if shade:
        for cx, cy, r in circles:
            if r >= 52:
                arc(cx, cy + r * 0.22, r * 0.55, r * 0.42, 35, 145,
                    FLUFF_SH, 5)


def puff(cx, cy, r):
    cloud([(cx - r * 0.55, cy + r * 0.15, r * 0.62),
           (cx + r * 0.55, cy + r * 0.15, r * 0.62),
           (cx, cy - r * 0.3, r * 0.78),
           (cx, cy + r * 0.3, r * 0.7)], ow=4)


def star(cx, cy, r, fill=STAR, rot=-90):
    p = []
    for i in range(10):
        a = math.radians(rot + i * 36)
        rr = r if i % 2 == 0 else r * 0.45
        p.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts(p), fill=fill, outline=INK, width=int(3 * S))


def fur_strokes(cx, cy, n, spread, length, color, w=4, base_ang=90):
    for i in range(n):
        t = i / max(1, n - 1) - 0.5
        x = cx + t * spread
        y = cy + abs(t) * 26
        a = math.radians(base_ang + t * 55)
        thick_line([(x, y),
                    (x + length * 0.55 * math.cos(a),
                     y + length * 0.55 * math.sin(a)),
                    (x + length * math.cos(a) * 0.92,
                     y + length * math.sin(a))], color, w)


def font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                 "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, int(size * S))
    return ImageFont.load_default()


# =======================================================================
# ROOM
# =======================================================================
d.rectangle([0, 0, X(W), X(806)], fill=WALL)
# cream spotlight arch behind the king
d.pieslice([X(512 - 330), X(96 - 330), X(512 + 330), X(96 + 330)],
           180, 360, fill=ARCH)
d.rectangle([X(182), X(96), X(842), X(806)], fill=ARCH)
# sunburst rays inside the arch, very soft
for ang in range(-75, 80, 15):
    a = math.radians(ang - 90)
    thick_line([(512, 470),
                (512 + 340 * math.cos(a), 470 + 340 * math.sin(a))],
               (246, 210, 150), 16)
# redraw arch mask edges: paint wall back outside the arch
mask = Image.new("L", (W * S, H * S), 0)
md = ImageDraw.Draw(mask)
md.pieslice([X(182), X(-234), X(842), X(426)], 180, 360, fill=255)
md.rectangle([X(182), X(96), X(842), X(806)], fill=255)
wall_only = Image.new("RGB", (W * S, H * S), WALL)
img.paste(Image.composite(img, wall_only, mask), (0, 0))
d = ImageDraw.Draw(img, "RGBA")
arc(512, 96, 330, 330, 180, 360, INK, 6)
thick_line([(182, 96), (182, 806)], INK, 6)
thick_line([(842, 96), (842, 806)], INK, 6)
# halftone dots on the teal wall flanks: print-cartoon texture
for row, y in enumerate(range(64, 780, 46)):
    for x in list(range(46 + (row % 2) * 23, 170, 46)) + \
             list(range(876 + (row % 2) * 23, 1000, 46)):
        ellipse(x, y, 6, 6, WALL_D)

# floor + rug
d.rectangle([0, X(806), X(W), X(H)], fill=FLOOR)
for i, y in enumerate(range(846, 1024, 44)):
    thick_line([(0, y), (W, y)], FLOOR_D, 4)
for x in range(90, 1024, 190):
    thick_line([(x, 806), (x - 60, 1024)], FLOOR_D, 3)
thick_line([(0, 806), (W, 806)], INK, 7)
ellipse(512, 918, 452, 96, RUG, INK, 6)
ellipse(512, 918, 398, 76, None, RUG_L, 6)
ellipse(512, 918, 330, 56, None, ARCH, 4)

# =======================================================================
# SOFA  (rust, chunky, clearly a sofa)
# =======================================================================
# backrest
rrect((118, 352, 906, 700), 64, SOFA, INK, 7)
rrect((146, 380, 878, 560), 48, SOFA_L)
# back cushion seams + buttons
for x in (382, 642):
    thick_line([(x, 392), (x, 660)], SOFA_D, 7)
for cx in (262, 512, 762):
    for cy in (452, 548):
        ellipse(cx, cy, 11, 11, SOFA_D, INK, 3)
# arms (big scrolls)
for cx in (132, 892):
    rrect((cx - 74, 452, cx + 74, 812), 58, SOFA, INK, 7)
    ellipse(cx, 486, 62, 52, SOFA_L, INK, 6)
    arc(cx, 486, 34, 27, 0, 360, SOFA_D, 6)
    ellipse(cx, 486, 12, 10, SOFA_D)
# seat base / front rail
rrect((150, 668, 874, 838), 36, SOFA_D, INK, 7)
rrect((150, 668, 874, 724), 30, SOFA)
# stubby wooden legs
for x in (196, 828):
    smooth_poly([(x - 26, 828), (x + 26, 828), (x + 16, 892),
                 (x - 16, 892)], WOOD, INK, 5)

# ---- torn seat cushions peeking out from under the fluff mountain ----
def torn_cushion(x0, x1, flip):
    rrect((x0, 612, x1, 726), 30, SOFA_L, INK, 6)
    # stitching along the top seam, snapped in the middle
    x = x0 + 22
    while x < x1 - 30:
        thick_line([(x, 634), (x + 16, 634)], ARCH, 5)
        x += 30
    # jagged rip: dark interior + fabric flaps curling back
    cx = (x0 + x1) / 2
    jag = [(cx - 105, 668), (cx - 62, 646), (cx - 30, 676), (cx + 4, 642),
           (cx + 38, 674), (cx + 72, 648), (cx + 108, 670), (cx + 66, 700),
           (cx + 20, 686), (cx - 28, 704), (cx - 72, 688)]
    d.polygon(pts(jag), fill=SOFA_IN, outline=INK, width=int(5 * S))
    # curled fabric flap
    fx = cx + flip * 96
    smooth_poly([(fx, 656), (fx + flip * 58, 612), (fx + flip * 84, 648),
                 (fx + flip * 40, 688), (fx, 686)], SOFA, INK, 5)
    smooth_poly([(fx + flip * 14, 652), (fx + flip * 52, 624),
                 (fx + flip * 66, 648), (fx + flip * 34, 674)],
                ARCH, INK, 4)
    # snapped thread curls
    for tx, ty in ((cx - 118, 640), (cx + 122, 636)):
        arc(tx, ty, 16, 13, 300, 140, ARCH, 4)
        arc(tx, ty, 8, 6, 300, 140, ARCH, 4)

torn_cushion(196, 470, -1)
torn_cushion(554, 828, 1)
# a coil spring escaping on the left, because of course

# =======================================================================
# THE FLUFF MOUNTAIN (back layer, behind the dog)
# =======================================================================
cloud([(268, 640, 96), (372, 596, 108), (512, 578, 118), (652, 596, 108),
       (756, 640, 96), (330, 690, 100), (512, 692, 122), (694, 690, 100),
       (430, 548, 84), (594, 548, 84)])
# stuffing spilling over the arms
puff(150, 540, 52)
puff(878, 548, 56)
puff(196, 700, 44)

# =======================================================================
# THE KING — golden retriever, detailed, front and centre
# =======================================================================
# feathery tail sweeping round his right side, resting on the cloud
smooth_poly([(636, 636), (724, 540), (806, 452), (862, 440), (858, 528),
             (792, 624), (706, 682), (648, 680)], GOLD_L, INK, 6)
fur_strokes(762, 540, 6, 110, 64, GOLD_D, 5, 38)
fur_strokes(736, 584, 5, 96, 54, GOLD, 5, 44)

# haunches (sitting, knees out like a king on a throne)
for cx, flip in ((366, -1), (658, 1)):
    smooth_poly([(cx - flip * 6, 512), (cx + flip * 96, 548),
                 (cx + flip * 118, 656), (cx + flip * 66, 742),
                 (cx - flip * 58, 748), (cx - flip * 92, 646),
                 (cx - flip * 70, 552)], GOLD, INK, 6)
    # hind paw peeking forward at the base
    ellipse(cx + flip * 58, 748, 56, 30, GOLD_L, INK, 5)
    for t in (-26, 0, 26):
        thick_line([(cx + flip * 58 + t, 728), (cx + flip * 58 + t, 752)],
                   GOLD_XD, 4)
    fur_strokes(cx + flip * 30, 596, 5, 90, 58, GOLD_D, 4, 95)

# torso: proud, chest out
smooth_poly([(512, 356), (622, 396), (664, 520), (640, 668), (556, 726),
             (468, 726), (384, 668), (360, 520), (402, 396)], GOLD, INK, 6)
# shaded sides for roundness
smooth_poly([(402, 420), (372, 540), (398, 664), (448, 706), (420, 560),
             (432, 446)], GOLD_D)
smooth_poly([(622, 420), (652, 540), (626, 664), (576, 706), (604, 560),
             (592, 446)], GOLD_D)
# cream chest patch, teardrop, with scalloped feather rows
smooth_poly([(512, 408), (596, 452), (612, 560), (566, 676), (512, 714),
             (458, 676), (412, 560), (428, 452)], CREAM, INK, 4)
for cy, half in ((486, 78), (552, 88), (618, 76)):
    n = 5
    for i in range(n):
        cx = 512 - half + 2 * half * (i + 0.5) / n
        arc(cx, cy, half / n * 0.92, 30, 15, 165, GOLD_L, 6)
        arc(cx, cy + 4, half / n * 0.92, 30, 25, 155, GOLD_D, 3)

# ---- head ----
# long floppy ears, darker gold, wavy feathered edges
for flip in (-1, 1):
    ex = 512 + flip * 128
    smooth_poly([(ex - flip * 34, 176), (ex + flip * 66, 196),
                 (ex + flip * 84, 300), (ex + flip * 62, 420),
                 (ex + flip * 26, 478), (ex - flip * 6, 436),
                 (ex + flip * 20, 400), (ex - flip * 16, 372),
                 (ex + flip * 14, 330), (ex - flip * 22, 288),
                 (ex - flip * 30, 220)], GOLD_D, INK, 6)
    smooth_poly([(ex + flip * 6, 226), (ex + flip * 48, 252),
                 (ex + flip * 52, 356), (ex + flip * 30, 430),
                 (ex + flip * 8, 380), (ex + flip * 22, 300)],
                GOLD_XD)
    fur_strokes(ex + flip * 26, 336, 4, 44, 66, GOLD_XD, 3, 92)

# skull + cheeks (broad, friendly retriever head)
smooth_poly([(512, 138), (606, 158), (656, 232), (650, 330), (604, 414),
             (544, 452), (480, 452), (420, 414), (374, 330), (368, 232),
             (418, 158)], GOLD, INK, 6)
# forehead highlight + cheek shading
ellipse(512, 196, 104, 52, GOLD_L)
for flip in (-1, 1):
    smooth_poly([(512 + flip * 128, 262), (512 + flip * 136, 348),
                 (512 + flip * 92, 420), (512 + flip * 108, 330)],
                GOLD_D)
# zigzag cheek-fur tufts framing the muzzle
for flip in (-1, 1):
    smooth_poly([(512 + flip * 126, 322), (512 + flip * 148, 350),
                 (512 + flip * 128, 362), (512 + flip * 144, 392),
                 (512 + flip * 114, 406), (512 + flip * 106, 356)],
                GOLD_L, INK, 5)
# jaunty forehead tuft
smooth_poly([(462, 150), (486, 104), (506, 142), (530, 98), (548, 140),
             (572, 112), (566, 156), (512, 138)], GOLD_L, INK, 5)

# muzzle
ellipse(512, 368, 112, 82, CREAM, INK, 5)
ellipse(512, 342, 84, 52, (253, 238, 204))
# nose: big, glossy, unmistakable
smooth_poly([(466, 322), (486, 300), (538, 300), (558, 322), (546, 356),
             (512, 368), (478, 356)], NOSE, INK, 5)
ellipse(492, 320, 17, 9, (255, 255, 255))
for flip in (-1, 1):
    arc(512 + flip * 24, 344, 13, 9, 20, 200, (20, 12, 12), 5)
# philtrum + the smug, lopsided, utterly unbothered smile
thick_line([(512, 366), (512, 388)], INK, 5)
arc(468, 370, 46, 32, 10, 120, INK, 7)          # left mouth curve
arc(556, 360, 52, 40, 38, 176, INK, 8)          # right, curling way higher
# open corner of the smirk with one smug tooth peeking out
d.polygon(pts([(556, 394), (602, 376), (598, 400), (566, 406)]),
          fill=(92, 36, 36), outline=INK, width=int(4 * S))
d.polygon(pts([(574, 394), (590, 387), (588, 404), (576, 405)]),
          fill=(255, 255, 255), outline=INK, width=int(3 * S))
ellipse(606, 374, 7, 7, INK)                    # smirk dimple
arc(600, 364, 30, 38, -72, 58, GOLD_XD, 5)      # cheek crease, grinning
arc(424, 366, 26, 32, 122, 252, GOLD_XD, 4)
# chin
arc(512, 404, 44, 26, 25, 155, GOLD_D, 4)
# whisker dots
for dx, dy in ((-64, 366), (-48, 382), (-76, 384), (64, 366), (48, 382),
               (76, 384)):
    ellipse(512 + dx, dy, 3.4, 3.4, GOLD_XD)

# eyes: half-lidded, sliding sideways, supremely smug
for flip in (-1, 1):
    ex = 512 + flip * 72
    ellipse(ex, 264, 32, 29, (255, 255, 255), INK, 5)
    ellipse(ex + 16, 266, 17, 19, EYE)               # hard side-eye, away
    ellipse(ex + 22, 258, 6, 6, (255, 255, 255))
    ellipse(ex + 10, 278, 3.5, 3.5, (255, 255, 255))
    # heavy, near-straight upper lid = the smug
    smooth_poly([(ex - 34, 250), (ex - 26, 228), (ex + 8, 224),
                 (ex + 34, 240), (ex + 30, 252), (ex - 28, 254)],
                GOLD_D, INK, 4)
    arc(ex, 246, 36, 24, 200, 335, GOLD_XD, 4)       # lid crease
    arc(ex, 272, 30, 24, 25, 150, GOLD_XD, 4)        # lower-lid bag
# asymmetric brows: one innocently raised, one flat and unbothered
arc(440, 216, 38, 24, 192, 348, GOLD_XD, 8)
thick_line([(546, 234), (584, 222), (620, 230)], GOLD_XD, 8)
# forehead wrinkles from the effort of denying
arc(474, 202, 32, 15, 205, 330, GOLD_D, 4)
arc(552, 198, 28, 13, 210, 325, GOLD_D, 4)
# rosy cheek blush of pure contentment
for flip in (-1, 1):
    ellipse(512 + flip * 116, 348, 26, 16, (240, 140, 96, 110))

# THE evidence he is ignoring: a tuft of fluff stuck on his nose
puff(598, 328, 24)
puff(572, 306, 15)

# =======================================================================
ellipse(512, 858, 384, 40, (70, 20, 30, 130))
# FRONT CLOUD RIM — he is sunk INTO it, up to his royal waist
# =======================================================================
cloud([(238, 724, 84), (356, 756, 96), (512, 770, 108), (668, 756, 96),
       (786, 724, 84), (292, 672, 72), (732, 672, 72), (512, 700, 92)])
# drips of fluff over the sofa's front edge
for cx, cy, r in ((300, 826, 40), (452, 848, 46), (612, 844, 42),
                  (742, 820, 38)):
    puff(cx, cy, r)

# ---- the murdered cushion, draped over the cloud's front-left ----
smooth_poly([(196, 668), (300, 632), (384, 668), (372, 756), (318, 724),
             (286, 792), (238, 736), (198, 770), (182, 712)], SOFA, INK, 6)
smooth_poly([(214, 682), (296, 656), (356, 682), (330, 716), (288, 692),
             (252, 724), (220, 706)], SOFA_IN, INK, 4)
puff(286, 688, 34)
puff(238, 706, 24)
# surviving seam stitches + snapped threads
for x in range(212, 356, 26):
    thick_line([(x, 652 + abs(x - 284) // 9), (x + 14, 652 + abs(x - 284) // 9)], ARCH, 5)
arc(382, 652, 17, 13, 300, 150, ARCH, 4)
arc(382, 652, 9, 7, 300, 150, ARCH, 4)
arc(190, 640, 15, 12, 280, 130, ARCH, 4)
# a second torn flap peeking out on the right, behind the sign
smooth_poly([(742, 640), (828, 618), (872, 668), (838, 730), (788, 700),
             (752, 736), (728, 686)], SOFA_D, INK, 6)
smooth_poly([(766, 656), (820, 644), (846, 674), (806, 694), (772, 682)],
            SOFA_IN, INK, 4)
puff(806, 668, 26)

spring = [(222 + 22 * math.sin(t * 2.4), 648 - t * 15) for t in range(8)]
thick_line(spring, (110, 116, 134), 7)
ellipse(222, 536, 16, 10, None, (110, 116, 134), 6)

for cx, cy, r in ((452, 792, 26), (586, 806, 22), (356, 820, 20)):
    arc(cx, cy, r, r * 0.8, 40, 330, FLUFF_D, 5)
    arc(cx, cy, r * 0.55, r * 0.44, 40, 330, FLUFF_D, 4)

# ---- front legs planted on the cloud; right paw TESTS the comfort ----
def front_leg(shoulder, paw, press=False):
    sx, sy = shoulder
    px, py = paw
    smooth_poly([(sx - 42, sy), (sx + 42, sy), (px + 40, py - 26),
                 (px + 34, py + 16), (px - 40, py + 16),
                 (px - 44, py - 30)], GOLD, INK, 6)
    fur_strokes((sx + px) / 2, (sy + py) / 2 - 30, 4, 44, 52, GOLD_D, 4, 92)
    # paw
    ellipse(px, py + 8, 54, 34, GOLD_L, INK, 6)
    for t in (-30, 0, 30):
        thick_line([(px + t, py - 12), (px + t, py + 18)], GOLD_XD, 5)
    if press:
        # depression rings + squished fluff bulging round the paw
        for rr in (74, 100):
            arc(px, py + 16, rr, rr * 0.42, 8, 172, FLUFF_D, 6)
        puff(px - 84, py + 6, 34)
        puff(px + 88, py + 2, 36)
        ellipse(px, py + 8, 54, 34, GOLD_L, INK, 6)
        for t in (-30, 0, 30):
            thick_line([(px + t, py - 12), (px + t, py + 18)], GOLD_XD, 5)

front_leg((424, 540), (398, 726))
front_leg((606, 540), (648, 712), press=True)

# =======================================================================
# THE RATING SIGN — planted in the fluff like a hotel plaque
# =======================================================================
sign = Image.new("RGBA", (int(340 * S), int(300 * S)), (0, 0, 0, 0))
sd = ImageDraw.Draw(sign)
# stick
sd.rounded_rectangle([X(156), X(150), X(184), X(298)], radius=X(10),
                     fill=WOOD, outline=INK, width=int(5 * S))
# board
sd.rounded_rectangle([X(8), X(8), X(332), X(178)], radius=X(26),
                     fill=SIGN, outline=INK, width=int(7 * S))
sd.rounded_rectangle([X(26), X(26), X(314), X(160)], radius=X(18),
                     outline=(214, 178, 120), width=int(4 * S))
# five gold stars (drawn, not typed, so they always render)
for i in range(5):
    cx, cy, r = 58 + i * 56, 66, 27
    p = []
    for k in range(10):
        a = math.radians(-90 + k * 36)
        rr = r if k % 2 == 0 else r * 0.45
        p.append((X(cx + rr * math.cos(a)), X(cy + rr * math.sin(a))))
    sd.polygon(p, fill=STAR, outline=INK, width=int(3 * S))
word = "COMFORT"
f = font(50)
box = sd.textbbox((0, 0), word, font=f)
sd.text((X(170) - (box[2] - box[0]) / 2 - box[0], X(104) - box[1]),
        word, font=f, fill=INK)
sign = sign.resize((int(sign.width * 0.97), int(sign.height * 0.97)),
                   Image.LANCZOS)
sign = sign.rotate(7, resample=Image.BICUBIC, expand=True)
img.paste(sign, (int(650 * S), int(556 * S)), sign)
d = ImageDraw.Draw(img, "RGBA")
# fluff heaped round the base of the stick
puff(788, 872, 40)
puff(724, 890, 34)

# =======================================================================
# THE DENIAL — speech bubble, top-left, answered by the sign bottom-right
# =======================================================================
bubble = Image.new("RGBA", (int(372 * S), int(196 * S)), (0, 0, 0, 0))
bd = ImageDraw.Draw(bubble)
bd.polygon([ (X(238), X(142)), (X(338), X(192)), (X(282), X(128)) ],
           fill=FLUFF, outline=INK, width=int(7 * S))
bd.rounded_rectangle([X(8), X(8), X(364), X(152)], radius=X(34),
                     fill=FLUFF, outline=INK, width=int(8 * S))
for i, (line, col) in enumerate((("I DID", INK), ("NOTHING.", SOFA_D))):
    bf = font(60)
    bb = bd.textbbox((0, 0), line, font=bf)
    bd.text((X(186) - (bb[2] - bb[0]) / 2 - bb[0],
             X(24 + i * 62) - bb[1]), line, font=bf, fill=col)
bubble = bubble.rotate(3, resample=Image.BICUBIC, expand=True)
img.paste(bubble, (int(16 * S), int(18 * S)), bubble)
d = ImageDraw.Draw(img, "RGBA")

# =======================================================================
# DRIFT — fluff everywhere it should not be
# =======================================================================
for cx, cy, r in ((128, 636, 40), (104, 452, 30),
                  (928, 448, 32), (238, 902, 46), (392, 934, 38),
                  (586, 940, 42), (150, 872, 36), (892, 884, 40),
                  (676, 902, 32)):
    puff(cx, cy, r)
# floating tufts with little motion arcs
for cx, cy, r in ((206, 312, 28), (826, 272, 34),
                  (752, 150, 26), (896, 368, 24)):
    puff(cx, cy, r)
    arc(cx - r - 16, cy + 6, 20, 26, 100, 250, ARCH, 5)
# fluffy paw-print trail across the rug, leading away from the scene
for i, (cx, cy) in enumerate(((300, 962), (392, 978), (486, 962),
                              (580, 980))):
    ellipse(cx, cy, 20, 15, FLUFF, FLUFF_D, 3)
    for dx in (-18, -6, 6, 18):
        ellipse(cx + dx, cy - 20, 7, 9, FLUFF, FLUFF_D, 3)
# stray specks
for _ in range(38):
    x = rng.uniform(40, 984)
    y = rng.uniform(120, 980)
    if 330 < x < 694 and 120 < y < 760:      # keep the king clean
        continue
    r = rng.uniform(3, 8)
    ellipse(x, y, r, r * 0.8, FLUFF)

# soft vignette to stage the gag
vig = Image.new("L", (W * S, H * S), 0)
vd = ImageDraw.Draw(vig)
vd.ellipse([X(-260), X(-300), X(W + 260), X(H + 240)], fill=255)
from PIL import ImageFilter
vig = vig.filter(ImageFilter.GaussianBlur(90 * S))
dark = Image.new("RGB", (W * S, H * S), (10, 40, 40))
img = Image.composite(img, Image.blend(img, dark, 0.32), vig)

d = ImageDraw.Draw(img, "RGBA")
d.rectangle([X(9), X(9), X(W - 9), X(H - 9)], outline=INK,
            width=int(15 * S))
d.rectangle([X(25), X(25), X(W - 25), X(H - 25)], outline=ARCH,
            width=int(3 * S))
out = img.resize((W, H), Image.LANCZOS)
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
out.save(os.path.join(out_dir, "entry.png"), optimize=True)
print("wrote", os.path.join(out_dir, "entry.png"), out.size)
