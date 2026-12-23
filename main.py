#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity.

Draws one original 1024x1024 picture with Pillow only (no external assets):
a cheerful corgi in a tiny astronaut suit floats beside a round station
window over Earth, wrestling a cup of instant ramen with chopsticks while
noodles, broth droplets, an egg and a narutomaki escape into zero gravity.
Writes /output/entry.png (MAKEFUN_OUTPUT_DIR stands in outside the grader).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor; final image is 1024x1024
W = H = 1024 * S
INK = (28, 34, 64)
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size):
    return ImageFont.truetype(FONT_BOLD, int(size * S))


def pt(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def ellipse(d, cx, cy, rx, ry, fill, outline=None, width=5):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill,
              outline=outline, width=int(width * S) if outline else 1)


def circle(d, cx, cy, r, fill, outline=None, width=5):
    ellipse(d, cx, cy, r, r, fill, outline, width)


def rrect(d, x0, y0, x1, y1, r, fill, outline=None, width=5):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=r * S, fill=fill,
                        outline=outline, width=int(width * S) if outline else 1)


def line(d, pts, fill, width=6):
    d.line([pt(x, y) for x, y in pts], fill=fill, width=int(width * S), joint="curve")
    for x, y in (pts[0], pts[-1]):  # round caps
        circle(d, x, y, width / 2, fill)


def bezier(p0, p1, p2, p3, n=48):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def blob(d, cx, cy, r, fill, seed=1, squash=0.78):
    rng = random.Random(seed)
    pts = []
    for i in range(14):
        a = i / 14 * math.tau
        rr = r * (0.72 + rng.random() * 0.45)
        pts.append(pt(cx + math.cos(a) * rr, cy + math.sin(a) * rr * squash))
    d.polygon(pts, fill=fill)


def star(d, cx, cy, r, fill=(255, 240, 180)):
    pts = []
    for i in range(8):
        a = i / 8 * math.tau - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.38
        pts.append(pt(cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=fill)


def droplet(d, cx, cy, r, fill=(255, 176, 66)):
    circle(d, cx, cy, r, fill, INK, 3.5)
    circle(d, cx - r * 0.35, cy - r * 0.35, max(2.5, r * 0.28), (255, 244, 214))


# ---------------------------------------------------------------- background
def draw_background(img):
    d = ImageDraw.Draw(img, "RGBA")
    # station wall: deep teal panels with a soft vertical gradient
    for y in range(1024):
        t = y / 1024
        col = (int(24 + 14 * t), int(52 + 22 * t), int(86 + 26 * t))
        d.line([pt(0, y), pt(1024, y)], fill=col, width=S)
    # panel seams + rivets
    for x in (128, 896):
        line(d, [(x, 0), (x, 1024)], (16, 36, 64, 160), 4)
    for y in (150, 874):
        line(d, [(0, y), (1024, y)], (16, 36, 64, 160), 4)
    for x in range(48, 1024, 96):
        for y in (150, 874):
            circle(d, x, y, 6, (120, 170, 205), INK, 2.5)
    # hazard stripe along the bottom (a station deck edge, far below the corgi)
    for i in range(16):
        x = i * 68
        d.polygon([pt(x, 1024), pt(x + 34, 962), pt(x + 68, 962), pt(x + 34, 1024)],
                  fill=(255, 183, 3) if i % 2 else (32, 40, 74))
    # handrail the corgi has drifted away from
    line(d, [(36, 700), (36, 420)], (170, 205, 230), 13)
    line(d, [(36, 700), (36, 420)], (240, 250, 255), 5)
    circle(d, 36, 420, 13, (255, 183, 3), INK, 4)
    circle(d, 36, 700, 13, (255, 183, 3), INK, 4)
    # little wall sign
    rrect(d, 52, 188, 258, 268, 14, (255, 244, 214), INK, 5)
    d.text(pt(155, 198), "NOODLE", font=font(30), fill=(214, 64, 69), anchor="ma")
    d.text(pt(155, 234), "DAY  ★", font=font(23), fill=INK, anchor="ma")
    # floating dust / crumbs everywhere (zero-g confetti)
    rng = random.Random(42)
    for _ in range(90):
        x, y = rng.uniform(10, 1014), rng.uniform(10, 950)
        circle(d, x, y, rng.uniform(1.6, 4.2), (255, 255, 255, rng.randint(60, 170)))


def draw_window(img):
    """Big round porthole, upper right, with Earth filling the view."""
    cx, cy, r = 716, 316, 292
    # space + Earth clipped to the porthole
    space = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(space)
    circle(sd, cx, cy, r, (8, 14, 44))
    rng = random.Random(7)
    for _ in range(130):
        a, rr = rng.uniform(0, math.tau), r * math.sqrt(rng.random())
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        circle(sd, x, y, rng.uniform(1.4, 3.6), (255, 255, 255, rng.randint(120, 255)))
    star(sd, cx - 190, cy - 170, 17)
    star(sd, cx + 210, cy - 120, 12)
    # Earth: a big blue limb rising from the bottom of the window
    ex, ey, er = cx - 40, cy + 470, 560
    circle(sd, ex, ey, er, (38, 118, 214))
    circle(sd, ex, ey, er - 26, (52, 140, 232))
    blob(sd, ex - 250, ey - 330, 150, (74, 184, 110), seed=3)
    blob(sd, ex + 60, ey - 430, 120, (92, 200, 120), seed=5)
    blob(sd, ex + 300, ey - 300, 105, (66, 172, 104), seed=9)
    for i, (ox, oy, ow) in enumerate([(-300, -430, 150), (-40, -505, 180),
                                      (250, -430, 140), (60, -345, 120), (-200, -315, 110)]):
        ellipse(sd, ex + ox, ey + oy, ow / 2, 17, (255, 255, 255, 215))
        ellipse(sd, ex + ox + 34, ey + oy - 13, ow / 3.4, 14, (255, 255, 255, 190))
    # atmosphere rim light along Earth's limb
    sd.arc(box(ex - er, ey - er, ex + er, ey + er), start=180, end=360,
           fill=(170, 225, 255, 255), width=int(13 * S))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=255)
    img.paste(space, (0, 0), mask)
    # porthole frame + bolts + glass shine
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse(box(cx - r - 26, cy - r - 26, cx + r + 26, cy + r + 26),
              outline=(196, 216, 235), width=int(34 * S))
    d.ellipse(box(cx - r - 26, cy - r - 26, cx + r + 26, cy + r + 26),
              outline=INK, width=int(6 * S))
    d.ellipse(box(cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4),
              outline=INK, width=int(6 * S))
    for i in range(12):
        a = i / 12 * math.tau
        circle(d, cx + math.cos(a) * (r + 26), cy + math.sin(a) * (r + 26), 11,
               (255, 183, 3), INK, 4)
    d.arc(box(cx - r + 36, cy - r + 36, cx + r - 90, cy + r - 160), start=105, end=205,
          fill=(255, 255, 255, 150), width=int(20 * S))


# ------------------------------------------------------------------- corgi
def draw_corgi():
    """The astronaut corgi on its own layer, rotated when pasted (drifting)."""
    layer = Image.new("RGBA", (920 * S, 760 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    suit, shade, trim = (250, 251, 255), (205, 220, 240), (255, 122, 26)
    fur, fur_dark, cream = (242, 150, 62), (214, 110, 38), (255, 240, 220)

    # backpack (life support) behind the torso
    rrect(d, 196, 300, 330, 560, 42, (196, 216, 235), INK, 6)
    rrect(d, 222, 336, 304, 420, 18, trim, INK, 5)
    circle(d, 263, 470, 26, (46, 196, 182), INK, 5)
    circle(d, 263, 470, 11, (255, 255, 255))
    line(d, [(250, 300), (250, 238)], INK, 7)          # antenna
    circle(d, 250, 228, 15, (239, 71, 111), INK, 4)
    star(d, 250, 228, 8, (255, 255, 255))
    # air hose from backpack to chest
    line(d, bezier((330, 380), (430, 330), (470, 430), (520, 470)), (140, 170, 200), 26)
    line(d, bezier((330, 380), (430, 330), (470, 430), (520, 470)), (220, 238, 252), 12)

    # stubby legs kicking in zero-g (suit trousers + boots)
    for (x0, y0, x1, y1, boot) in [(360, 560, 300, 668, (255, 122, 26)),
                                   (520, 580, 560, 690, (46, 196, 182))]:
        line(d, [(x0, y0), (x1, y1)], suit, 74)
        line(d, [(x0, y0), (x1, y1)], INK, 78)  # outline pass under? redrawn below
        line(d, [(x0, y0), (x1, y1)], suit, 66)
        ellipse(d, x1, y1 + 16, 52, 34, boot, INK, 6)
        line(d, [(x1 - 44, y1 + 34), (x1 + 44, y1 + 34)], INK, 8)
    # corgi tail nub poking out of the suit
    circle(d, 322, 540, 34, cream, INK, 6)

    # torso: plump suit body, belly, belt, chest control panel
    ellipse(d, 470, 470, 168, 158, suit, INK, 7)
    ellipse(d, 505, 520, 108, 96, cream)
    d.arc(box(330, 430, 640, 640), start=15, end=150, fill=trim, width=int(17 * S))
    rrect(d, 478, 408, 596, 500, 20, (34, 45, 84), INK, 6)
    for i, c in enumerate([(239, 71, 111), (255, 183, 3), (46, 196, 182)]):
        circle(d, 508 + i * 34, 440, 13, c, (255, 255, 255), 3.5)
    rrect(d, 496, 466, 578, 486, 8, (140, 230, 255))
    # mission patch: a paw print
    circle(d, 420, 420, 34, (255, 183, 3), INK, 5)
    ellipse(d, 420, 430, 15, 12, INK)
    for dx, dy in [(-17, -8), (0, -15), (17, -8)]:
        circle(d, 420 + dx, 420 + dy, 7, INK)

    # left arm waving (viewer left), glove paw
    line(d, bezier((350, 440), (262, 420), (228, 340), (238, 268)), INK, 72)
    line(d, bezier((350, 440), (262, 420), (228, 340), (238, 268)), suit, 60)
    line(d, bezier((300, 392), (272, 366), (254, 330), (248, 300)), trim, 16)
    circle(d, 238, 252, 42, cream, INK, 6)
    for dx in (-24, 0, 24):
        line(d, [(238 + dx, 226), (238 + dx, 204)], INK, 7)
    ellipse(d, 238, 262, 17, 13, (244, 160, 170))

    # right arm reaching toward the ramen, paw gripping chopsticks
    line(d, bezier((600, 470), (690, 450), (740, 400), (772, 352)), INK, 72)
    line(d, bezier((600, 470), (690, 450), (740, 400), (772, 352)), suit, 60)
    line(d, bezier((668, 436), (706, 410), (736, 382), (756, 360)), trim, 16)
    circle(d, 782, 342, 40, cream, INK, 6)
    ellipse(d, 782, 352, 16, 12, (244, 160, 170))

    # ---- head inside the helmet bubble
    hx, hy = 470, 252
    # ears (one flopped — the comedy is in the details)
    d.polygon([pt(hx - 118, hy - 62), pt(hx - 150, hy - 196), pt(hx - 38, hy - 128)],
              fill=fur, outline=INK, width=int(6 * S))
    d.polygon([pt(hx - 104, hy - 92), pt(hx - 124, hy - 168), pt(hx - 58, hy - 118)],
              fill=(244, 160, 170))
    d.polygon([pt(hx + 66, hy - 128), pt(hx + 168, hy - 168), pt(hx + 128, hy - 52)],
              fill=fur, outline=INK, width=int(6 * S))
    d.polygon([pt(hx + 88, hy - 112), pt(hx + 146, hy - 140), pt(hx + 118, hy - 72)],
              fill=(244, 160, 170))
    # face
    ellipse(d, hx, hy, 138, 122, fur, INK, 7)
    ellipse(d, hx, hy + 52, 92, 72, cream)                      # muzzle blaze
    ellipse(d, hx, hy - 96, 26, 38, cream)                      # forehead stripe
    ellipse(d, hx - 96, hy + 44, 30, 20, (255, 170, 160, 200))  # blush
    ellipse(d, hx + 96, hy + 44, 30, 20, (255, 170, 160, 200))
    # happy closed eyes (arcs) + brows
    for sx in (-58, 58):
        d.arc(box(hx + sx - 30, hy - 42, hx + sx + 30, hy + 8), start=195, end=345,
              fill=INK, width=int(11 * S))
    # nose + open slurping mouth with tongue
    ellipse(d, hx, hy + 34, 27, 19, INK)
    circle(d, hx - 9, hy + 27, 7, (255, 255, 255))
    d.pieslice(box(hx - 46, hy + 40, hx + 46, hy + 122), start=8, end=172,
               fill=(122, 44, 52), outline=INK, width=int(6 * S))
    ellipse(d, hx + 6, hy + 96, 30, 20, (255, 128, 150))
    line(d, [(hx + 6, hy + 84), (hx + 6, hy + 108)], (214, 84, 104), 5)
    # helmet: ring, glass tint, shine
    glass = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(glass).ellipse(box(hx - 196, hy - 196, hx + 196, hy + 196),
                                  fill=(190, 228, 255, 42))
    layer.alpha_composite(glass)
    d.ellipse(box(hx - 196, hy - 196, hx + 196, hy + 196),
              outline=(225, 240, 252), width=int(17 * S))
    d.ellipse(box(hx - 196, hy - 196, hx + 196, hy + 196), outline=INK, width=int(5 * S))
    d.arc(box(hx - 168, hy - 178, hx + 90, hy + 60), start=110, end=215,
          fill=(255, 255, 255, 150), width=int(13 * S))
    circle(d, hx + 128, hy - 138, 13, (255, 255, 255, 220))
    # helmet collar
    d.arc(box(hx - 150, hy + 92, hx + 150, hy + 252), start=18, end=162,
          fill=trim, width=int(30 * S))
    return layer


# -------------------------------------------------------------------- ramen
def draw_ramen(img, mouth, paw):
    d = ImageDraw.Draw(img, "RGBA")
    cup_x, cup_y = 798, 706          # cup centre; rim ellipse at cup_y-96
    noodle = (255, 214, 120)
    # chopsticks from the corgi's paw down into the cup
    tip = (cup_x - 30, cup_y - 152)
    line(d, [paw, tip], (146, 92, 44), 11)
    line(d, [(paw[0] + 16, paw[1] - 22), (tip[0] + 34, tip[1] + 8)], (172, 112, 56), 11)
    # a lifted bundle of noodles hanging off the chopsticks, mid-slurp
    for i, dx in enumerate((-30, -14, 2, 18, 32)):
        pts = bezier((tip[0] + dx, tip[1] + 4),
                     (tip[0] + dx - 26, tip[1] + 92),
                     (tip[0] + dx + 30, tip[1] + 128),
                     (cup_x + dx - 6, cup_y - 84))
        line(d, pts, (232, 172, 74), 13)
        line(d, pts, noodle, 8)
    # the heroic strand travelling from the bundle to the corgi's mouth
    for dx, col, wdt in [(0, (232, 172, 74), 15), (0, noodle, 9)]:
        line(d, bezier((tip[0] - 8, tip[1] + 30), (620, 492), (520, 596), mouth), col, wdt)
    line(d, bezier((tip[0] + 12, tip[1] + 44), (640, 524), (536, 612), (mouth[0] + 8, mouth[1] + 14)),
         noodle, 7)
    # slurp motion arcs by the mouth
    for r in (34, 54):
        d.arc(box(mouth[0] - r, mouth[1] - r, mouth[0] + r, mouth[1] + r),
              start=-38, end=42, fill=(255, 255, 255, 210), width=int(7 * S))

    # cup body (tapered), stripes, label
    d.polygon([pt(cup_x - 138, cup_y - 96), pt(cup_x + 138, cup_y - 96),
               pt(cup_x + 102, cup_y + 150), pt(cup_x - 102, cup_y + 150)],
              fill=(250, 248, 244), outline=INK, width=int(7 * S))
    d.polygon([pt(cup_x - 132, cup_y - 40), pt(cup_x + 132, cup_y - 40),
               pt(cup_x + 122, cup_y + 34), pt(cup_x - 122, cup_y + 34)],
              fill=(214, 64, 69))
    d.polygon([pt(cup_x - 114, cup_y + 92), pt(cup_x + 114, cup_y + 92),
               pt(cup_x + 106, cup_y + 132), pt(cup_x - 106, cup_y + 132)],
              fill=(46, 196, 182))
    circle(d, cup_x, cup_y + 62, 40, (255, 244, 214), INK, 5)
    # little swirl logo on the label
    pts = []
    for i in range(60):
        t = i / 59
        a = t * math.tau * 2.4
        rr = 4 + t * 26
        pts.append((cup_x + math.cos(a) * rr, cup_y + 62 + math.sin(a) * rr * 0.9))
    line(d, pts, (214, 64, 69), 7)
    d.text(pt(cup_x, cup_y - 36), "ZERO-G", font=font(33), fill=(255, 255, 255), anchor="ma")
    d.text(pt(cup_x, cup_y - 2), "RAMEN", font=font(33), fill=(255, 255, 255), anchor="ma")
    # broth surface + noodle mound
    ellipse(d, cup_x, cup_y - 96, 138, 40, (255, 150, 52), INK, 7)
    ellipse(d, cup_x, cup_y - 100, 118, 31, (255, 178, 84))
    rng = random.Random(3)
    for _ in range(26):
        x = cup_x + rng.uniform(-104, 104)
        y = cup_y - 100 + rng.uniform(-20, 20) * (1 - abs(x - cup_x) / 130)
        d.arc(box(x - 22, y - 10, x + 22, y + 10), start=rng.randint(0, 180),
              end=rng.randint(200, 360), fill=noodle, width=int(7 * S))
    # toppings in the cup: egg half + narutomaki + spring onions
    ellipse(d, cup_x - 78, cup_y - 108, 34, 24, (255, 252, 244), INK, 5)
    circle(d, cup_x - 78, cup_y - 108, 15, (255, 166, 0), INK, 4)
    circle(d, cup_x + 82, cup_y - 104, 25, (255, 252, 244), INK, 5)
    pts = []
    for i in range(50):
        t = i / 49
        a = t * math.tau * 2.2
        rr = 3 + t * 17
        pts.append((cup_x + 82 + math.cos(a) * rr, cup_y - 104 + math.sin(a) * rr))
    line(d, pts, (244, 114, 164), 6)
    for _ in range(14):
        x, y = cup_x + rng.uniform(-110, 110), cup_y - 100 + rng.uniform(-22, 22)
        circle(d, x, y, 7, (74, 184, 110), (34, 120, 70), 3)


def draw_floaters(img):
    """Everything escaping into zero gravity around the cup."""
    d = ImageDraw.Draw(img, "RGBA")
    # broth droplets drifting up and away
    for x, y, r in [(646, 430, 17), (700, 372, 12), (884, 470, 15), (934, 560, 11),
                    (612, 618, 13), (958, 668, 16), (716, 300, 10), (560, 392, 11),
                    (900, 356, 9), (668, 700, 10)]:
        droplet(d, x, y, r)
    # a whole escaped noodle spiral, floating free
    pts = []
    for i in range(90):
        t = i / 89
        a = t * math.tau * 3.2
        rr = 8 + t * 44
        pts.append((150 + math.cos(a) * rr, 812 + math.sin(a) * rr * 0.82))
    line(d, pts, (232, 172, 74), 13)
    line(d, pts, (255, 214, 120), 8)
    droplet(d, 150, 812, 13)
    # escaped egg + narutomaki + spring-onion rings
    ellipse(d, 545, 922, 40, 29, (255, 252, 244), INK, 5)
    circle(d, 545, 922, 17, (255, 166, 0), INK, 4)
    circle(d, 936, 828, 30, (255, 252, 244), INK, 5)
    pts = []
    for i in range(50):
        t = i / 49
        a = t * math.tau * 2.2
        rr = 3 + t * 20
        pts.append((936 + math.cos(a) * rr, 828 + math.sin(a) * rr))
    line(d, pts, (244, 114, 164), 7)
    for x, y in [(520, 856), (566, 812), (478, 902), (852, 902), (210, 700)]:
        circle(d, x, y, 12, (150, 230, 170), (34, 120, 70), 5)
        circle(d, x, y, 5, (235, 255, 240))
    # a runaway spoon
    line(d, [(96, 560), (150, 616)], (196, 216, 235), 13)
    ellipse(d, 166, 634, 27, 19, (225, 240, 252), INK, 5)
    ellipse(d, 160, 628, 13, 8, (255, 255, 255))
    # steam curls that forgot which way is up
    for x, y, flip in [(688, 528, 1), (912, 528, -1)]:
        pts = bezier((x, y), (x + 34 * flip, y - 44), (x - 30 * flip, y - 76), (x + 8 * flip, y - 118))
        line(d, pts, (255, 255, 255, 140), 8)
    # sparkles to sell the sparkle in the corgi's eye
    star(d, 96, 120, 20)
    star(d, 392, 96, 14)
    star(d, 560, 170, 11)


def main():
    img = Image.new("RGBA", (W, H), (24, 52, 86, 255))
    draw_background(img)
    draw_window(img)
    # corgi drifts diagonally, head upper-left, paw reaching right
    corgi = draw_corgi().rotate(11, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(corgi, (int(-150 * S), int(138 * S)))
    # mouth / paw positions after the rotation above (tuned by eye)
    draw_ramen(img, mouth=(375, 550), paw=(683, 500))
    draw_floaters(img)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    img.convert("RGB").resize((1024, 1024), Image.LANCZOS).save(out, optimize=True)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
