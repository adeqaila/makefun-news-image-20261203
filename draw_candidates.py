#!/usr/bin/env python3
"""news-image-20261203 — candidate renderer.

Draws six 1024x1024 broadsheet candidates for Thursday 3 December 2026
from the verified story set in AUDIT.md (live research after the 00:00 UTC
open; every fact sourced from Reuters/BBC/IOM/UN reporting of 3 Dec 2026).
PIL + system fonts (Liberation Serif/Sans). Deterministic: same bytes every run.
"""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "candidates")
os.makedirs(OUT, exist_ok=True)

PAPER = (250, 246, 238)
INK = (24, 24, 24)
RED = (176, 30, 36)
NAVY = (31, 42, 68)
GREY = (105, 105, 100)
LGREY = (214, 208, 194)
CARD = (255, 255, 255)
CREAM = (242, 233, 213)
OCHRE = (164, 110, 20)
GREEN = (46, 110, 55)
TEAL = (18, 110, 110)
PURPLE = (90, 60, 130)
GOLD = (178, 140, 30)
SKY = (168, 205, 230)
DUSK = (52, 58, 86)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIFB = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIFI = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, font, maxw, leading, color=INK):
    for ln in wrap(d, text, font, maxw):
        d.text((x, y), ln, font=font, fill=color)
        y += leading
    return y


def trunc_lines(d, text, font, maxw, max_lines, leading):
    """Wrap text, keep at most max_lines, ellipsis on the last line if cut."""
    lines = wrap(d, text, font, maxw)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and d.textlength(lines[-1] + " …", font=font) > maxw:
            lines[-1] = lines[-1][:-1].rstrip()
        lines[-1] = lines[-1] + " …"
    return lines


def para_lines(d, x, y, lines, font, leading, color=INK):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=color)
        y += leading
    return y


def rule(d, x0, y, x1, w=1, color=INK):
    d.line([(x0, y), (x1, y)], fill=color, width=w)


def kicker(d, x, y, text, color, size=13):
    d.text((x, y), text, font=F(SANSB, size), fill=color)
    return y + size + 5


REGION_COLOR = {
    "CHINA": RED, "ASIA": RED, "EUROPE": NAVY, "UKRAINE": NAVY,
    "MIDDLE EAST": OCHRE, "AFRICA": GREEN, "UNITED STATES": TEAL,
    "TECHNOLOGY": PURPLE, "SPORT": GOLD, "WORLD": GREY,
}

# ---------------------------------------------------------------- illustrations
def ill_beijing(d, x, y, w, h):
    """Tiananmen-style gate, red field, gold stars. All shapes inside [x,y,w,h]."""
    import math
    d.rectangle([x, y, x + w, y + h], fill=(158, 22, 28))
    # gold stars
    for sx, sy, r in [(0.10, 0.16, 9), (0.22, 0.10, 5), (0.28, 0.22, 5), (0.07, 0.32, 4)]:
        cx, cy = x + w * sx, y + h * sy
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=(240, 200, 60))
    # gate: base from 0.48h to 0.94h, two roof tiers above, all inside the box
    gw = w * 0.62
    gx = x + w * 0.5 - gw / 2
    base_y, base_h = y + h * 0.48, h * 0.46
    d.rectangle([gx, base_y, gx + gw, base_y + base_h], fill=(232, 214, 170))
    d.polygon([(gx - 14, base_y), (gx + gw + 14, base_y),
               (gx + gw - 4, base_y - h * 0.10), (gx + 4, base_y - h * 0.10)], fill=(200, 30, 36))
    tw = gw * 0.44
    tx = x + w * 0.5 - tw / 2
    d.rectangle([tx, base_y - h * 0.22, tx + tw, base_y - h * 0.10], fill=(232, 214, 170))
    d.polygon([(tx - 10, base_y - h * 0.22), (tx + tw + 10, base_y - h * 0.22),
               (tx + tw - 3, base_y - h * 0.30), (tx + 3, base_y - h * 0.30)], fill=(200, 30, 36))
    for i in range(5):
        ax = gx + gw * (0.10 + i * 0.18)
        d.rectangle([ax, base_y + base_h * 0.45, ax + gw * 0.10, base_y + base_h], fill=(90, 10, 14))
        d.pieslice([ax, base_y + base_h * 0.30, ax + gw * 0.10, base_y + base_h * 0.55], 180, 360, fill=(90, 10, 14))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(120, 12, 18))


def ill_capitol(d, x, y, w, h):
    """US Capitol dome silhouette on cream."""
    d.rectangle([x, y, x + w, y + h], fill=(233, 226, 205))
    d.rectangle([x, y, x + w, y + h * 0.28], fill=(196, 214, 228))
    cx = x + w * 0.5
    # dome
    d.pieslice([cx - w * 0.20, y + h * 0.06, cx + w * 0.20, y + h * 0.62], 180, 360, fill=(250, 250, 246))
    d.rectangle([cx - w * 0.20, y + h * 0.34, cx + w * 0.20, y + h * 0.44], fill=(250, 250, 246))
    d.rectangle([cx - 2, y + h * 0.02, cx + 2, y + h * 0.08], fill=(120, 30, 30))
    d.rectangle([cx - w * 0.24, y + h * 0.44, cx + w * 0.24, y + h * 0.50], fill=(235, 235, 230))
    # columns
    for i in range(7):
        colx = cx - w * 0.30 + i * w * 0.10
        d.rectangle([colx, y + h * 0.50, colx + w * 0.035, y + h * 0.88], fill=(250, 250, 246))
    d.rectangle([x + w * 0.06, y + h * 0.88, x + w * 0.94, y + h * 0.94], fill=(210, 205, 190))
    # flag
    d.line([(x + w * 0.88, y + h * 0.10), (x + w * 0.88, y + h * 0.42)], fill=INK, width=2)
    d.polygon([(x + w * 0.88, y + h * 0.10), (x + w * 0.99, y + h * 0.15), (x + w * 0.88, y + h * 0.20)], fill=RED)


def ill_kyiv(d, x, y, w, h):
    """Night skyline, explosions, smoke."""
    d.rectangle([x, y, x + w, y + h], fill=DUSK)
    # explosion bursts
    for bx, by, r in [(0.22, 0.30, 26), (0.62, 0.22, 32), (0.85, 0.42, 20)]:
        cx, cy = x + w * bx, y + h * by
        for rr, col in [(r, (255, 196, 0)), (r * 0.62, (255, 122, 26)), (r * 0.32, (255, 240, 180))]:
            pts = []
            import math
            for i in range(16):
                ang = i * math.pi / 8
                r2 = rr * (1 if i % 2 == 0 else 0.55)
                pts.append((cx + r2 * math.cos(ang), cy + r2 * math.sin(ang)))
            d.polygon(pts, fill=col)
    # smoke
    for sx, sy, r in [(0.30, 0.42, 16), (0.68, 0.36, 20), (0.55, 0.48, 13)]:
        d.ellipse([x + w * sx - r, y + h * sy - r, x + w * sx + r, y + h * sy + r], fill=(120, 120, 130))
    # skyline
    import random
    rnd = random.Random(7)
    bx = x
    while bx < x + w:
        bw = rnd.randint(18, 42)
        bh = rnd.randint(int(h * 0.25), int(h * 0.55))
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(16, 18, 30))
        for wy in range(3):
            for wx in range(max(1, bw // 14)):
                if rnd.random() < 0.5:
                    d.rectangle([bx + 4 + wx * 14, y + h - bh + 8 + wy * 14, bx + 9 + wx * 14, y + h - bh + 13 + wy * 14], fill=(255, 200, 90))
        bx += bw + 3


def ill_sea(d, x, y, w, h):
    """Dark sea, small boat, waves."""
    d.rectangle([x, y, x + w, y + h], fill=(28, 52, 78))
    d.rectangle([x, y, x + w, y + h * 0.42], fill=(70, 96, 128))
    # boat
    cx, cy = x + w * 0.5, y + h * 0.55
    d.polygon([(cx - w * 0.22, cy), (cx + w * 0.22, cy), (cx + w * 0.14, cy + h * 0.16), (cx - w * 0.14, cy + h * 0.16)], fill=(40, 30, 24))
    d.line([(cx, cy), (cx, cy - h * 0.28)], fill=(200, 190, 170), width=3)
    d.polygon([(cx, cy - h * 0.28), (cx + w * 0.16, cy - h * 0.10), (cx, cy - h * 0.10)], fill=(232, 222, 200))
    for wy in (0.72, 0.84, 0.94):
        for k in range(4):
            wx = x + w * (0.08 + k * 0.24)
            d.arc([wx, y + h * wy, wx + w * 0.14, y + h * wy + 12], 0, 180, fill=(150, 190, 220), width=2)


# ---------------------------------------------------------------- story data
HEROES = [
    dict(tag="CHINA  •  ASIA", color=RED, title="XI WELCOMES KIM TO BEIJING",
         deck="China's president hosts North Korea's leader and pledges stronger economic and diplomatic ties, as the warm welcome papers over tensions on Russia and Trump.",
         deck_s="China's president hosts North Korea's leader in Beijing.",
         ill=ill_beijing),
    dict(tag="UNITED STATES", color=TEAL, title="EPSTEIN FILES BILL HEADS TO TRUMP",
         deck="The US Senate passes the bill to release the Epstein files. It now goes to the president's desk for signature.",
         deck_s="The US Senate passes the bill to release the Epstein files.",
         ill=ill_capitol),
    dict(tag="UKRAINE  •  EUROPE", color=NAVY, title="KYIV HIT AS 24 KILLED ACROSS UKRAINE",
         deck="Russian missile and drone strikes damage the German embassy and the British ambassador's residence in the capital.",
         deck_s="Russian strikes damage the German embassy in Kyiv.",
         ill=ill_kyiv),
]

CARDS = [
    ("AFRICA", GREEN, "BOAT TOLL FEARED PAST 100 OFF MAURITANIA",
     "A migrant boat bound for Spain capsizes near Nouadhibou; officials warn the toll may rise."),
    ("MIDDLE EAST", OCHRE, "ISRAEL RAZES SIX SETTLER OUTPOSTS",
     "Troops demolish outposts linked to attacks on Palestinians in a rare West Bank crackdown."),
    ("UNITED STATES", TEAL, "TRUMP SEEKS $1.5TN MILITARY BUDGET",
     "The president wants defence spending to match China's might, aides say."),
    ("TECHNOLOGY", PURPLE, "NVIDIA CHIEF BACK ON CAPITOL HILL",
     "Jensen Huang faces lawmakers' questions over how the firm's AI chips reached China."),
    ("EUROPE", NAVY, "GERMANY PLANS €6.7BN SPACE DEFENCE",
     "Berlin moves to shield its armed forces in orbit, media report, citing confidential papers."),
    ("SPORT", GOLD, "GUKESH HALTS LOSING RUN IN GAME 7",
     "The world champion draws with Sindarov, who keeps a two-point lead in the title match."),
    ("ASIA", RED, "DELIMITATION BILL PASSES LOK SABHA",
     "India's lower house clears the redrawing of constituencies, 363 votes to 166."),
    ("AFRICA", GREEN, "UAE QUITS SUDAN PEACE GROUP",
     "Abu Dhabi walks out as efforts to end the war falter, diplomats say."),
    ("UNITED STATES", TEAL, "RUBIO WARNS OF SPILLOVER FROM UKRAINE WAR",
     "The secretary of state cautions of \u201cunimaginable\u201d dangers if the conflict spreads."),
]

EXTRA_CARDS = [
    ("WORLD", GREY, "NOBEL BODY CHIEF DENIED NEW TERM",
     "The head of the Nobel Peace Prize committee will not be reappointed, days before the ceremony."),
    ("UNITED STATES", TEAL, "SUPREME COURT WEIGHS RIFLE BANS",
     "Justices hear arguments on state bans of assault-style rifles."),
    ("MIDDLE EAST", OCHRE, "HEZBOLLAH BACKERS RALLY IN BEIRUT",
     "Supporters protest for a second evening in the Lebanese capital."),
]

ALSO = [
    "Pakistan's PM holds talks in Moscow on closer ties",
    "UN: grounds Israel may have committed war crimes in Lebanon",
    "Estonia closes its border with Russia indefinitely",
    "Senegal asks TikTok to remove migrant-boat content",
    "US judge approves a $35m Epstein estate settlement",
    "SpaceX targets 4 December for its 15th booster flight",
    "Germany plans a $7bn space defence package, media report",
    "Today is the International Day of Persons with Disabilities",
]

STATS = [
    ("363–166", "DELIMITATION BILL PASSES LOK SABHA"),
    ("€6.7BN", "GERMANY'S SPACE DEFENCE PLAN"),
    ("$1.5TN", "TRUMP'S MILITARY BUDGET ASK"),
    ("100+", "FEARED DEAD OFF MAURITANIA"),
]

M = 28  # margin
CW = W - 2 * M  # 968


def masthead(d, accent):
    d.rectangle([0, 0, W, H], fill=PAPER)
    d.text((M, 14), "ONE DAY  •  ONE PAGE  •  THE WORLD", font=F(SANSB, 12), fill=GREY)
    d.text((W - M - d.textlength("No. 337  •  PRICE: FREE", font=F(SANSB, 12)), 14),
           "No. 337  •  PRICE: FREE", font=F(SANSB, 12), fill=GREY)
    t = "THE WORLD IN ONE DAY"
    f = F(SERIFB, 62)
    d.text(((W - d.textlength(t, font=f)) / 2, 30), t, font=f, fill=INK)
    rule(d, M, 100, W - M, 3)
    rule(d, M, 106, W - M, 1)
    dt = "THURSDAY  3  DECEMBER  2026"
    f2 = F(SANSB, 20)
    d.text(((W - d.textlength(dt, font=f2)) / 2, 112), dt, font=f2, fill=accent)
    sub = "The day's most consequential stories, from every region — read it in one minute"
    f3 = F(SERIFI, 15)
    d.text(((W - d.textlength(sub, font=f3)) / 2, 138), sub, font=f3, fill=GREY)
    return 162


def stat_strip(d, y, accent):
    rule(d, M, y, W - M, 1)
    colw = CW / 4
    for i, (num, lab) in enumerate(STATS):
        x = M + i * colw + (10 if i else 0)
        d.text((x, y + 8), num, font=F(SERIFB, 26), fill=accent)
        para(d, x, y + 40, lab, F(SANSB, 10), colw - 20, 13, GREY)
        if i:
            d.line([(M + i * colw, y + 8), (M + i * colw, y + 56)], fill=LGREY, width=1)
    rule(d, M, y + 66, W - M, 1)
    return y + 74


def hero(d, x, y, w, h, hero, title_size=30, deck_size=14, deck_max=3, ill_h=92):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=INK, width=1)
    ih = ill_h
    hero["ill"](d, x + 1, y + 1, w - 2, ih - 1)
    yy = y + ih + 8
    yy = kicker(d, x + 12, yy, hero["tag"], hero["color"], 12)
    tfont = F(SERIFB, title_size)
    tlines = trunc_lines(d, hero["title"], tfont, w - 24, 3, title_size + 4)
    yy = para_lines(d, x + 12, yy, tlines, tfont, title_size + 4)
    yy += 4
    deck = hero.get("deck_s") if w < 300 and hero.get("deck_s") else hero["deck"]
    dfont = F(SANS, deck_size)
    dlines = trunc_lines(d, deck, dfont, w - 24, deck_max, deck_size + 5)
    para_lines(d, x + 12, yy, dlines, dfont, deck_size + 5, (60, 60, 60))
    return y + h


def card(d, x, y, w, h, tag, color, title, deck, deck_max=3):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LGREY, width=1)
    d.rectangle([x, y, x + w, y + 4], fill=color)
    yy = y + 12
    yy = kicker(d, x + 10, yy, tag, color, 11)
    tfont = F(SERIFB, 18)
    tlines = trunc_lines(d, title, tfont, w - 20, 2, 22)
    yy = para_lines(d, x + 10, yy, tlines, tfont, 22)
    yy += 2
    dfont = F(SANS, 12)
    dlines = trunc_lines(d, deck, dfont, w - 20, deck_max, 16)
    para_lines(d, x + 10, yy, dlines, dfont, 16, (60, 60, 60))
    return y + h


def also_strip(d, y, h, items, cols=2, accent=RED):
    d.rectangle([M, y, W - M, y + h], fill=NAVY)
    d.text((M + 14, y + 10), "ALSO TODAY", font=F(SANSB, 13), fill=(240, 200, 60))
    colw = (CW - 28) / cols
    rows = (len(items) + cols - 1) // cols
    rh = (h - 40) / rows
    for i, it in enumerate(items):
        c, r = i % cols, i // cols
        x = M + 14 + c * colw
        yy = y + 34 + r * rh
        d.text((x, yy), "—", font=F(SANSB, 12), fill=(240, 200, 60))
        # one line only: truncate with ellipsis to fit the column
        f = F(SANS, 12)
        s = it
        while s and d.textlength(s + " …", font=f) > colw - 30:
            s = s[:-1].rstrip()
        if s != it:
            s = s + " …"
        d.text((x + 16, yy), s, font=f, fill=(235, 235, 230))
    return y + h


def footer(d, y):
    rule(d, M, y, W - M, 2)
    line = "Compiled from reports published on Thursday 3 December 2026  •  All figures as reported that day"
    d.text(((W - d.textlength(line, font=F(SANS, 12))) / 2, y + 10), line, font=F(SANS, 12), fill=GREY)
    d.text(((W - d.textlength("THE WORLD IN ONE DAY — 3 DECEMBER 2026", font=F(SANSB, 11))) / 2, y + 28),
           "THE WORLD IN ONE DAY — 3 DECEMBER 2026", font=F(SANSB, 11), fill=INK)
    return y + 46


# ---------------------------------------------------------------- layouts
def layout_A(accent=RED, heroes=HEROES, cards=CARDS, also=ALSO):
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    y = masthead(d, accent)
    y = stat_strip(d, y + 4, accent)
    # heroes: lead wide + two narrow
    hy, hh = y + 8, 232
    w1, w2 = 500, 222
    hero(d, M, hy, w1, hh, heroes[0], 30, 14)
    hero(d, M + w1 + 12, hy, w2, hh, heroes[1], 19, 12, deck_max=2)
    hero(d, M + w1 + 12 + w2 + 12, hy, w2, hh, heroes[2], 19, 12, deck_max=2)
    # cards 3x3
    cy = hy + hh + 10
    ch, cw3 = 112, (CW - 24) // 3
    for i, (tag, col, t, dk) in enumerate(cards):
        card(d, M + (i % 3) * (cw3 + 12), cy + (i // 3) * (ch + 10), cw3, ch, tag, col, t, dk)
    ay = cy + 3 * ch + 2 * 10 + 10
    ay = also_strip(d, ay, 104, also, 2, accent)
    footer(d, ay + 8)
    return im


def layout_B():
    # Epstein leads; navy accent
    hs = [HEROES[1], HEROES[0], HEROES[2]]
    return layout_A(accent=NAVY, heroes=hs)


def layout_C():
    # Kyiv leads; 12 cards; no stat strip (room for the taller cards); shorter ALSO
    hs = [HEROES[2], HEROES[0], HEROES[1]]
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    y = masthead(d, RED)
    hy, hh = y + 8, 232
    w1, w2 = 500, 222
    hero(d, M, hy, w1, hh, hs[0], 30, 14, deck_max=2, ill_h=92)
    hero(d, M + w1 + 12, hy, w2, hh, hs[1], 19, 12, deck_max=2, ill_h=80)
    hero(d, M + w1 + 12 + w2 + 12, hy, w2, hh, hs[2], 19, 12, deck_max=2, ill_h=80)
    cards12 = CARDS + EXTRA_CARDS
    cy = hy + hh + 8
    ch, cw3 = 106, (CW - 24) // 3
    for i, (tag, col, t, dk) in enumerate(cards12):
        card(d, M + (i % 3) * (cw3 + 12), cy + (i // 3) * (ch + 6), cw3, ch, tag, col, t, dk, deck_max=2)
    ay = cy + 4 * ch + 3 * 6 + 8
    ay = also_strip(d, ay, 88, ALSO[:6], 2, RED)
    footer(d, ay + 6)
    return im


def layout_D():
    # Magazine: one huge Beijing hero, then 2-col rail + ALSO
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    y = masthead(d, RED)
    hy = y + 8
    # big hero panel
    d.rectangle([M, hy, W - M, hy + 330], fill=CARD, outline=INK, width=1)
    ill_beijing(d, M + 1, hy + 1, CW - 2, 190)
    yy = hy + 200
    yy = kicker(d, M + 16, yy, "CHINA  •  ASIA  —  THE DAY'S BIG STORY", RED, 13)
    yy = para(d, M + 16, yy, "XI WELCOMES KIM TO BEIJING", F(SERIFB, 40), CW - 32, 46)
    para(d, M + 16, yy + 4, "China's president hosts North Korea's leader and pledges stronger economic and "
        "diplomatic ties — as the warm welcome papers over tensions on Russia and Trump.",
        F(SANS, 15), CW - 32, 20, (60, 60, 60))
    # rail: 6 stories in 2 cols
    ry = hy + 342
    rail = [HEROES[1], HEROES[2]] + [dict(tag=t, color=c, title=ti, deck=dk, ill=None)
                                      for (t, c, ti, dk) in CARDS[:4]]
    rh, rw2 = 96, (CW - 12) // 2
    for i, s in enumerate(rail):
        x = M + (i % 2) * (rw2 + 12)
        yy2 = ry + (i // 2) * (rh + 8)
        d.rectangle([x, yy2, x + rw2, yy2 + rh], fill=CARD, outline=LGREY, width=1)
        d.rectangle([x, yy2, x + rw2, yy2 + 4], fill=s["color"])
        kicker(d, x + 10, yy2 + 12, s["tag"], s["color"], 11)
        para(d, x + 10, yy2 + 30, s["title"], F(SERIFB, 17), rw2 - 20, 21)
        para(d, x + 10, yy2 + 52, s["deck"], F(SANS, 11), rw2 - 20, 14, (60, 60, 60))
    ay = ry + 3 * rh + 2 * 8 + 10
    ay = also_strip(d, ay, 96, ALSO[:6], 2, RED)
    footer(d, ay + 8)
    return im


def layout_E():
    # Grid: no big heroes; 12 equal panels + big date banner
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    y = masthead(d, NAVY)
    # date banner
    d.rectangle([M, y + 4, W - M, y + 52], fill=NAVY)
    d.text((M + 16, y + 14), "12 STORIES  •  6 REGIONS  •  ONE DAY", font=F(SANSB, 18), fill=(240, 200, 60))
    d.text((W - M - 16 - d.textlength("THURSDAY 3 DECEMBER 2026", font=F(SANSB, 18)), y + 14),
           "THURSDAY 3 DECEMBER 2026", font=F(SANSB, 18), fill=(255, 255, 255))
    panels = []
    for h in HEROES:
        panels.append((h["tag"], h["color"], h["title"], h["deck"]))
    panels += CARDS
    panels = panels[:12]
    py = y + 62
    ph, pw3 = 148, (CW - 24) // 3
    for i, (tag, col, t, dk) in enumerate(panels):
        x = M + (i % 3) * (pw3 + 12)
        yy = py + (i // 3) * (ph + 10)
        d.rectangle([x, yy, x + pw3, yy + ph], fill=CARD, outline=LGREY, width=1)
        d.rectangle([x, yy, x + pw3, yy + 5], fill=col)
        kicker(d, x + 10, yy + 13, tag, col, 11)
        para(d, x + 10, yy + 31, t, F(SERIFB, 19), pw3 - 20, 23)
        para(d, x + 10, yy + 82, dk, F(SANS, 12), pw3 - 20, 16, (60, 60, 60))
    ay = py + 4 * ph + 3 * 10 + 10
    ay = also_strip(d, ay, 92, ALSO[:6], 2, NAVY)
    footer(d, ay + 8)
    return im


def layout_F():
    # Classic broadsheet variant: navy accent, "IN BRIEF" top strip, 12 cards
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    y = masthead(d, NAVY)
    # in-brief strip instead of stats
    d.rectangle([M, y + 4, W - M, y + 58], fill=CREAM, outline=LGREY, width=1)
    d.text((M + 12, y + 12), "IN BRIEF —", font=F(SANSB, 13), fill=NAVY)
    para(d, M + 12, y + 30, "Senate sends the Epstein files bill to Trump  •  Kyiv hit, 24 killed  •  "
        "Xi hosts Kim in Beijing  •  Boat toll feared past 100 off Mauritania",
        F(SANS, 12), CW - 24, 16, INK)
    hy, hh = y + 66, 228
    w1, w2 = 500, 222
    hero(d, M, hy, w1, hh, HEROES[0], 30, 14, deck_max=3)
    hero(d, M + w1 + 12, hy, w2, hh, HEROES[1], 19, 12, deck_max=2, ill_h=80)
    hero(d, M + w1 + 12 + w2 + 12, hy, w2, hh, HEROES[2], 19, 12, deck_max=2, ill_h=80)
    cards12 = CARDS + EXTRA_CARDS
    cy = hy + hh + 6
    ch, cw3 = 106, (CW - 24) // 3
    for i, (tag, col, t, dk) in enumerate(cards12):
        card(d, M + (i % 3) * (cw3 + 12), cy + (i // 3) * (ch + 6), cw3, ch, tag, col, t, dk, deck_max=2)
    ay = cy + 4 * ch + 3 * 6 + 6
    ay = also_strip(d, ay, 68, ALSO[:4], 2, NAVY)
    footer(d, ay + 6)
    return im


LAYOUTS = {"A": layout_A, "B": layout_B, "C": layout_C, "D": layout_D, "E": layout_E, "F": layout_F}

if __name__ == "__main__":
    import sys
    only = sys.argv[1:] or list(LAYOUTS)
    for key in only:
        im = LAYOUTS[key]()
        p = os.path.join(OUT, f"cand-{key}.png")
        im.save(p, optimize=True)
        b = open(p, "rb").read()
        print(key, im.size, len(b), "bytes sha256", hashlib.sha256(b).hexdigest()[:16])
