#!/usr/bin/env python3
"""The World Today - front page for Friday 27 November 2026.

A pure-stdlib newspaper front page: this program draws the page pixel by
pixel (own tiny canvas + own stroke font, no third-party packages, no
network, no timestamps) and writes entry.png, 1024x1024, into the directory
named by MAKEFUN_OUTPUT_DIR (default "out"). Two runs produce
byte-identical output.
"""

import os
import struct
import zlib

PAGE_W = 1024
PAGE_H = 1024

PAPER = (250, 247, 238)
INK = (24, 24, 22)
RED = (148, 28, 28)
GREY = (110, 108, 100)
LIGHT = (232, 229, 220)

# ---------------------------------------------------------------- canvas

class Sheet:
    """A flat RGB canvas with a clipped-pixel counter (debug aid)."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.buf = bytearray(width * height * 3)
        self.clipped = 0

    def paint(self, colour):
        r, g, b = colour
        self.buf[:] = bytes((r, g, b)) * (self.width * self.height)

    def put(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.buf[i] = colour[0]
            self.buf[i + 1] = colour[1]
            self.buf[i + 2] = colour[2]
        else:
            self.clipped += 1

    def blob(self, cx, cy, colour, weight):
        half = weight // 2
        for yy in range(cy - half, cy - half + weight):
            for xx in range(cx - half, cx - half + weight):
                self.put(xx, yy, colour)

    def stroke(self, x0, y0, x1, y1, colour, weight):
        """Bresenham line with a square brush."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.blob(x, y, colour, weight)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def hline(self, x0, x1, y, colour, weight=1):
        for xx in range(x0, x1 + 1):
            self.blob(xx, y, colour, weight)

    def vline(self, x, y0, y1, colour, weight=1):
        for yy in range(y0, y1 + 1):
            self.blob(x, yy, colour, weight)

    def fill(self, x0, y0, x1, y1, colour):
        for yy in range(y0, y1 + 1):
            base = (yy * self.width + x0) * 3
            span = (x1 - x0 + 1) * 3
            self.buf[base:base + span] = bytes(colour) * (x1 - x0 + 1)

    def frame(self, x0, y0, x1, y1, colour, weight=1):
        self.hline(x0, x1, y0, colour, weight)
        self.hline(x0, x1, y1, colour, weight)
        self.vline(x0, y0, y1, colour, weight)
        self.vline(x1, y0, y1, colour, weight)


# ------------------------------------------------------- stroke font
# Each glyph is a tuple of polylines; a polyline is a tuple of (x, y)
# points on a 5-wide, 8-tall grid (x 0..4, y 0..7). Capitals use rows
# 0..6, lower-case x-height rows 2..6, descenders reach row 7.

GLYPHS = {
    "A": (((0, 6), (2, 0), (4, 6)), ((1, 4), (3, 4))),
    "B": (((0, 0), (0, 6)), ((0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)),
          ((0, 3), (3, 3), (4, 4), (4, 5), (3, 6), (0, 6))),
    "C": (((4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5)),),
    "D": (((0, 0), (0, 6), (3, 6), (4, 5), (4, 1), (3, 0), (0, 0)),),
    "E": (((4, 0), (0, 0), (0, 6), (4, 6)), ((0, 3), (3, 3))),
    "F": (((4, 0), (0, 0), (0, 6)), ((0, 3), (3, 3))),
    "G": (((4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5),
           (4, 3), (2, 3)),),
    "H": (((0, 0), (0, 6)), ((4, 0), (4, 6)), ((0, 3), (4, 3))),
    "I": (((0, 0), (4, 0)), ((2, 0), (2, 6)), ((0, 6), (4, 6))),
    "J": (((4, 0), (4, 5), (3, 6), (1, 6), (0, 5)),),
    "K": (((0, 0), (0, 6)), ((4, 0), (0, 3), (4, 6))),
    "L": (((0, 0), (0, 6), (4, 6)),),
    "M": (((0, 6), (0, 0), (2, 3), (4, 0), (4, 6)),),
    "N": (((0, 6), (0, 0), (4, 6), (4, 0)),),
    "O": (((1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)),),
    "P": (((0, 6), (0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)),),
    "Q": (((1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)),
          ((3, 4), (4, 6))),
    "R": (((0, 6), (0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)), ((2, 3), (4, 6))),
    "S": (((4, 1), (3, 0), (1, 0), (0, 1), (0, 2), (1, 3), (3, 3), (4, 4),
           (4, 5), (3, 6), (1, 6), (0, 5)),),
    "T": (((0, 0), (4, 0)), ((2, 0), (2, 6))),
    "U": (((0, 0), (0, 5), (1, 6), (3, 6), (4, 5), (4, 0)),),
    "V": (((0, 0), (2, 6), (4, 0)),),
    "W": (((0, 0), (1, 6), (2, 3), (3, 6), (4, 0)),),
    "X": (((0, 0), (4, 6)), ((4, 0), (0, 6))),
    "Y": (((0, 0), (2, 3), (4, 0)), ((2, 3), (2, 6))),
    "Z": (((0, 0), (4, 0), (0, 6), (4, 6)),),
    "a": (((0, 3), (1, 2), (3, 2), (4, 3), (4, 6), (1, 6), (0, 5), (0, 3)),
          ((4, 2), (4, 6)), ((0, 4), (2, 4))),
    "b": (((0, 0), (0, 6)), ((0, 2), (3, 2), (4, 3), (4, 5), (3, 6), (0, 6))),
    "c": (((4, 3), (3, 2), (1, 2), (0, 3), (0, 5), (1, 6), (3, 6), (4, 5)),),
    "d": (((4, 0), (4, 6)), ((4, 2), (1, 2), (0, 3), (0, 5), (1, 6), (3, 6))),
    "e": (((4, 3), (3, 2), (1, 2), (0, 3), (0, 5), (1, 6), (3, 6), (4, 5)),
          ((0, 4), (3, 4))),
    "f": (((3, 0), (2, 0), (1, 1), (1, 6)), ((0, 3), (3, 3))),
    "g": (((0, 2), (3, 2), (4, 3), (4, 6), (3, 7), (1, 7)),
          ((0, 2), (0, 5), (1, 6), (3, 6), (4, 5))),
    "h": (((0, 0), (0, 6)), ((0, 3), (1, 2), (3, 2), (4, 3), (4, 6))),
    "i": (((2, 2), (2, 6)), ((2, 0),)),
    "j": (((3, 2), (3, 6), (2, 7), (1, 7)), ((3, 0),)),
    "k": (((0, 0), (0, 6)), ((4, 2), (0, 4), (4, 6))),
    "l": (((2, 0), (2, 6)),),
    "m": (((0, 6), (0, 2), (1, 2), (2, 3), (2, 6)), ((2, 3), (3, 2), (4, 3), (4, 6))),
    "n": (((0, 6), (0, 2), (1, 2), (3, 2), (4, 3), (4, 6)),),
    "o": (((1, 2), (3, 2), (4, 3), (4, 5), (3, 6), (1, 6), (0, 5), (0, 3), (1, 2)),),
    "p": (((0, 2), (0, 7)), ((0, 2), (3, 2), (4, 3), (4, 5), (3, 6), (0, 6))),
    "q": (((4, 2), (4, 7)), ((4, 2), (1, 2), (0, 3), (0, 5), (1, 6), (3, 6), (4, 5))),
    "r": (((0, 6), (0, 2)), ((0, 2), (2, 2), (3, 3))),
    "s": (((4, 3), (3, 2), (1, 2), (0, 3), (1, 4), (3, 4), (4, 5), (4, 6),
           (3, 6), (1, 6), (0, 5)),),
    "t": (((2, 0), (2, 6), (1, 6), (3, 6)), ((0, 2), (4, 2))),
    "u": (((0, 2), (0, 5), (1, 6), (3, 6), (4, 5), (4, 2)),),
    "v": (((0, 2), (2, 6), (4, 2)),),
    "w": (((0, 2), (1, 6), (2, 4), (3, 6), (4, 2)),),
    "x": (((0, 2), (4, 6)), ((4, 2), (0, 6))),
    "y": (((0, 2), (2, 6), (4, 2)), ((2, 6), (2, 7))),
    "z": (((0, 2), (4, 2), (0, 6), (4, 6)),),
    "0": (((1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)),),
    "1": (((1, 1), (2, 0), (2, 6)), ((0, 6), (4, 6))),
    "2": (((0, 1), (1, 0), (3, 0), (4, 1), (4, 2), (0, 6), (4, 6)),),
    "3": (((0, 1), (1, 0), (3, 0), (4, 1), (4, 2), (3, 3)),
          ((3, 3), (4, 4), (4, 5), (3, 6), (1, 6), (0, 5))),
    "4": (((0, 0), (0, 3), (4, 3)), ((3, 0), (3, 6))),
    "5": (((4, 0), (0, 0), (0, 3), (3, 3), (4, 4), (4, 5), (3, 6), (0, 6)),),
    "6": (((4, 0), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5),
           (4, 3), (3, 2), (0, 3)),),
    "7": (((0, 0), (4, 0), (2, 6)),),
    "8": (((1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (1, 3), (0, 2), (0, 1), (1, 0)),
          ((1, 3), (3, 3), (4, 4), (4, 5), (3, 6), (1, 6), (0, 5), (0, 4), (1, 3))),
    "9": (((0, 3), (1, 2), (3, 2), (4, 3), (4, 5), (3, 6), (1, 6), (0, 5)),
          ((4, 3), (4, 1), (3, 0), (1, 0), (0, 1), (0, 3))),
    " ": (),
    ".": (((2, 6),),),
    ",": (((2, 6), (1, 7)),),
    ":": (((2, 1),), ((2, 5),)),
    ";": (((2, 1),), ((2, 5), (1, 7))),
    "'": (((2, 0), (2, 2)),),
    '"': (((1, 0), (1, 2)), ((3, 0), (3, 2))),
    "!": (((2, 0), (2, 4)), ((2, 6),)),
    "?": (((1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (2, 3)), ((2, 6),)),
    "-": (((0, 3), (4, 3)),),
    "(": (((3, 0), (2, 1), (1, 3), (2, 5), (3, 6)),),
    ")": (((1, 0), (2, 1), (3, 3), (2, 5), (1, 6)),),
    "/": (((4, 6), (0, 0)),),
    "&": (((4, 0), (0, 6)), ((1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)),
          ((0, 3), (0, 5), (1, 6), (3, 6), (4, 5))),
    "%": (((0, 0), (4, 6)), ((1, 0), (1, 1), (0, 1)), ((3, 5), (3, 6), (4, 6), (4, 5))),
    "$": (((2, 0), (2, 6)),
          ((4, 1), (3, 0), (1, 0), (0, 1), (0, 2), (1, 3), (3, 3), (4, 4),
           (4, 5), (3, 6), (1, 6), (0, 5))),
    "#": (((1, 0), (1, 6)), ((3, 0), (3, 6)), ((0, 2), (4, 2)), ((0, 4), (4, 4))),
    "@": (((1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)),
          ((4, 3), (3, 3), (3, 5), (2, 5), (2, 4))),
    "+": (((2, 0), (2, 6)), ((0, 3), (4, 3))),
    "=": (((0, 2), (4, 2)), ((0, 4), (4, 4))),
    "*": (((2, 0), (2, 6)), ((0, 2), (4, 4)), ((4, 2), (0, 4))),
    "_": (((0, 6), (4, 6)),),
}

BOX_GLYPH = (((0, 0), (4, 0), (4, 6), (0, 6), (0, 0)),)

CELL_W = 6   # glyph cell width in grid units (5 glyph + 1 gap)
SPACE_W = 4  # space advance in grid units


def char_advance(ch, scale):
    if ch == " ":
        return SPACE_W * scale
    return CELL_W * scale


def text_width(text, scale, tracking=0):
    total = 0
    for ch in text:
        total += char_advance(ch, scale) + tracking
    return total - tracking if text else 0


def draw_glyph(sheet, ox, oy, ch, scale, colour, weight):
    strokes = GLYPHS.get(ch, BOX_GLYPH)
    for poly in strokes:
        pts = [(ox + px * scale, oy + py * scale) for px, py in poly]
        if len(pts) == 1:
            sheet.blob(pts[0][0], pts[0][1], colour, weight)
        else:
            for a, b in zip(pts, pts[1:]):
                sheet.stroke(a[0], a[1], b[0], b[1], colour, weight)


def draw_text(sheet, x, y, text, scale, colour, weight=1, tracking=0):
    """Draw text with its top at y; returns the width drawn."""
    cx = x
    for ch in text:
        draw_glyph(sheet, cx, y, ch, scale, colour, weight)
        cx += char_advance(ch, scale) + tracking
    return cx - x - (tracking if text else 0)


def draw_centred(sheet, cx, y, text, scale, colour, weight=1, tracking=0):
    w = text_width(text, scale, tracking)
    draw_text(sheet, cx - w // 2, y, text, scale, colour, weight, tracking)


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width px."""
    lines = []
    current = ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_block(sheet, x, y, width, text, scale, colour, weight=1, leading=None):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    if leading is None:
        leading = 8 * scale
    for line in wrap_text(text, width, scale):
        draw_text(sheet, x, y, line, scale, colour, weight)
        y += leading
    return y


# ------------------------------------------------------------ PNG writer

def _chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data +
            struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def encode_png(sheet):
    raw = bytearray()
    row_bytes = sheet.width * 3
    for row in range(sheet.height):
        raw.append(0)  # filter: none
        raw += sheet.buf[row * row_bytes:(row + 1) * row_bytes]
    header = struct.pack(">IIBBBBB", sheet.width, sheet.height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", header) +
            _chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + _chunk(b"IEND", b""))


# ---------------------------------------------------------------- layout

MARGIN = 44
RIGHT = PAGE_W - MARGIN
CONTENT_W = RIGHT - MARGIN


def build_front_page(sheet):
    sheet.paint(PAPER)

    # ---- top strip -------------------------------------------------
    draw_text(sheet, MARGIN, 30, "VOL. I - NO. 331", 2, GREY, 1)
    draw_centred(sheet, PAGE_W // 2, 30, "INDEPENDENT", 2, GREY, 1)
    right = "PRICE: FREE"
    draw_text(sheet, RIGHT - text_width(right, 2), 30, right, 2, GREY, 1)
    sheet.hline(MARGIN, RIGHT, 52, INK, 2)

    # ---- masthead --------------------------------------------------
    draw_centred(sheet, PAGE_W // 2, 62, "The World Today", 8, INK, 4)
    sheet.hline(MARGIN, RIGHT, 140, INK, 3)
    sheet.hline(MARGIN, RIGHT, 145, INK, 1)

    # ---- dateline --------------------------------------------------
    draw_text(sheet, MARGIN, 156, "FRIDAY 27 NOVEMBER 2026", 2, INK, 2)
    tag = "WORLD NEWS - MORNING EDITION"
    draw_text(sheet, RIGHT - text_width(tag, 2), 156, tag, 2, INK, 2)
    sheet.hline(MARGIN, RIGHT, 178, INK, 1)

    # ---- hero ------------------------------------------------------
    draw_text(sheet, MARGIN, 192, "NEW ZEALAND", 2, RED, 2, tracking=2)
    hero_head = "Luxon one seat short of a majority as Wong holds the balance of power"
    y = 216
    for line in wrap_text(hero_head, CONTENT_W, 5):
        draw_text(sheet, MARGIN, y, line, 5, INK, 3)
        y += 46
    y += 4

    hero_left = ("The final count of the 7 November election leaves Prime Minister "
                 "Christopher Luxon's coalition on 65 seats in the 130-seat "
                 "parliament, one short of a majority.")
    hero_right = ("The centrist Opportunity Party, which won seven seats under "
                  "leader Qiulae Wong, now holds the balance of power. Wong says "
                  "her party will talk with National first.")
    col_w = (CONTENT_W - 24) // 2
    left_end = draw_block(sheet, MARGIN, y, col_w, hero_left, 2, INK, 1)
    right_end = draw_block(sheet, MARGIN + col_w + 24, y, col_w, hero_right, 2, INK, 1)
    y = max(left_end, right_end) + 10

    # ---- seats bar -------------------------------------------------
    draw_text(sheet, MARGIN, y, "SEATS IN PARLIAMENT - 130", 2, GREY, 1)
    bar_y = y + 20
    bar_h = 14
    filled = CONTENT_W // 2  # 65 of 130
    sheet.fill(MARGIN, bar_y, MARGIN + filled - 1, bar_y + bar_h - 1, INK)
    sheet.frame(MARGIN, bar_y, RIGHT, bar_y + bar_h - 1, INK, 1)
    sheet.vline(MARGIN + filled, bar_y - 3, bar_y + bar_h + 2, RED, 2)
    y = bar_y + bar_h + 6
    draw_text(sheet, MARGIN, y, "LUXON COALITION - 65", 2, INK, 1)
    need = "66 NEEDED FOR A MAJORITY"
    draw_text(sheet, RIGHT - text_width(need, 2), y, need, 2, RED, 1)
    y += 18
    draw_centred(sheet, PAGE_W // 2, y, "OPPORTUNITY PARTY - 7 SEATS - HOLDS THE BALANCE",
                 2, INK, 1)
    y += 22
    sheet.hline(MARGIN, RIGHT, y, INK, 2)
    y += 12

    # ---- middle band: three columns --------------------------------
    mid_top = y
    col_gap = 20
    col_w = (CONTENT_W - 2 * col_gap) // 3
    stories = [
        ("THE GULF", "Coalition hits 50 Houthi targets",
         "The Saudi-led coalition said it destroyed 50 Houthi military "
         "targets in Sanaa, Hodeidah and Saada after the Jazan refinery "
         "attack."),
        ("UNITED STATES", "Trump tells Putin to pull back",
         "President Trump said he told Vladimir Putin to pull back all "
         "military aggression in Europe, hoping for a quick deal to end "
         "the war in Ukraine."),
        ("UKRAINE", "Zelensky warns of grid attack",
         "President Zelensky warned Russia is preparing another mass "
         "attack on Ukraine's energy grid, and Kyiv has rushed repair "
         "crews to power stations."),
    ]
    band_end = mid_top
    for i, (kicker, headline, body) in enumerate(stories):
        x = MARGIN + i * (col_w + col_gap)
        cy = mid_top
        draw_text(sheet, x, cy, kicker, 2, RED, 2, tracking=1)
        cy += 24
        for line in wrap_text(headline, col_w, 3):
            draw_text(sheet, x, cy, line, 3, INK, 2)
            cy += 26
        cy += 4
        cy = draw_block(sheet, x, cy, col_w, body, 2, INK, 1)
        band_end = max(band_end, cy)
        if i < 2:
            sheet.vline(x + col_w + col_gap // 2, mid_top, band_end, LIGHT, 1)
    y = band_end + 12
    sheet.hline(MARGIN, RIGHT, y, INK, 2)
    y += 14

    # ---- bottom band: two stories + also-today box -----------------
    bot_top = y
    col_w2 = (CONTENT_W - 2 * col_gap) // 3
    bottom = [
        ("HEALTH", "Ebola tops 12,000 in Congo",
         "Ebola cases in the Democratic Republic of Congo have passed "
         "12,000. Responders are struggling to contain the outbreak as "
         "it spreads."),
        ("EUROPE", "EU rejects US tariff plan",
         "The European Union has rejected a proposed United States tariff "
         "plan aimed at industrial overcapacity, saying it would breach "
         "trade rules."),
    ]
    bot_end = bot_top
    for i, (kicker, headline, body) in enumerate(bottom):
        x = MARGIN + i * (col_w2 + col_gap)
        cy = bot_top
        draw_text(sheet, x, cy, kicker, 2, RED, 2, tracking=1)
        cy += 24
        for line in wrap_text(headline, col_w2, 3):
            draw_text(sheet, x, cy, line, 3, INK, 2)
            cy += 26
        cy += 4
        cy = draw_block(sheet, x, cy, col_w2, body, 2, INK, 1)
        bot_end = max(bot_end, cy)
    # also-today box
    bx = MARGIN + 2 * (col_w2 + col_gap)
    sheet.frame(bx, bot_top, RIGHT, bot_end, INK, 2)
    sheet.fill(bx + 1, bot_top + 1, RIGHT - 1, bot_top + 27, INK)
    draw_text(sheet, bx + 12, bot_top + 6, "ALSO TODAY", 2, PAPER, 2, tracking=1)
    bullets = [
        "US delays its Europe troop posture review",
        "Germany's Merz opposes the EU budget plan",
        "Thailand refinery fire forces a shutdown",
    ]
    by = bot_top + 40
    for item in bullets:
        sheet.fill(bx + 12, by + 4, bx + 19, by + 11, RED)
        by = draw_block(sheet, bx + 28, by, RIGHT - bx - 40, item, 2, INK, 1)
        by += 6
    y = bot_end + 14

    # ---- footer ----------------------------------------------------
    sheet.hline(MARGIN, RIGHT, y, INK, 1)
    y += 10
    footer = ("Sources: Reuters, BBC, the Saudi-led coalition, the US State "
              "Department and the Electoral Commission of New Zealand.")
    draw_block(sheet, MARGIN, y, CONTENT_W, footer, 2, GREY, 1)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    sheet = Sheet(PAGE_W, PAGE_H)
    build_front_page(sheet)
    data = encode_png(sheet)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    if sheet.clipped:
        print("warning: %d clipped pixels" % sheet.clipped)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
