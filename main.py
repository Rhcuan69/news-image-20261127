#!/usr/bin/env python3
"""News-image entry for make.fun bounty news-image-20261127.

Draws a newspaper front page summing up the world news of
Friday 27 November 2026, using only the Python standard library.
Writes one deterministic 1024x1024 PNG to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png).

All stories were first reported on 27 November 2026 (or, where
noted, announced late on 26 November and carried in the morning
papers of 27 November):
  - New Zealand: the final count of the 7 November election
    leaves PM Christopher Luxon's coalition on 65 of 130 seats,
    one short of a majority; the centrist Opportunity Party,
    with 7 seats, holds the balance of power (Reuters, BBC).
  - Gulf: the Saudi-led coalition says it destroyed 50 Houthi
    military targets in Sanaa, Hodeidah and Saada, after the
    Houthi strike on the Jazan refinery (announced Thu evening,
    reported Fri 27 Nov).
  - United States: President Trump says he told Vladimir Putin
    to pull back all military aggression in Europe, hoping for
    a quick Russia-Ukraine deal (Truth Social, Thanksgiving Day;
    carried Fri 27 Nov).
  - Health: Ebola cases in DR Congo pass 12,000 as responders
    struggle to contain the outbreak (reported Fri 27 Nov).
  - Europe: the EU rejects a proposed US tariff plan aimed at
    industrial overcapacity (reported Fri 27 Nov).
  - Ukraine: President Zelensky warns Russia is preparing a
    new mass strike on Ukraine's energy grid (reported Fri
    27 Nov).
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (250, 246, 236)
INK = (20, 20, 20)
RED = (166, 30, 34)
NAVY = (30, 58, 95)
GOLD = (176, 124, 18)
SKY = (178, 208, 228)
GREY = (96, 96, 96)
PALE = (214, 208, 194)
WHITE = (255, 255, 255)
GREEN = (46, 110, 62)

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, "1" = ink.
GLYPHS = {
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
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "•": ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
    "—": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
}

STEP = 6  # glyph advance in font units


def text_width(text, scale):
    return len(text) * STEP * scale - scale


def wrap(text, max_w, scale):
    """Greedy word wrap; returns lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# -------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))
        self.clip = None

    def set(self, x, y, color):
        if self.clip is not None:
            cx0, cy0, cx1, cy1 = self.clip
            if not (cx0 <= x < cx1 and cy0 <= y < cy1):
                return
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            for xx in range(cx - dx, cx + dx + 1):
                self.set(xx, cy + dy, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for dy in range(-ry, ry + 1):
            dx = int(rx * (1 - (dy * dy) / (ry * ry)) ** 0.5)
            for xx in range(cx - dx, cx + dx + 1):
                self.set(xx, cy + dy, color)

    def poly(self, points, color):
        """Scanline fill of a simple polygon."""
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for xx in range(int(xs[i]), int(xs[i + 1]) + 1):
                    self.set(xx, y, color)

    def text(self, s, x, y, scale, color):
        cx = x
        for ch in s:
            glyph = GLYPHS.get(ch, GLYPHS[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += STEP * scale
        return cx

    def text_center(self, s, cx, y, scale, color):
        x = cx - text_width(s, scale) // 2
        return self.text(s, x, y, scale, color)


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        c += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# --------------------------------------------------------- illustrations --
def draw_parliament(cv, x, y, w, h):
    """Parliament house with a ballot box and a hung-parliament chart."""
    cv.clip = (x, y, x + w, y + h)
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 64, y + 40, 26, (255, 214, 120))  # sun
    # lawn
    cv.rect(x, y + h - 46, w, 46, (110, 160, 100))
    # parliament building: base + dome + flag
    bx = x + 40
    by = y + h - 46
    cv.rect(bx, by - 120, 200, 120, (232, 226, 210))
    cv.ellipse(bx + 100, by - 128, 50, 34, (200, 192, 172))
    cv.rect(bx - 10, by - 128, 48, 10, INK)
    cv.rect(bx + 162, by - 128, 48, 10, INK)
    cv.rect(bx + 98, by - 196, 4, 34, INK)
    cv.poly([(bx + 102, by - 196), (bx + 132, by - 188),
             (bx + 102, by - 180)], RED)
    # columns
    for cx in range(bx + 16, bx + 190, 34):
        cv.rect(cx, by - 108, 12, 108, INK)
    # ballot box, right side
    qx, qy = x + 268, by - 66
    cv.rect(qx, qy, 76, 66, NAVY)
    cv.rect(qx + 8, qy - 10, 60, 10, WHITE)
    cv.rect(qx + 30, qy - 16, 16, 8, WHITE)
    # ballot paper going in
    cv.poly([(qx + 34, qy - 40), (qx + 52, qy - 40), (qx + 52, qy - 14),
             (qx + 34, qy - 14)], WHITE)
    cv.line(qx + 38, qy - 32, qx + 48, qy - 32, RED)
    cv.line(qx + 38, qy - 26, qx + 48, qy - 26, RED)
    cv.text("65", qx + 18, qy + 14, 3, WHITE)
    cv.text("NEED 66", qx + 12, qy + 44, 1, (255, 214, 120))
    cv.clip = None


def draw_jets(cv, x, y, w, h):
    """Two jets over desert dunes, with a distant blast plume."""
    cv.clip = (x, y, x + w, y + h)
    cv.rect(x, y, w, h, (224, 178, 130))
    cv.circle(x + w - 56, y + 30, 22, (255, 220, 140))  # sun
    # dunes
    cv.ellipse(x + 90, y + h + 30, 190, 46, (196, 148, 100))
    cv.ellipse(x + w - 60, y + h + 44, 200, 52, (178, 132, 88))
    # blast plume on the horizon
    px, py = x + 330, y + h - 40
    for cx, cy, r, c in ((px, py - 26, 22, (70, 70, 70)),
                         (px + 18, py - 40, 26, (90, 90, 90)),
                         (px + 40, py - 24, 18, (70, 70, 70))):
        cv.circle(cx, cy, r, c)
    cv.poly([(px + 6, py - 6), (px + 18, py - 28), (px + 30, py - 6)],
            (255, 140, 20))
    # jets: chunky swept-wing silhouettes with tail fins
    for jx, jy in ((x + 60, y + 20), (x + 180, y + 44)):
        cv.rect(jx, jy + 4, 56, 10, INK)          # fuselage
        cv.poly([(jx + 8, jy + 14), (jx + 26, jy + 14),
                 (jx + 34, jy + 26), (jx + 18, jy + 26)], INK)  # wing
        cv.poly([(jx + 40, jy + 4), (jx + 52, jy - 6),
                 (jx + 56, jy + 4)], INK)         # tail fin
        cv.poly([(jx + 56, jy + 4), (jx + 70, jy + 7),
                 (jx + 56, jy + 14)], (255, 140, 20))  # afterburner
    cv.clip = None


def draw_flags(cv, x, y, w, h):
    """Two crossed flagpoles: US stars-and-stripes and a plain red banner."""
    cv.clip = (x, y, x + w, y + h)
    cv.rect(x, y, w, h, SKY)
    # ground
    cv.rect(x, y + h - 18, w, 18, (110, 160, 100))
    # left pole + US flag
    fx, fy = x + 60, y + 14
    cv.rect(fx, fy, 5, y + h - 18 - fy, INK)
    cv.rect(fx + 5, fy, 150, 54, WHITE)
    for i in range(7):
        if i % 2 == 0:
            cv.rect(fx + 5, fy + i * 8, 150, 8, RED)
    cv.rect(fx + 5, fy, 62, 30, NAVY)
    for sx in range(6):
        for sy in range(3):
            cv.rect(fx + 10 + sx * 10, fy + 5 + sy * 9, 3, 3, WHITE)
    # right pole + red banner flag
    gx, gy = x + w - 120, y + 14
    cv.rect(gx, gy, 5, y + h - 18 - gy, INK)
    cv.poly([(gx + 5, gy), (gx + 105, gy + 12), (gx + 5, gy + 54)],
            (196, 40, 44))
    cv.circle(gx + 34, gy + 24, 10, (255, 214, 120))
    # small globe between the poles, clear of the US flag
    gx0, gy0 = x + w // 2 + 26, y + 36
    cv.circle(gx0, gy0, 20, (52, 110, 190))
    cv.ellipse(gx0 - 8, gy0 - 6, 8, 6, (70, 150, 90))
    cv.ellipse(gx0 + 4, gy0 + 6, 7, 5, (70, 150, 90))
    cv.clip = None


# -------------------------------------------------------------- layout ----
def body_lines(cv, text, x, y, max_w, scale, color, leading=6):
    lines = wrap(text, max_w, scale)
    for ln in lines:
        cv.text(ln, x, y, scale, color)
        y += 7 * scale + leading
    return y


def story_block(cv, x, y, w, kicker, headline, body, kcolor=NAVY,
                hscale=3, bscale=2, leading=6):
    cv.text(kicker, x, y, 2, kcolor)
    y += 20
    for ln in wrap(headline, w, hscale):
        cv.text(ln, x, y, hscale, INK)
        y += 7 * hscale + 4
    y += 4
    return body_lines(cv, body, x, y, w, bscale, INK, leading)


def main():
    cv = Canvas(W, H, PAPER)

    # top rule + masthead
    cv.rect(0, 0, W, 10, INK)
    cv.text_center("THE WORLD TODAY", W // 2, 22, 7, INK)
    cv.text_center("FRIDAY 27 NOVEMBER 2026", W // 2, 78, 4, RED)
    cv.rect(32, 108, W - 64, 3, INK)
    cv.rect(32, 114, W - 64, 1, INK)

    # ---- hero: New Zealand -------------------------------------------
    hx, hy, hw = 32, 126, 560
    cv.text("NEW ZEALAND", hx, hy, 2, NAVY)
    hy += 22
    for ln in wrap("LUXON ONE SEAT SHORT AS FINAL COUNT HANDS POWER TO OPPORTUNITY", hw, 4):
        cv.text(ln, hx, hy, 4, INK)
        hy += 7 * 4 + 5
    hy += 6
    cv.text("65 OF 130 SEATS: COALITION NEEDS CENTRIST DEAL", hx, hy, 2, RED)
    hy += 26
    body_lines(
        cv,
        "THE FINAL COUNT OF THE 7 NOVEMBER ELECTION LEAVES PRIME "
        "MINISTER CHRISTOPHER LUXON'S COALITION ONE SEAT SHORT OF A "
        "MAJORITY. THE CENTRIST OPPORTUNITY PARTY, WITH SEVEN SEATS "
        "AND LED BY QIULAE WONG, NOW HOLDS THE BALANCE OF POWER AND "
        "WILL NEGOTIATE WITH NATIONAL FIRST.",
        hx, hy, hw, 2, INK)
    draw_parliament(cv, 620, 126, 372, 304)

    cv.rect(32, 438, W - 64, 3, INK)

    # ---- row 2: Gulf + Trump -----------------------------------------
    y2 = 456
    col_w = 466
    draw_jets(cv, 32, y2, col_w, 84)
    story_block(cv, 32, y2 + 92, col_w, "GULF",
                "SAUDI COALITION SAYS IT HIT 50 HOUTHI TARGETS",
                "THE SAUDI-LED COALITION SAYS IT DESTROYED 50 HOUTHI "
                "MILITARY TARGETS IN SANAA, HODEIDAH AND SAADA AFTER "
                "THE STRIKE ON THE JAZAN REFINERY.")
    draw_flags(cv, 526, y2, col_w, 84)
    story_block(cv, 526, y2 + 92, col_w, "UNITED STATES",
                "TRUMP TELLS PUTIN TO PULL BACK IN EUROPE",
                "PRESIDENT TRUMP SAYS HE TOLD VLADIMIR PUTIN TO PULL "
                "BACK ALL MILITARY AGGRESSION IN EUROPE, HOPING FOR A "
                "QUICK DEAL TO END THE WAR IN UKRAINE.")

    cv.rect(32, 708, W - 64, 3, INK)

    # ---- row 3: three stories ----------------------------------------
    y3 = 726
    cw = 304
    xs = (32, 360, 688)
    # Ebola
    cv.rect(xs[0], y3, cw, 30, GREEN)
    cv.text_center("12,000+ CASES", xs[0] + cw // 2, y3 + 8, 2, WHITE)
    story_block(cv, xs[0], y3 + 42, cw, "HEALTH",
                "EBOLA CASES IN CONGO PASS 12,000",
                "THE OUTBREAK IN DR CONGO TOPS 12,000 CASES AS "
                "RESPONDERS STRUGGLE TO CONTAIN IT AND REACH CUT-OFF "
                "AREAS.", hscale=2, leading=4)
    # EU tariffs
    cv.rect(xs[1], y3, cw, 30, NAVY)
    cv.text_center("TRADE ROW", xs[1] + cw // 2, y3 + 8, 2, WHITE)
    story_block(cv, xs[1], y3 + 42, cw, "EUROPE",
                "EU REJECTS US TARIFF PLAN",
                "THE EUROPEAN UNION REJECTS A PROPOSED US TARIFF PLAN "
                "AIMED AT INDUSTRIAL OVERCAPACITY, AS TRADE TENSIONS "
                "WITH WASHINGTON GROW.", hscale=2, leading=4)
    # Ukraine warning
    cv.rect(xs[2], y3, cw, 30, RED)
    cv.text_center("POWER GRID", xs[2] + cw // 2, y3 + 8, 2, WHITE)
    story_block(cv, xs[2], y3 + 42, cw, "UKRAINE",
                "ZELENSKY WARNS OF NEW MASS STRIKE",
                "PRESIDENT ZELENSKY WARNS RUSSIA IS PREPARING ANOTHER "
                "MASS ATTACK ON UKRAINE'S ENERGY GRID AS WINTER BITES.",
                hscale=2, leading=4)
    # vertical dividers between the three columns
    cv.vline(344, y3, 200, PALE)
    cv.vline(672, y3, 200, PALE)

    # ---- ticker -------------------------------------------------------
    ty = 936
    cv.rect(0, ty, W, 64, NAVY)
    ticker = ("ALSO TODAY:  US DELAYS EUROPE TROOP REVIEW  •  MERZ "
              "OPPOSES EU BUDGET PLAN  •  THAILAND REFINERY FIRE "
              "FORCES SHUTDOWN")
    y = ty + 10
    for ln in wrap(ticker, W - 48, 2):
        cv.text(ln, 24, y, 2, WHITE)
        y += 7 * 2 + 6

    cv.text_center("THE WORLD TODAY  •  FRIDAY 27 NOVEMBER 2026",
                   W // 2, 1008, 1, GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(cv))
    print("wrote", path)


if __name__ == "__main__":
    main()
