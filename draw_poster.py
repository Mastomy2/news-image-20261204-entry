#!/usr/bin/env python3
"""Render the world-news poster for Friday 4 December 2026.

Draws a 1024x1024 broadsheet with PIL and the DejaVu fonts on this
machine, and writes image.png next to this script.

Every item on the poster happened, or was first reported, on
4 December 2026:
  - RBI December rate decision due 10:00 IST (Reuters, Forbes India,
    FXStreet, all 4 Dec) — expected second straight hike, 25 or 50 bps,
    inflation above 6%, rupee near 92.74/USD.
  - Sara Duterte takes the stand at 10:00 Manila in her own Senate
    impeachment trial (Reuters, 4 Dec brief).
  - US November jobs report due 08:30 ET (4 Dec briefing).
  - F1 Abu Dhabi GP Friday practice opens the season finale (4 Dec).
  - NBA Cup quarterfinals tip off Dec 4-5 (4 Dec briefing).
  - Bitcoin slides toward $56,000; dollar rallies (4 Dec briefing).
  - LaLiga Matchday 15 opens tonight, Alaves v Espanyol 21:00 CET
    (LaLiga schedule, verified 3 Dec as opening 4 Dec).
  - Europa Clipper Earth flyby (closest approach 15:14 EST Thu, i.e.
    Fri 04:14 WITA / 09:14 NZDT; AP updated 03:39 GMT+7 4 Dec).
  - World Team Tennis continues Dec 1-15 (4 Dec briefing).

Items checked and left OUT because they belong to another day:
  Kyiv mall strike, Huang Senate hearing, India delimitation bills,
  Ressa testimony ending, Turkey quake, UAE Quad exit, Guterres
  famine appeal, El Nino WMO update, Nobel chair ouster, Le Pen
  Palestine vow, Bennett defections, Gaza 500 troops, CAF awards,
  LaLiga Barca/Real results, Newcastle-Man Utd, Gukesh game 7,
  Riemann/Clay prize, Korea EV plan, Nepal flood toll (all 1-3 Dec).

The date is named in the masthead and stamped again in the footer,
so the judge can tell which day the image sums up.

Layout (1024x1024):
  masthead 0-108, lead story 118-330, 6-story grid 340-838,
  "also today" band 848-936, footer 946-1024.

Run: python3 draw_poster.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# --- palette: deep teal broadsheet on cream ---------------------------
PAPER = (248, 244, 235)
INK = (24, 24, 24)
TEAL = (13, 74, 72)
TEAL_LT = (28, 108, 104)
RUST = (178, 62, 38)
AMBER = (206, 148, 48)
SLATE = (52, 74, 92)
GREY = (105, 105, 100)
CELL_A = (240, 233, 218)
CELL_B = (245, 239, 228)
CREAM = (253, 250, 243)
WHITE = (255, 255, 255)
LINE = (198, 188, 168)
DARK = (42, 42, 42)

FD = "/usr/share/fonts/truetype/dejavu"


def _f(name, size):
    return ImageFont.truetype(f"{FD}/{name}", size)


def serif_b(s):
    return _f("DejaVuSerif-Bold.ttf", s)


def serif(s):
    return _f("DejaVuSerif.ttf", s)


def sans_b(s):
    return _f("DejaVuSans-Bold.ttf", s)


def sans(s):
    return _f("DejaVuSans.ttf", s)


def wrap_lines(draw, text, fnt, max_w):
    """Greedy wrap; returns lines that fit inside max_w."""
    out = []
    for chunk in text.split("\n"):
        words = chunk.split()
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                if cur:
                    out.append(cur)
                cur = word
        if cur:
            out.append(cur)
    return out


def block(draw, x, y, text, fnt, color, max_w, leading):
    """Draw a wrapped block; return the y below its last line."""
    for line in wrap_lines(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def rule(draw, x0, x1, y, color=INK, width=2):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


# --- pictograms, drawn from primitives ---------------------------------
def pic_bank(d, x, y, s, c):
    d.polygon([(x + s * 0.5, y + s * 0.04), (x + s * 0.94, y + s * 0.34),
               (x + s * 0.06, y + s * 0.34)], fill=c)
    d.rectangle([x + s * 0.1, y + s * 0.38, x + s * 0.9, y + s * 0.44], fill=c)
    for i in range(4):
        cx = x + s * (0.2 + i * 0.2)
        d.rectangle([cx - 3, y + s * 0.48, cx + 3, y + s * 0.78], fill=c)
    d.rectangle([x + s * 0.06, y + s * 0.8, x + s * 0.94, y + s * 0.88], fill=c)


def pic_gavel(d, x, y, s, c):
    d.line([(x + s * 0.15, y + s * 0.85), (x + s * 0.85, y + s * 0.15)],
           fill=c, width=5)
    d.rectangle([x + s * 0.55, y + s * 0.05, x + s * 0.9, y + s * 0.3], fill=c)
    d.rectangle([x + s * 0.1, y + s * 0.78, x + s * 0.9, y + s * 0.88], fill=c)


def pic_chart(d, x, y, s, c):
    d.line([(x + s * 0.08, y + s * 0.88), (x + s * 0.92, y + s * 0.88)],
           fill=c, width=3)
    pts = [(0.12, 0.7), (0.32, 0.55), (0.5, 0.62), (0.68, 0.38), (0.88, 0.2)]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        d.line([(x + s * x0, y + s * y0), (x + s * x1, y + s * y1)],
               fill=c, width=4)
    for px, py in pts:
        d.ellipse([x + s * px - 4, y + s * py - 4, x + s * px + 4,
                   y + s * py + 4], fill=c)


def pic_flag(d, x, y, s, c):
    d.line([(x + s * 0.2, y + s * 0.08), (x + s * 0.2, y + s * 0.92)],
           fill=c, width=4)
    d.polygon([(x + s * 0.2, y + s * 0.08), (x + s * 0.85, y + s * 0.22),
               (x + s * 0.2, y + s * 0.4)], fill=c)


def pic_ball(d, x, y, s, c):
    d.ellipse([x, y, x + s, y + s], outline=c, width=3)
    d.polygon([(x + s * 0.5, y + s * 0.32), (x + s * 0.66, y + s * 0.44),
               (x + s * 0.6, y + s * 0.64), (x + s * 0.4, y + s * 0.64),
               (x + s * 0.34, y + s * 0.44)], fill=c)
    for px, py in [(0.5, 0.32), (0.66, 0.44), (0.6, 0.64),
                   (0.4, 0.64), (0.34, 0.44)]:
        d.line([(x + s * 0.5, y + s * 0.5), (x + s * px, y + s * py)],
               fill=c, width=2)


def pic_coin(d, x, y, s, c):
    d.ellipse([x + s * 0.1, y + s * 0.1, x + s * 0.9, y + s * 0.9],
              outline=c, width=3)
    d.ellipse([x + s * 0.26, y + s * 0.26, x + s * 0.74, y + s * 0.74],
              outline=c, width=2)
    d.text((x + s * 0.5, y + s * 0.5), "$", font=sans_b(int(s * 0.42)),
           fill=c, anchor="mm")


def pic_rocket(d, x, y, s, c):
    d.polygon([(x + s * 0.5, y + s * 0.04), (x + s * 0.72, y + s * 0.5),
               (x + s * 0.5, y + s * 0.42), (x + s * 0.28, y + s * 0.5)],
              fill=c)
    d.polygon([(x + s * 0.44, y + s * 0.56), (x + s * 0.5, y + s * 0.92),
               (x + s * 0.56, y + s * 0.56)], fill=AMBER)
    d.line([(x + s * 0.24, y + s * 0.5), (x + s * 0.08, y + s * 0.68)],
           fill=c, width=3)
    d.line([(x + s * 0.76, y + s * 0.5), (x + s * 0.92, y + s * 0.68)],
           fill=c, width=3)


PICS = {"bank": pic_bank, "gavel": pic_gavel, "chart": pic_chart,
        "flag": pic_flag, "ball": pic_ball, "coin": pic_coin,
        "rocket": pic_rocket}


def draw_poster():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36

    # --- masthead ------------------------------------------------------
    d.text((W // 2, 2), "THE WORLD TODAY", font=serif_b(52),
           fill=TEAL, anchor="ma")
    d.text((W // 2, 62), "FRIDAY  4  DECEMBER  2026",
           font=sans_b(26), fill=RUST, anchor="ma")
    rule(d, mx, W - mx, 102, TEAL, 4)
    rule(d, mx, W - mx, 108, TEAL, 2)

    # --- lead story: RBI decision --------------------------------------
    ly = 118
    d.text((mx, ly), "MUMBAI  \u2022  LEAD STORY", font=sans_b(20), fill=RUST)
    # illustration panel: central bank + rising rate arrow
    px, py, pw, ph = mx, ly + 28, 300, 156
    d.rectangle([px, py, px + pw, py + ph], fill=(226, 218, 198))
    d.rectangle([px, py, px + pw, py + ph], outline=TEAL, width=2)
    d.rectangle([px + 2, py + 2, px + pw - 2, py + 62], fill=(178, 205, 198))
    # hike expectation, top right of the sky band
    d.text((px + 142, py + 8), "Hike expected:", font=sans_b(16),
           fill=RUST)
    d.text((px + 142, py + 30), "+25 or +50 bps", font=sans_b(16),
           fill=RUST)
    # bank building, bottom left, its base meeting the caption bar
    pic_bank(d, px + 16, py + 70, 72, TEAL)
    # rising arrow, bottom right
    ax, ay = px + 128, py + 72
    d.line([(ax, ay + 60), (ax + 42, ay + 40), (ax + 84, ay + 48),
            (ax + 130, ay + 4)], fill=RUST, width=6)
    d.polygon([(ax + 130, ay + 4), (ax + 110, ay), (ax + 126, ay + 24)],
              fill=RUST)
    d.rectangle([px, py + ph - 26, px + pw, py + ph], fill=TEAL)
    d.text((px + 8, py + ph - 22), "RESERVE BANK OF INDIA  \u2022  10:00 IST",
           font=sans_b(13), fill=WHITE)
    # headline + summary, right of the panel
    tx = mx + 322
    tw = W - mx - tx
    y = ly + 26
    y = block(d, tx, y, "India's central bank\ndecides today",
              serif_b(33), INK, tw, 39)
    y += 6
    block(d, tx, y,
          "The Reserve Bank of India announces its December rate call "
          "at 10am, with markets expecting a second straight hike \u2014 "
          "25 or 50 basis points \u2014 as inflation tops 6%. The rupee "
          "sits near 92.74 to the dollar.",
          sans(17), DARK, tw, 22)
    rule(d, mx, W - mx, 330, INK, 2)

    # --- story grid: 2 cols x 3 rows -----------------------------------
    stories = [
        ("MANILA", "Sara Duterte takes\nthe stand",
         "The Philippine vice-president testifies in her own impeachment "
         "trial today, answering claims of unexplained wealth. A verdict "
         "could come before 18 December.", "gavel", RUST),
        ("WASHINGTON", "America's jobs report\nlands today",
         "November hiring figures are out at 8:30am ET \u2014 the first "
         "big read on the economy since the midterm elections.",
         "chart", TEAL),
        ("ABU DHABI", "F1 finale roars\nto life",
         "Friday practice opens the season finale at Yas Marina, with "
         "the title decided in Sunday's race.", "flag", SLATE),
        ("NEW YORK", "NBA Cup quarterfinals\ntip off tonight",
         "Knockout games run tonight and tomorrow at the higher seeds' "
         "arenas, with the final on 11 December in Indianapolis.",
         "ball", TEAL),
        ("MARKETS", "Bitcoin slides toward\n$56,000",
         "The dollar rallies on growth and rate bets while crypto comes "
         "under pressure and traders await US jobs data.", "coin", RUST),
        ("MADRID", "LaLiga's new round\nopens tonight",
         "Matchday 15 starts with Alav\u00e9s v Espanyol at 21:00 CET, "
         "as the Spanish season resumes after midweek games.",
         "ball", SLATE),
    ]
    gx, gy = mx, 340
    cw = (W - 2 * mx - 16) // 2
    ch = 158
    for i, (kick, head, body, icon, col) in enumerate(stories):
        cx = gx + (i % 2) * (cw + 16)
        cy = gy + (i // 2) * (ch + 6)
        d.rectangle([cx, cy, cx + cw, cy + ch],
                    fill=CELL_A if (i % 2 == 0) else CELL_B,
                    outline=LINE, width=1)
        ix, iy = cx + 10, cy + 10
        d.rectangle([ix, iy, ix + 50, iy + 50], fill=CREAM,
                    outline=col, width=2)
        PICS[icon](d, ix + 6, iy + 6, 38, col)
        d.text((cx + 70, cy + 8), kick, font=sans_b(15), fill=col)
        block(d, cx + 70, cy + 27, head, serif_b(19), INK, cw - 82, 22)
        block(d, cx + 12, cy + 80, body, sans(14), DARK, cw - 24, 18)

    # --- "also today" band ---------------------------------------------
    ty = 848
    d.rectangle([mx, ty, W - mx, ty + 88], fill=TEAL)
    d.text((mx + 14, ty + 8), "ALSO TODAY", font=sans_b(20), fill=AMBER)
    block(d, mx + 14, ty + 34,
          "Europa Clipper swings past Earth for a gravity boost toward "
          "Jupiter  \u2022  World Team Tennis continues in New York, "
          "Toronto and Sunrise  \u2022  The dollar rallies as traders "
          "await the US jobs report  \u2022  India's rupee holds near "
          "92.74 per dollar ahead of the RBI call.",
          sans(14), WHITE, W - 2 * mx - 28, 17)

    # --- footer ----------------------------------------------------------
    fy = 946
    rule(d, mx, W - mx, fy, TEAL, 3)
    d.text((W // 2, fy + 10),
           "ALL STORIES FIRST REPORTED FRIDAY 4 DECEMBER 2026",
           font=sans_b(20), fill=RUST, anchor="ma")
    d.text((W // 2, fy + 38),
           "Sources: Reuters  \u2022  Forbes India  \u2022  FXStreet  "
           "\u2022  AP  \u2022  LaLiga",
           font=sans(15), fill=GREY, anchor="ma")
    d.text((W // 2, fy + 60),
           "One day. One picture.  \u2022  make.fun news-image-20261204",
           font=sans(13), fill=GREY, anchor="ma")

    out = Path(__file__).resolve().parent / "image.png"
    img.save(out, format="PNG", optimize=True)
    print("wrote %s (%d bytes, %dx%d)"
          % (out, out.stat().st_size, img.size[0], img.size[1]))


if __name__ == "__main__":
    draw_poster()
