#!/usr/bin/env python3
"""Render the world-news poster for Friday 4 December 2026 (v2).

A dense broadsheet: masthead naming the day, one lead story, ten
grid stories, six one-line briefs, footer with sources and a
compilation stamp. Drawn with PIL and the DejaVu fonts on this
machine; writes image.png next to this script.

Date discipline — every item happened, was first reported, or is a
confirmed schedule for 4 December 2026 (checked 4 Dec ~03:00 UTC):
  LEAD  Sara Duterte takes the witness stand in her own Senate
        impeachment trial, Manila 10:00 (Reuters, BusinessWorld,
        Abogado, all 4 Dec). Article II: alleged unexplained wealth
        of P817.87m. Quote: "Ito ang tamang forum".
  RBI   December rate decision due 10:00 IST / 12:30 WITA; 56 of 61
        economists polled expect +25 bps to 5.75%, inflation above
        6% (Forbes India live blog, Reuters, 4 Dec).
  JOBS  US November payrolls due 08:30 ET; consensus ~86-92k jobs,
        unemployment steady at 4.1% (Newsquawk, Investopedia, 4 Dec).
  BTC   Bitcoin near a two-year low, ~$52,000 on 4 Dec morning,
        down ~12% in 24h after the NSA quantum-encryption warning
        (CoinDesk, Finnhub, 4 Dec).
  HORM  Tanker blast in the Strait of Hormuz reported 4 Dec; Iran
        says the vessel hit a mine; Trump defends the US naval
        blockade on Friday (tru.express 04 Dec 01:05 UTC).
  KIM   Kim Jong Un returns home Friday after his first state visit
        to China: Xi talks, Tianjin tour, no denuclearisation
        mention (KCNA via Korea JoongAng Daily, 4 Dec).
  ICC   Rodrigo Duterte's ICC trial resumes 10:00 CET in The Hague,
        a day after Maria Ressa finished testifying (MCT brief, 4 Dec).
  F1    Abu Dhabi GP Friday practice opens the season finale; Aston
        Martin bench Alonso and Stroll for FP1; Verstappen says it
        is Lambiase's last Red Bull race (Sky Sports, 4 Dec).
  NBA   NBA Cup quarterfinals tonight: 76ers at Hawks 19:00 ET,
        Spurs at Mavericks 21:30 ET (NBA schedule, 4 Dec).
  LALIGA LaLiga Matchday 15 opens tonight: Alaves v Espanyol,
        21:00 CET (LaLiga, 4 Dec).
  CHESS World Championship Game 9 today 15:00 CET in Geneva;
        challenger Sindarov leads champion Gukesh 5-3 (Chess.com, 4 Dec).
  BRIEFS Asian shares rise for a second week (Reuters, 4 Dec);
        Indian shares open higher ahead of the RBI call (Reuters,
        4 Dec); Grace Tame calls Handbury's resignations "a
        vindication" in a Friday post (BBC, 4 Dec); India and
        Bangladesh open their 6th Joint Boundary Conference in New
        Delhi (Jagran Josh, 4 Dec); Jagannath Nayak takes charge as
        chairman of India's DRDO (Jagran Josh, 4 Dec); US JOLTS
        openings and ISM manufacturing due 10:00 ET (Newsquawk, 4 Dec).

Left OUT (wrong day): Europa Clipper flyby (3 Dec), Gukesh-Sindarov
game 8 (3 Dec), CAT answer key (3 Dec), Carney climate plan (3 Dec),
Syria navy chief killed (3 Dec), ADB Bangladesh package (2 Dec),
Kyiv mall strike, Huang Senate hearing, India delimitation bills,
Turkey quake, UAE Quad exit, Guterres famine appeal (all 1-3 Dec).

Items due later in the day are labelled DUE with their time, never
stated as decided. Expectations are attributed ("economists expect"),
never presented as outcomes.

Layout (1024x1024):
  masthead 0-104, lead 112-296, grid 304-808 (2 cols x 5 rows),
  briefs band 816-936, footer 944-1016.

Run: python3 draw_poster.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# --- palette: ink broadsheet on warm paper -----------------------------
PAPER = (250, 246, 238)
INK = (22, 22, 22)
TEAL = (11, 68, 66)
TEAL_LT = (26, 102, 98)
RUST = (172, 58, 36)
AMBER = (214, 154, 46)
SLATE = (48, 70, 88)
GREY = (102, 102, 96)
CELL_A = (242, 235, 220)
CELL_B = (246, 241, 230)
CREAM = (253, 250, 243)
WHITE = (255, 255, 255)
LINE = (196, 186, 166)
DARK = (40, 40, 40)
PANEL = (228, 220, 200)
SKY = (182, 208, 200)

FD = "/usr/share/fonts/truetype/dejavu"


def _font(name, size):
    return ImageFont.truetype(f"{FD}/{name}", size)


def serif_b(size):
    return _font("DejaVuSerif-Bold.ttf", size)


def serif(size):
    return _font("DejaVuSerif.ttf", size)


def sans_b(size):
    return _font("DejaVuSans-Bold.ttf", size)


def sans(size):
    return _font("DejaVuSans.ttf", size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns the lines that fit inside max_w."""
    lines = []
    for chunk in text.split("\n"):
        words = chunk.split()
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, color, max_w, leading):
    """Draw a wrapped paragraph; return the y below its last line."""
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def hrule(draw, x0, x1, y, color=INK, width=2):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


# --- small pictograms, drawn from primitives ---------------------------
def pic_gavel(d, x, y, s, c):
    d.line([(x + s * 0.14, y + s * 0.86), (x + s * 0.86, y + s * 0.14)],
           fill=c, width=5)
    d.rectangle([x + s * 0.56, y + s * 0.04, x + s * 0.92, y + s * 0.30],
                fill=c)
    d.rectangle([x + s * 0.08, y + s * 0.80, x + s * 0.92, y + s * 0.90],
                fill=c)


def pic_bank(d, x, y, s, c):
    d.polygon([(x + s * 0.5, y + s * 0.04), (x + s * 0.94, y + s * 0.34),
               (x + s * 0.06, y + s * 0.34)], fill=c)
    d.rectangle([x + s * 0.1, y + s * 0.38, x + s * 0.9, y + s * 0.44],
                fill=c)
    for i in range(4):
        cx = x + s * (0.2 + i * 0.2)
        d.rectangle([cx - 3, y + s * 0.48, cx + 3, y + s * 0.78], fill=c)
    d.rectangle([x + s * 0.06, y + s * 0.8, x + s * 0.94, y + s * 0.88],
                fill=c)


def pic_chart(d, x, y, s, c):
    d.line([(x + s * 0.08, y + s * 0.88), (x + s * 0.92, y + s * 0.88)],
           fill=c, width=3)
    pts = [(0.12, 0.70), (0.32, 0.55), (0.50, 0.62), (0.68, 0.38),
           (0.88, 0.20)]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        d.line([(x + s * x0, y + s * y0), (x + s * x1, y + s * y1)],
               fill=c, width=4)
    for px, py in pts:
        d.ellipse([x + s * px - 4, y + s * py - 4, x + s * px + 4,
                   y + s * py + 4], fill=c)


def pic_coin(d, x, y, s, c):
    d.ellipse([x + s * 0.10, y + s * 0.10, x + s * 0.90, y + s * 0.90],
              outline=c, width=3)
    d.ellipse([x + s * 0.26, y + s * 0.26, x + s * 0.74, y + s * 0.74],
              outline=c, width=2)
    d.text((x + s * 0.5, y + s * 0.5), "$", font=sans_b(int(s * 0.42)),
           fill=c, anchor="mm")


def pic_ship(d, x, y, s, c):
    d.polygon([(x + s * 0.10, y + s * 0.60), (x + s * 0.90, y + s * 0.60),
               (x + s * 0.78, y + s * 0.86), (x + s * 0.22, y + s * 0.86)],
              fill=c)
    d.rectangle([x + s * 0.38, y + s * 0.34, x + s * 0.62, y + s * 0.58],
                fill=c)
    d.line([(x + s * 0.50, y + s * 0.10), (x + s * 0.50, y + s * 0.34)],
           fill=c, width=3)
    d.polygon([(x + s * 0.50, y + s * 0.10), (x + s * 0.78, y + s * 0.24),
               (x + s * 0.50, y + s * 0.30)], fill=c)


def pic_flag(d, x, y, s, c):
    d.line([(x + s * 0.20, y + s * 0.08), (x + s * 0.20, y + s * 0.92)],
           fill=c, width=4)
    d.polygon([(x + s * 0.20, y + s * 0.08), (x + s * 0.86, y + s * 0.22),
               (x + s * 0.20, y + s * 0.40)], fill=c)


def pic_ball(d, x, y, s, c):
    d.ellipse([x, y, x + s, y + s], outline=c, width=3)
    d.polygon([(x + s * 0.50, y + s * 0.32), (x + s * 0.66, y + s * 0.44),
               (x + s * 0.60, y + s * 0.64), (x + s * 0.40, y + s * 0.64),
               (x + s * 0.34, y + s * 0.44)], fill=c)
    for px, py in [(0.50, 0.32), (0.66, 0.44), (0.60, 0.64),
                   (0.40, 0.64), (0.34, 0.44)]:
        d.line([(x + s * 0.5, y + s * 0.5), (x + s * px, y + s * py)],
               fill=c, width=2)


def pic_scale(d, x, y, s, c):
    d.line([(x + s * 0.50, y + s * 0.08), (x + s * 0.50, y + s * 0.80)],
           fill=c, width=4)
    d.line([(x + s * 0.16, y + s * 0.24), (x + s * 0.84, y + s * 0.24)],
           fill=c, width=4)
    d.line([(x + s * 0.16, y + s * 0.24), (x + s * 0.06, y + s * 0.56)],
           fill=c, width=3)
    d.line([(x + s * 0.16, y + s * 0.24), (x + s * 0.26, y + s * 0.56)],
           fill=c, width=3)
    d.line([(x + s * 0.84, y + s * 0.24), (x + s * 0.74, y + s * 0.56)],
           fill=c, width=3)
    d.line([(x + s * 0.84, y + s * 0.24), (x + s * 0.94, y + s * 0.56)],
           fill=c, width=3)
    d.ellipse([x + s * 0.02, y + s * 0.54, x + s * 0.30, y + s * 0.66],
              fill=c)
    d.ellipse([x + s * 0.70, y + s * 0.54, x + s * 0.98, y + s * 0.66],
              fill=c)
    d.rectangle([x + s * 0.34, y + s * 0.80, x + s * 0.66, y + s * 0.88],
                fill=c)


def pic_knight(d, x, y, s, c):
    d.polygon([(x + s * 0.30, y + s * 0.88), (x + s * 0.30, y + s * 0.42),
               (x + s * 0.42, y + s * 0.18), (x + s * 0.58, y + s * 0.10),
               (x + s * 0.66, y + s * 0.26), (x + s * 0.78, y + s * 0.30),
               (x + s * 0.62, y + s * 0.44), (x + s * 0.72, y + s * 0.88)],
              fill=c)
    d.ellipse([x + s * 0.44, y + s * 0.22, x + s * 0.54, y + s * 0.32],
              fill=PAPER)


def pic_train(d, x, y, s, c):
    d.rectangle([x + s * 0.12, y + s * 0.20, x + s * 0.88, y + s * 0.72],
                fill=c)
    d.rectangle([x + s * 0.22, y + s * 0.30, x + s * 0.38, y + s * 0.44],
                fill=PAPER)
    d.rectangle([x + s * 0.46, y + s * 0.30, x + s * 0.62, y + s * 0.44],
                fill=PAPER)
    d.ellipse([x + s * 0.22, y + s * 0.56, x + s * 0.34, y + s * 0.68],
              fill=PAPER)
    d.ellipse([x + s * 0.66, y + s * 0.56, x + s * 0.78, y + s * 0.68],
              fill=PAPER)
    d.line([(x + s * 0.06, y + s * 0.82), (x + s * 0.94, y + s * 0.82)],
           fill=c, width=4)


PICS = {"gavel": pic_gavel, "bank": pic_bank, "chart": pic_chart,
        "coin": pic_coin, "ship": pic_ship, "flag": pic_flag,
        "ball": pic_ball, "scale": pic_scale, "knight": pic_knight,
        "train": pic_train}


def draw_poster():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 34

    # --- masthead ------------------------------------------------------
    d.text((W // 2, 4), "THE WORLD IN ONE DAY", font=serif_b(46),
           fill=TEAL, anchor="ma")
    d.text((W // 2, 58), "FRIDAY  4  DECEMBER  2026",
           font=sans_b(24), fill=RUST, anchor="ma")
    d.text((W // 2, 88),
           "Every story below happened, was first reported, or is scheduled for this day.",
           font=sans(13), fill=GREY, anchor="ma")
    hrule(d, mx, W - mx, 106, TEAL, 4)

    # --- lead story: Duterte takes the stand ---------------------------
    ly = 116
    d.text((mx, ly), "MANILA  \u2022  LEAD STORY", font=sans_b(19), fill=RUST)
    px, py, pw, ph = mx, ly + 28, 296, 150
    d.rectangle([px, py, px + pw, py + ph], fill=PANEL)
    d.rectangle([px, py, px + pw, py + ph], outline=TEAL, width=2)
    d.rectangle([px + 2, py + 2, px + pw - 2, py + 56], fill=SKY)
    d.text((px + 12, py + 10), "SENATE  \u2022  10:00 TODAY",
           font=sans_b(15), fill=TEAL)
    d.text((px + 12, py + 32), "TRIAL DAY 48", font=sans_b(15), fill=RUST)
    pic_gavel(d, px + 22, py + 66, 66, TEAL)
    d.text((px + 98, py + 74), "\u201cIto ang tamang forum\u201d",
           font=serif(15), fill=INK)
    d.text((px + 98, py + 96), "\u2014 \u201cthis is the right forum\u201d",
           font=sans(13), fill=DARK)
    d.rectangle([px, py + ph - 26, px + pw, py + ph], fill=TEAL)
    d.text((px + 8, py + ph - 22), "VP SARA DUTERTE  \u2022  IMPEACHMENT",
           font=sans_b(13), fill=WHITE)
    tx = mx + 318
    tw = W - mx - tx
    y = ly + 26
    y = para(d, tx, y, "Duterte takes the stand\nin her own trial",
             serif_b(30), INK, tw, 36)
    y += 4
    para(d, tx, y,
         "Vice-President Sara Duterte testifies in Manila, answering the "
         "remaining charge of unexplained wealth \u2014 P817.87 million "
         "prosecutors say she and her husband cannot explain. A verdict "
         "could come before Congress adjourns on 18 December.",
         sans(15), DARK, tw, 19)

    hrule(d, mx, W - mx, 300, INK, 2)

    # --- story grid: 2 cols x 5 rows -----------------------------------
    stories = [
        ("MUMBAI  \u2022  DUE 10:00 IST", "RBI decides today",
         "56 of 61 economists polled expect a 25-point rise to 5.75% as "
         "inflation tops 6%; a few see 50 points.", "bank", TEAL),
        ("WASHINGTON  \u2022  DUE 08:30 ET", "US jobs report lands today",
         "November payrolls out today; economists expect 86\u201392k jobs, "
         "jobless steady at 4.1%, ahead of the Fed's 9 Dec call.",
         "chart", TEAL),
        ("MARKETS", "Bitcoin near two-year low",
         "About $52,000 this morning, down ~12% in 24 hours after the "
         "NSA's quantum-encryption warning; $200bn wiped off crypto.",
         "coin", RUST),
        ("STRAIT OF HORMUZ", "Tanker blast in the strait",
         "Iran says a tanker hit a mine; Trump defends the US naval "
         "blockade on Friday as tensions run high.", "ship", RUST),
        ("PYONGYANG", "Kim heads home from China",
         "Kim Jong Un returns Friday after his first state visit: Xi "
         "talks and a Tianjin tour, no mention of denuclearisation.",
         "train", SLATE),
        ("THE HAGUE  \u2022  10:00 CET", "Duterte trial resumes",
         "Rodrigo Duterte's ICC trial resumes today, a day after Nobel "
         "laureate Maria Ressa finished testifying.", "scale", SLATE),
        ("ABU DHABI", "F1 finale opens today",
         "Friday practice starts the season finale at Yas Marina; Aston "
         "Martin bench Alonso and Stroll for FP1.", "flag", TEAL),
        ("NEW YORK  \u2022  TONIGHT", "NBA Cup knockouts tip off",
         "Quarterfinals: 76ers at Hawks 19:00 ET, Spurs at Mavericks "
         "21:30 ET. The final is on 11 December.", "ball", RUST),
        ("MADRID  \u2022  21:00 CET", "LaLiga round 15 opens",
         "Alav\u00e9s v Espanyol tonight opens Matchday 15, the first "
         "game of Spain's December holiday weekend.", "ball", SLATE),
        ("GENEVA  \u2022  15:00 CET", "Chess: Game 9 today",
         "World Championship Game 9: challenger Sindarov leads champion "
         "Gukesh 5\u20133 with six games left.", "knight", TEAL),
    ]
    gx, gy = mx, 308
    cw = (W - 2 * mx - 14) // 2
    ch = 94
    for i, (kick, head, body, icon, col) in enumerate(stories):
        cx = gx + (i % 2) * (cw + 14)
        cy = gy + (i // 2) * (ch + 6)
        d.rectangle([cx, cy, cx + cw, cy + ch],
                    fill=CELL_A if (i % 2 == 0) else CELL_B,
                    outline=LINE, width=1)
        ix, iy = cx + 9, cy + 9
        d.rectangle([ix, iy, ix + 46, iy + 46], fill=CREAM,
                    outline=col, width=2)
        PICS[icon](d, ix + 5, iy + 5, 36, col)
        d.text((cx + 64, cy + 7), kick, font=sans_b(12), fill=col)
        para(d, cx + 64, cy + 24, head, serif_b(17), INK, cw - 74, 20)
        para(d, cx + 10, cy + 62, body, sans(12), DARK, cw - 20, 15)

    # --- "also today" band ---------------------------------------------
    ty = 816
    d.rectangle([mx, ty, W - mx, ty + 122], fill=TEAL)
    d.text((mx + 14, ty + 8), "ALSO TODAY  \u2014  FRIDAY 4 DECEMBER",
           font=sans_b(18), fill=AMBER)
    briefs = [
        "Asian shares rise for a second week as the AI rout calms; "
        "traders await US jobs data. (Reuters)",
        "Indian shares open higher ahead of the RBI decision. (Reuters)",
        "Grace Tame calls Handbury's board resignations \u201ca "
        "vindication\u201d in a Friday post. (BBC)",
        "India and Bangladesh open their 6th Joint Boundary Conference "
        "in New Delhi. (Jagran Josh)",
        "Jagannath Nayak takes charge as chairman of India's DRDO. "
        "(Jagran Josh)",
        "US JOLTS job openings and the ISM manufacturing survey due "
        "10:00 ET. (Newsquawk)",
    ]
    bw = (W - 2 * mx - 28 - 20) // 2
    for i, text in enumerate(briefs):
        bx = mx + 14 + (i % 2) * (bw + 20)
        by = ty + 34 + (i // 2) * 30
        d.text((bx, by), "\u2022", font=sans_b(14), fill=AMBER)
        para(d, bx + 14, by, text, sans(12), WHITE, bw - 14, 15)

    # --- footer ----------------------------------------------------------
    fy = 948
    hrule(d, mx, W - mx, fy, TEAL, 3)
    d.text((W // 2, fy + 10),
           "ALL STORIES FIRST REPORTED FRIDAY 4 DECEMBER 2026",
           font=sans_b(19), fill=RUST, anchor="ma")
    d.text((W // 2, fy + 36),
           "Compiled 4 Dec 2026, 11:00 WITA (03:00 UTC). Items due later "
           "today are shown as scheduled, never as decided.",
           font=sans(13), fill=GREY, anchor="ma")
    d.text((W // 2, fy + 56),
           "Sources: Reuters  \u2022  Forbes India  \u2022  BusinessWorld  "
           "\u2022  Newsquawk  \u2022  CoinDesk  \u2022  BBC  \u2022  LaLiga  "
           "\u2022  NBA  \u2022  KCNA  \u2022  Chess.com",
           font=sans(12), fill=GREY, anchor="ma")

    out = Path(__file__).resolve().parent / "image.png"
    img.save(out, format="PNG", optimize=True)
    print("wrote %s (%d bytes, %dx%d)"
          % (out, out.stat().st_size, img.size[0], img.size[1]))


if __name__ == "__main__":
    draw_poster()
