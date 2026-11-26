#!/usr/bin/env python3
"""Render the news-summary image for Thursday 26 November 2026.

Draws a 1024x1024 newspaper front page: a masthead naming the day, one
lead story, five more stories in cards, and an in-brief box. Writes
entry.png beside this file.

Deterministic: no network, no clock, no randomness -- the same script
always produces the same bytes. Run: python3 render.py

Stories (all first reported on Thursday 26 November 2026):
  1. LEAD -- Trump unveils new tariffs on 14 trading partners, up to 20-25%,
     aimed at factory overcapacity; Brazil, China, India, EU push back.
  2. Houthis claim a strike on Saudi Arabia's Ras Tanura oil refinery
     (and hit Jizan Port); regional escalation in the Red Sea.
  3. EU leaders meet in Brussels, split over a big new loan for Ukraine
     and the 2028-2034 EU budget.
  4. Kim Jong Un says North Korea should deploy tactical nuclear weapons
     more widely, calling it an "important and urgent task".
  5. Fuel tanker crash and fire on Cairo's Ring Road kills at least 31.
  6. The 100th Macy's Thanksgiving Day Parade is postponed by bad
     weather -- the first postponement in its history.
In brief: Ukraine damages five aircraft at a Russian airbase; explosion
at a Bangkok oil depot injures seven; 13 miners trapped in a flooded
illegal gold mine near Bogor, Indonesia; Spain calls a snap election
for 29 November; FCC clears SpaceX's plan for a million satellites.
Sources: Reuters, AP, BBC, Dow Jones/Morningstar, Inshorts, Daily Summary.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 233)
INK = (24, 24, 24)
NAVY = (18, 34, 68)
RED = (178, 30, 30)
GOLD = (198, 148, 28)
MUTED = (96, 91, 80)
CARD = (255, 255, 255)
LINE = (205, 198, 182)
TEAL = (14, 94, 88)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

MX = 20  # side margin


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, text, fnt, x, y, max_w, max_lines, fill, spacing=4):
    lines = wrap(d, text, fnt, max_w)[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def kicker(d, text, x, y, color):
    f = font(SANS_B, 13)
    d.text((x, y), text.upper(), font=f, fill=color)
    return y + 20


def flame(d, cx, cy, s, c1=(226, 88, 26), c2=(178, 30, 30)):
    """A simple flame pictogram centred at (cx, cy), size s."""
    d.polygon([
        (cx, cy - s), (cx + s * 0.55, cy - s * 0.1),
        (cx + s * 0.4, cy + s * 0.35), (cx + s * 0.75, cy + s * 0.1),
        (cx + s * 0.3, cy + s * 0.7), (cx - s * 0.3, cy + s * 0.7),
        (cx - s * 0.75, cy + s * 0.1), (cx - s * 0.4, cy + s * 0.35),
        (cx - s * 0.55, cy - s * 0.1),
    ], fill=c1)
    d.polygon([
        (cx, cy - s * 0.35), (cx + s * 0.28, cy + s * 0.15),
        (cx + s * 0.12, cy + s * 0.5), (cx - s * 0.12, cy + s * 0.5),
        (cx - s * 0.28, cy + s * 0.15),
    ], fill=c2)


def atom(d, cx, cy, r, color=NAVY):
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=color)
    for w, h in ((r * 2, r * 0.72), (r * 0.72, r * 2), (r * 1.7, r * 1.7)):
        d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                  outline=color, width=3)
    d.ellipse([cx + r * 0.55, cy - r * 0.55, cx + r * 0.55 + 8,
               cy - r * 0.55 + 8], fill=RED)


def eu_stars(d, cx, cy, r):
    import math
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY)
    for i in range(12):
        a = math.pi * 2 * i / 12 - math.pi / 2
        x = cx + (r - 12) * math.cos(a)
        y = cy + (r - 12) * math.sin(a)
        d.regular_polygon((x, y, 4), 5, fill=GOLD)


def balloon(d, cx, cy, s):
    d.ellipse([cx - s * 0.55, cy - s, cx + s * 0.55, cy + s * 0.1],
              fill=RED, outline=(120, 20, 20), width=2)
    d.line([cx, cy + s * 0.1, cx, cy + s * 0.75], fill=INK, width=2)
    d.rectangle([cx - s * 0.28, cy + s * 0.75, cx + s * 0.28,
                 cy + s * 0.95], outline=INK, width=2)


def tariff_bars(d, x, y, w, h):
    """Rising bar chart with a % label, inside the lead panel."""
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    f_big = font(SANS_B, 44)
    d.text((x + 18, y + 12), "14", font=f_big, fill=(255, 255, 255))
    f_sm = font(SANS_B, 15)
    d.text((x + 92, y + 30), "TRADING", font=f_sm, fill=(255, 255, 255))
    d.text((x + 92, y + 50), "PARTNERS", font=f_sm, fill=(255, 255, 255))
    base = y + h - 26
    bars = [0.30, 0.45, 0.62, 0.85]
    bw, gap = 34, 16
    bx = x + 22
    for i, frac in enumerate(bars):
        bh = int((h - 116) * frac)
        col = RED if i == 3 else (120, 160, 205)
        d.rectangle([bx, base - bh, bx + bw, base], fill=col)
        bx += bw + gap
    d.line([x + 14, base, x + w - 14, base], fill=(255, 255, 255), width=2)
    f_pct = font(SANS_B, 18)
    d.text((x + 92, y + 74), "UP TO 25%", font=f_pct, fill=GOLD)


def card(d, x, y, w, h, kick, kick_color, headline, deck, art, source):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    d.rectangle([x, y, x + w, y + 4], fill=kick_color)
    tx = x + 14
    ty = y + 14
    ty = kicker(d, kick, tx, ty, kick_color)
    art(d, x + w - 62, y + 52, 26)
    y2 = draw_wrapped(d, headline, font(SANS_B, 22), tx, ty, w - 112, 3, INK, 2)
    draw_wrapped(d, deck, font(SANS_R, 15), tx, y2 + 4, w - 28, 4, MUTED, 2)
    d.line([tx, y + h - 30, x + w - 14, y + h - 30], fill=LINE, width=1)
    d.text((tx, y + h - 24), source, font=font(SANS_R, 11), fill=MUTED)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    d.rectangle([0, 0, W, 92], fill=NAVY)
    d.text((MX, 12), "THE WORLD IN ONE IMAGE",
           font=font(SERIF_B, 44), fill=(255, 255, 255))
    d.text((MX, 64), "THURSDAY  \u2022  26 NOVEMBER 2026",
           font=font(SANS_B, 16), fill=GOLD)
    d.rectangle([0, 92, W, 98], fill=RED)

    # ---- Lead story: tariffs ----
    ly = 112
    lh = 216
    d.rectangle([MX, ly, W - MX, ly + lh], fill=CARD, outline=LINE, width=1)
    d.rectangle([MX, ly, W - MX, ly + 4], fill=RED)
    lx = MX + 16
    ty = ly + 16
    ty = kicker(d, "Trade war  \u2022  Washington", lx, ty, RED)
    y2 = draw_wrapped(d, "Trump hits 14 nations with new tariffs",
                      font(SANS_B, 33), lx, ty, 600, 2, INK, 2)
    y2 = draw_wrapped(
        d,
        "Tariffs of up to 25% target factory overcapacity in China, "
        "India, Japan, South Korea and the EU \u2014 and Brazil and China "
        "hit back within hours. Shares slid and gold fell to 15-month "
        "lows as traders priced in higher rates.",
        font(SANS_R, 16), lx, y2 + 6, 600, 4, MUTED, 3)
    tariff_bars(d, W - MX - 216, ly + 14, 200, lh - 28)

    # ---- Grid of five stories + in-brief ----
    gy = ly + lh + 12
    gh = 252
    gw = (W - 2 * MX - 2 * 12) // 3
    stories = [
        ("Middle East", RED,
         "Houthis hit Saudi oil refinery",
         "Missiles strike Ras Tanura and Jizan Port as the Red Sea "
         "campaign widens.",
         lambda dd, x, y, s: flame(dd, x, y, s),
         "Source: Reuters"),
        ("Europe", NAVY,
         "EU leaders split over Ukraine loan",
         "Brussels summit deadlocked on new Kyiv funding and the "
         "2028\u20132034 budget.",
         lambda dd, x, y, s: eu_stars(dd, x, y, s + 6),
         "Source: Reuters"),
        ("Asia \u2022 security", TEAL,
         "Kim orders wider nuclear deployment",
         "North Korea's leader calls tactical nuclear weapons an "
         "\u201cimportant and urgent task\u201d.",
         lambda dd, x, y, s: atom(dd, x, y, s),
         "Source: KCNA / Reuters"),
        ("Egypt", RED,
         "Cairo tanker fire kills at least 31",
         "A fuel truck overturns and explodes on the Ring Road in "
         "Giza; 21 more injured.",
         lambda dd, x, y, s: flame(dd, x, y, s),
         "Source: AP"),
        ("United States", NAVY,
         "100th Macy's parade postponed",
         "Thanksgiving parade delayed by storms \u2014 the first "
         "postponement in its history.",
         lambda dd, x, y, s: balloon(dd, x, y, s),
         "Source: AP / NYC"),
    ]
    for i, (kick, col, head, deck, art, src) in enumerate(stories):
        col_i = i % 3
        row_i = i // 3
        x = MX + col_i * (gw + 12)
        y = gy + row_i * (gh + 12)
        card(d, x, y, gw, gh, kick, col, head, deck, art, src)

    # In-brief box: bottom-right cell of the grid
    bx = MX + 2 * (gw + 12)
    by = gy + gh + 12
    d.rectangle([bx, by, bx + gw, by + gh], fill=NAVY, outline=LINE, width=1)
    tx = bx + 14
    ty = by + 14
    ty = kicker(d, "In brief", tx, ty, GOLD)
    briefs = [
        "Ukraine damages five jets at a Russian airbase",
        "Bangkok oil depot blast injures seven",
        "13 miners trapped in a flooded mine near Bogor",
        "Spain calls a snap election for 29 November",
        "FCC clears SpaceX plan for a million satellites",
    ]
    f_b = font(SANS_R, 14)
    for b in briefs:
        d.text((tx, ty), "\u2022", font=f_b, fill=GOLD)
        ty = draw_wrapped(d, b, f_b, tx + 14, ty, gw - 42, 2,
                           (235, 235, 235), 1)
        ty += 5

    # ---- Footer ----
    fy = gy + 2 * gh + 12 + 14
    d.line([MX, fy, W - MX, fy], fill=LINE, width=1)
    d.text((MX, fy + 10),
           "26 NOVEMBER 2026 \u2014 THE DAY IN ONE IMAGE",
           font=font(SANS_B, 13), fill=INK)
    d.text((MX, fy + 30),
           "Sources: Reuters, AP, BBC, Dow Jones, Inshorts",
           font=font(SANS_R, 12), fill=MUTED)
    d.text((W - MX - 250, fy + 10), "make.fun \u00b7 news-image-20261126",
           font=font(SANS_R, 12), fill=MUTED)

    img.save("entry.png", format="PNG")
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
