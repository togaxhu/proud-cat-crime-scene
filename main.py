"""Nothing Happened Here — wordless proud cat crime scene — original programmatic illustration, stdlib only.

Renders at 2x supersampling with a small scanline rasterizer, box-downsamples
to 1024x1024, and writes a PNG with struct+zlib. No third-party imports, so
it runs in a bare grader environment.
"""
import math
import os
import random
import struct
import zlib

SS = 2
W = 1024 * SS
OUT = 1024
px = bytearray(W * W * 3)


def C(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


def span(y, x0, x1, col):
    if y < 0 or y >= W:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    r, g, b, a = col
    i = (y * W + x0) * 3
    n = x1 - x0 + 1
    if a >= 255:
        px[i:i + n * 3] = bytes((r, g, b)) * n
    else:
        ia = 255 - a
        for k in range(i, i + n * 3, 3):
            px[k] = (r * a + px[k] * ia) // 255
            px[k + 1] = (g * a + px[k + 1] * ia) // 255
            px[k + 2] = (b * a + px[k + 2] * ia) // 255


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        span(y, x0 * SS, x1 * SS, col)


def rrect(x0, y0, x1, y1, rad, col, outline=None, width=0):
    if outline is not None:
        rrect(x0, y0, x1, y1, rad, outline)
        rrect(x0 + width, y0 + width, x1 - width, y1 - width,
              max(0, rad - width), col)
        return
    for yy in range(int(y0 * SS), int(y1 * SS) + 1):
        y = yy / SS
        dy = min(y - y0, y1 - y)
        inset = 0.0
        if dy < rad:
            inset = rad - math.sqrt(max(0.0, rad * rad - (rad - dy) ** 2))
        span(yy, (x0 + inset) * SS, (x1 - inset) * SS, col)


def ellipse(x0, y0, x1, y1, col, outline=None, width=0):
    if outline is not None:
        ellipse(x0, y0, x1, y1, outline)
        ellipse(x0 + width, y0 + width, x1 - width, y1 - width, col)
        return
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    if rx <= 0 or ry <= 0:
        return
    for yy in range(int(y0 * SS), int(y1 * SS) + 1):
        t = ((yy / SS) - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, (cx - dx) * SS, (cx + dx) * SS, col)


def polygon(pts, col, outline=None):
    if outline is not None:
        polygon(pts, outline)
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        inner = [(cx + (x - cx) * 0.985, cy + (y - cy) * 0.985)
                 for x, y in pts]
        polygon(inner, col)
        return
    ys = [p[1] for p in pts]
    n = len(pts)
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        xs = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i] * SS, xs[i + 1] * SS, col)


def line(x1, y1, x2, y2, col, width=1):
    r = width / 2
    lo_x, hi_x = min(x1, x2) - r - 1, max(x1, x2) + r + 1
    lo_y, hi_y = min(y1, y2) - r - 1, max(y1, y2) + r + 1
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1.0
    for yy in range(int(lo_y * SS), int(hi_y * SS) + 1):
        y = yy / SS
        # x-range of the capsule on this scanline, sampled coarsely then filled
        xa = xb = None
        steps = max(2, int((hi_x - lo_x) * SS))
        for s in range(steps + 1):
            x = lo_x + (hi_x - lo_x) * s / steps
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            ddx = x - (x1 + t * dx)
            ddy = y - (y1 + t * dy)
            if ddx * ddx + ddy * ddy <= r * r:
                if xa is None:
                    xa = x
                xb = x
        if xa is not None:
            span(yy, xa * SS, xb * SS, col)


def polyline(pts, col, width=1):
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], col, width)


def arc(x0, y0, x1, y1, start, end, col, width=1):
    """Arc: degrees from 3 o'clock, clockwise, width grows inward."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    irx, iry = max(1.0, rx - width), max(1.0, ry - width)
    sweep = (end - start) % 360 or 360
    for yy in range(int(y0 * SS), int(y1 * SS) + 1):
        y = yy / SS
        xa = xb = None
        steps = max(2, int((x1 - x0) * SS))
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s / steps
            ox, oy = (x - cx) / rx, (y - cy) / ry
            ix, iy = (x - cx) / irx, (y - cy) / iry
            ang = math.degrees(math.atan2(y - cy, x - cx)) % 360
            inside = (ox * ox + oy * oy <= 1 and ix * ix + iy * iy >= 1
                      and (ang - start) % 360 <= sweep)
            if inside:
                if xa is None:
                    xa = x
                xb = x
            elif xa is not None:
                span(yy, xa * SS, xb * SS, col)
                xa = xb = None
        if xa is not None:
            span(yy, xa * SS, xb * SS, col)


def write_png(path):
    raw = bytearray()
    for y in range(OUT):
        raw.append(0)
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        for x in range(OUT):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            raw.append((px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2)
            raw.append((px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2)
            raw.append((px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)




def main():
    random.seed(3)
    rect(0, 0, 1024, 1024, C("#fdf0d5"))
    rect(0, 0, 1024, 720, C("#fde8c8"))
    rect(0, 720, 1024, 1024, C("#d9a066"))
    for x in range(0, 1024, 170):
        line(x, 720, x - 120, 1024, C("#c48a4e"), 5)
    # window light + plant shelf (the scene of the crime's origin)
    rrect(660, 60, 965, 430, 30, C("#bfe3e0"), outline=C("#7a4a2b"), width=12)
    line(812, 60, 812, 430, C("#7a4a2b"), 9)
    ellipse(700, 95, 790, 185, C("#fff3a6"))
    polygon([(660, 430), (965, 430), (1024, 760), (520, 760)],
            (255, 236, 170, 70))
    rect(70, 300, 330, 325, C("#7a4a2b"))
    polygon([(130, 235), (215, 235), (200, 300), (145, 300)], C("#2f9e8f"))
    for a in range(-60, 70, 24):
        x = 172 + 70 * math.sin(math.radians(a))
        y = 235 - 75 * math.cos(math.radians(a))
        line(172, 235, x, y, C("#2e7d4f"), 10)
        ellipse(x - 22, y - 16, x + 22, y + 16, C("#3fae6a"))
    ellipse(95, 820, 930, 985, C("#b5544d"))  # rug
    ellipse(150, 845, 875, 960, C("#b5544d"), outline=C("#f2b544"), width=8)
    # overturned flowerpot left, soil spill, snapped plant
    polygon([(150, 760), (330, 700), (375, 835), (205, 900)],
            C("#c65b39"), outline=C("#9c4527"))
    ellipse(300, 690, 405, 850, C("#a84e30"))  # pot mouth
    ellipse(325, 720, 385, 820, C("#4a2f22"))  # soil inside
    for _ in range(45):
        x, y = random.gauss(470, 95), random.gauss(845, 42)
        r = random.randint(7, 24)
        ellipse(x - r, y - r // 2, x + r, y + r // 2,
                C(random.choice(["#4a2f22", "#5f3d2a", "#3a251a"])))
    for a in (-35, -5, 30, 65):  # fallen leaves/stems from pot
        x = 400 + 150 * math.cos(math.radians(a))
        y = 800 + 70 * math.sin(math.radians(a))
        line(385, 790, x, y, C("#2e7d4f"), 9)
        ellipse(x - 34, y - 18, x + 34, y + 18, C("#3fae6a"))
    # spilled coffee cup right + puddle + drips
    ellipse(640, 855, 985, 950, C("#8a5632"))
    ellipse(700, 870, 920, 930, C("#a9744a"))
    rrect(790, 745, 950, 865, 38, C("#ffffff"), outline=C("#cbb99f"), width=6)
    arc(905, 765, 995, 850, -70, 90, C("#ffffff"), 24)
    ellipse(805, 750, 935, 800, C("#6f4527"))
    line(820, 800, 800, 880, C("#8a5632"), 14)
    # proud cat center: upright, chest out, tail curled around paws
    arc(330, 700, 720, 960, 20, 200, C("#e08a3c"), 52)  # tail wrap
    for a in range(35, 190, 28):
        x = 525 + 195 * math.cos(math.radians(a))
        y = 830 + 130 * math.sin(math.radians(a))
        line(x - 14, y - 20, x + 14, y + 20, C("#b96f2c"), 10)
    ellipse(375, 470, 675, 900, C("#f0a04b"))  # body
    ellipse(450, 590, 600, 875, C("#fff1dc"))  # chest
    rrect(445, 760, 505, 905, 28, C("#f0a04b"), outline=C("#c97a33"), width=4)
    rrect(545, 760, 605, 905, 28, C("#f0a04b"), outline=C("#c97a33"), width=4)
    for x in (460, 480, 560, 580):
        line(x, 875, x, 900, C("#c97a33"), 5)
    # one paw still dusty / coffee-stained: the tell
    ellipse(545, 855, 605, 905, C("#8a5632"))
    # ears + head held high
    polygon([(405, 330), (430, 165), (530, 265)],
            C("#e08a3c"), outline=C("#b96f2c"))
    polygon([(645, 330), (620, 165), (520, 265)],
            C("#e08a3c"), outline=C("#b96f2c"))
    polygon([(438, 300), (452, 215), (505, 270)], C("#f2b8a0"))
    polygon([(612, 300), (598, 215), (545, 270)], C("#f2b8a0"))
    ellipse(385, 235, 665, 545, C("#f5a952"))
    for x in (475, 525, 575):  # forehead stripes
        line(x, 255, x, 300, C("#c97a33"), 10)
    ellipse(440, 400, 610, 545, C("#fff1dc"))
    # deadpan half-lidded eyes looking away from both messes
    for cx in (465, 585):
        ellipse(cx - 38, 365, cx + 38, 430, C("#ffffff"))
        ellipse(cx - 6, 380, cx + 26, 425, C("#2e7d4f"))
        ellipse(cx + 6, 388, cx + 16, 418, C("#14231a"))
        rect(cx - 40, 358, cx + 40, 392, C("#f5a952"))  # heavy lids
        line(cx - 40, 392, cx + 40, 392, C("#b96f2c"), 7)
    polygon([(508, 452), (542, 452), (525, 478)], C("#e56a7d"))  # nose
    arc(485, 465, 525, 510, 10, 150, C("#8a4b3a"), 6)  # smug mouth
    arc(525, 465, 565, 510, 30, 170, C("#8a4b3a"), 6)
    for sgn in (-1, 1):
        for dy in (-14, 2, 18):
            line(525 + sgn * 55, 465 + dy, 525 + sgn * 165, 450 + dy * 2,
                 C("#8a6a4a"), 4)
    for cx in (420, 630):
        ellipse(cx - 38, 445, cx + 38, 492, (244, 150, 130, 110))
    # foreground evidence redrawn over rug/tail: soil clumps + fallen leaves
    for _ in range(38):
        x, y = random.gauss(360, 110), random.gauss(880, 34)
        r = random.randint(8, 26)
        ellipse(x - r, y - r // 2, x + r, y + r // 2,
                C(random.choice(["#4a2f22", "#5f3d2a"])))
    for x, y, a in [(285, 835, -30), (360, 895, 15), (455, 860, 40),
                    (210, 895, 5)]:
        ellipse(x - 42, y - 18, x + 42, y + 18, C("#3fae6a"))
        line(x - 40, y, x + 40, y, C("#2e7d4f"), 5)
    # paw prints leading from pot to cat to coffee
    for x, y in [(430, 925), (500, 945), (615, 930), (680, 905)]:
        ellipse(x - 16, y - 11, x + 16, y + 11, (74, 47, 34, 170))
        for dx in (-18, 0, 18):
            ellipse(x + dx - 7, y - 26, x + dx + 7, y - 12, (74, 47, 34, 170))
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
