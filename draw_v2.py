#!/usr/bin/env python3
"""news-image-20261203 — v2 REBUILD renderer.

Follows the top-10 feed pattern: 44 stories, 9 regions, 12 numbered leads each
with its own drawn scene, a pinned world map, a long ALSO tail with sources,
a DATE CHECK band and an AROUND THE CLOCK timeline. Classic broadsheet look
(kept from v1), structure rebuilt from the winners.
PIL + system fonts (Liberation Serif/Sans). Deterministic: same bytes every run.
Story set + sources: AUDIT-v2.md. The 3 v1 date risks are fixed here
(Gukesh Game 8, Nvidia Teter, Rajya Sabha vote).
"""
import hashlib
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

from draw_candidates import ill_beijing, ill_capitol, ill_kyiv as _ill_kyiv_v1, ill_sea


def ill_kyiv(d, x, y, w, h):
    """Night skyline, explosions, smoke — v2 fix: windows only in rows that fit
    inside the scene height (v1's 3x14px window rows bled below a 40px scene)."""
    d.rectangle([x, y, x + w, y + h], fill=DUSK)
    for bx, by, r in [(0.22, 0.30, 26), (0.62, 0.22, 32), (0.85, 0.42, 20)]:
        cx, cy = x + w * bx, y + h * by
        for rr, col in [(r, (255, 196, 0)), (r * 0.62, (255, 122, 26)), (r * 0.32, (255, 240, 180))]:
            pts = []
            for i in range(16):
                ang = i * math.pi / 8
                r2 = rr * (1 if i % 2 == 0 else 0.55)
                pts.append((cx + r2 * math.cos(ang), cy + r2 * math.sin(ang)))
            d.polygon(pts, fill=col)
    for sx, sy, r in [(0.30, 0.42, 16), (0.68, 0.36, 20), (0.55, 0.48, 13)]:
        d.ellipse([x + w * sx - r, y + h * sy - r, x + w * sx + r, y + h * sy + r], fill=(120, 120, 130))
    rnd = random.Random(7)
    nrows = 1 if h < 55 else (2 if h < 80 else 3)
    pitch = 12 if h < 80 else 14
    bx = x
    while bx < x + w:
        bw = rnd.randint(18, 42)
        bh = rnd.randint(int(h * 0.25), int(h * 0.55))
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(16, 18, 30))
        for wy in range(nrows):
            wyy = y + h - bh + 6 + wy * pitch
            if wyy + 5 > y + h:
                break
            for wx in range(max(1, bw // 14)):
                if rnd.random() < 0.5:
                    d.rectangle([bx + 4 + wx * 14, wyy, bx + 9 + wx * 14, wyy + 5], fill=(255, 200, 90))
        bx += bw + 3


def scene_into(im, x, y, w, h, ill):
    """Draw an illustration clipped to its scene box, so no shape can ever bleed
    into the text below (storm clouds, wave arcs, dust puffs all overhang)."""
    tmp = Image.new("RGB", (w, h))
    td = ImageDraw.Draw(tmp)
    ill(td, 0, 0, w, h)
    im.paste(tmp, (x, y))

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "candidates-v2")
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
GOLDLT = (240, 200, 60)
SKY = (168, 205, 230)
DUSK = (52, 58, 86)
MAPLAND = (216, 210, 196)
MAPLINE = (150, 144, 130)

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
    "INDIA": RED, "ASIA-PACIFIC": TEAL, "WEATHER": TEAL,
}

STATUS_COLOR = {"CONFIRMED": GREEN, "OFFICIAL": NAVY, "REPORTED": OCHRE, "TODAY": RED}

# ---------------------------------------------------------------- new illustrations
def ill_doc(d, x, y, w, h):
    """A file folder / document with a red seal — the Epstein files bill."""
    d.rectangle([x, y, x + w, y + h], fill=(233, 226, 205))
    dx, dy, dw, dh = x + w * 0.30, y + h * 0.12, w * 0.40, h * 0.76
    d.rectangle([dx, dy, dx + dw, dy + dh], fill=(255, 255, 255), outline=(120, 120, 120), width=1)
    d.polygon([(dx + dw, dy), (dx + dw, dy + h * 0.14), (dx + dw - w * 0.08, dy)], fill=(220, 220, 215))
    for i in range(4):
        ly = dy + dh * (0.20 + i * 0.16)
        d.rectangle([dx + dw * 0.12, ly, dx + dw * 0.88, ly + 3], fill=(150, 150, 145))
    cx, cy = x + w * 0.72, y + h * 0.68
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=RED, outline=(120, 10, 14), width=2)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], outline=(255, 255, 255), width=1)
    d.text((x + w * 0.06, y + h * 0.78), "FILES", font=F(SANSB, 13), fill=NAVY)


def ill_dollar(d, x, y, w, h):
    """Dark green field, big gold $ — the $1.5tn budget ask."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 68, 44))
    for sx, sy in [(0.12, 0.18), (0.85, 0.14), (0.88, 0.80), (0.10, 0.78)]:
        d.text((x + w * sx, y + h * sy), "*", font=F(SANSB, 14), fill=GOLDLT)
    s = "$1.5TN"
    f = F(SERIFB, 28)
    d.text((x + (w - d.textlength(s, font=f)) / 2, y + (h - 28) / 2), s, font=f, fill=GOLDLT)


def ill_satellite(d, x, y, w, h):
    """Dark sky, satellite with solar panels — Germany's space defence."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 24, 48))
    rnd = random.Random(11)
    for _ in range(26):
        sx, sy = rnd.random(), rnd.random()
        r = 1 if rnd.random() < 0.7 else 2
        d.ellipse([x + w * sx - r, y + h * sy - r, x + w * sx + r, y + h * sy + r], fill=(255, 255, 255))
    cx, cy = x + w * 0.5, y + h * 0.52
    d.rectangle([x + w * 0.10, cy - 8, x + w * 0.32, cy + 8], fill=(40, 90, 160), outline=(120, 180, 230), width=1)
    d.rectangle([x + w * 0.68, cy - 8, x + w * 0.90, cy + 8], fill=(40, 90, 160), outline=(120, 180, 230), width=1)
    d.rectangle([cx - 16, cy - 12, cx + 16, cy + 12], fill=(200, 200, 195), outline=(120, 120, 115), width=1)
    d.polygon([(cx, cy - 12), (cx + 12, cy - 26), (cx + 20, cy - 26), (cx + 6, cy - 12)], fill=(220, 220, 215))
    d.ellipse([x + w * 0.80, y + h * 0.16, x + w * 0.80 + 14, y + h * 0.16 + 14], fill=(240, 220, 140))


def ill_chess(d, x, y, w, h):
    """Chessboard strip, white king vs black king — Game 8, Gukesh must win.
    Board is 8 cols x 2 rows, sized to fit the scene (sq from the smaller side)."""
    d.rectangle([x, y, x + w, y + h], fill=(58, 40, 26))
    sq = min(w * 0.78 / 8, h * 0.86 / 2)
    bw, bh = sq * 8, sq * 2
    bx, by = x + (w - bw) / 2, y + (h - bh) / 2
    for r in range(2):
        for c in range(8):
            col = (232, 214, 170) if (r + c) % 2 == 0 else (120, 82, 52)
            d.rectangle([bx + c * sq, by + r * sq, bx + (c + 1) * sq, by + (r + 1) * sq], fill=col)
    # white king, left square of the bottom row
    kx, ky = bx + sq * 0.5, by + sq * 1.5
    kr = max(5, sq * 0.32)
    d.ellipse([kx - kr, ky - kr, kx + kr, ky + kr], fill=(255, 255, 255), outline=(60, 60, 60), width=1)
    d.line([(kx, ky - kr - 5), (kx, ky - kr + 2)], fill=(255, 255, 255), width=2)
    d.line([(kx - 3, ky - kr - 2), (kx + 3, ky - kr - 2)], fill=(255, 255, 255), width=2)
    # black king, right square of the top row
    kx2, ky2 = bx + sq * 7.5, by + sq * 0.5
    d.ellipse([kx2 - kr, ky2 - kr, kx2 + kr, ky2 + kr], fill=(30, 30, 30), outline=(200, 200, 200), width=1)
    d.line([(kx2, ky2 - kr - 5), (kx2, ky2 - kr + 2)], fill=(30, 30, 30), width=2)
    d.line([(kx2 - 3, ky2 - kr - 2), (kx2 + 3, ky2 - kr - 2)], fill=(30, 30, 30), width=2)


def ill_parliament(d, x, y, w, h):
    """Indian parliament — circular colonnaded building, sandstone red."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 214, 228))
    cx = x + w * 0.5
    d.rectangle([x + w * 0.10, y + h * 0.52, x + w * 0.90, y + h * 0.88], fill=(178, 84, 52))
    d.pieslice([cx - w * 0.22, y + h * 0.18, cx + w * 0.22, y + h * 0.62], 180, 360, fill=(198, 110, 70))
    d.rectangle([cx - w * 0.22, y + h * 0.40, cx + w * 0.22, y + h * 0.52], fill=(178, 84, 52))
    for i in range(7):
        colx = cx - w * 0.34 + i * w * 0.105
        d.rectangle([colx, y + h * 0.56, colx + w * 0.035, y + h * 0.84], fill=(232, 214, 170))
    d.rectangle([x + w * 0.06, y + h * 0.88, x + w * 0.94, y + h * 0.94], fill=(120, 90, 70))
    d.line([(cx, y + h * 0.06), (cx, y + h * 0.20)], fill=INK, width=2)
    d.polygon([(cx, y + h * 0.06), (cx + w * 0.10, y + h * 0.10), (cx, y + h * 0.14)], fill=(255, 153, 51))


def ill_crack(d, x, y, w, h):
    """A wall split by a demolition crack — settler outposts razed."""
    d.rectangle([x, y, x + w, y + h], fill=(210, 200, 180))
    for r in range(4):
        ly = y + h * (0.15 + r * 0.22)
        d.line([(x, ly), (x + w, ly)], fill=(160, 148, 128), width=1)
        for c in range(3):
            lx = x + w * (0.15 + c * 0.33) + (w * 0.16 if r % 2 else 0)
            d.line([(lx, ly), (lx, ly + h * 0.22)], fill=(160, 148, 128), width=1)
    # diagonal crack
    pts = [(x + w * 0.55, y), (x + w * 0.62, y + h * 0.25), (x + w * 0.50, y + h * 0.45),
           (x + w * 0.60, y + h * 0.65), (x + w * 0.48, y + h), (x + w * 0.42, y + h),
           (x + w * 0.52, y + h * 0.65), (x + w * 0.42, y + h * 0.45), (x + w * 0.54, y + h * 0.25),
           (x + w * 0.48, y)]
    d.polygon(pts, fill=(40, 32, 26))
    for sx, sy, r in [(0.30, 0.80, 9), (0.72, 0.82, 12), (0.55, 0.70, 7)]:
        d.ellipse([x + w * sx - r, y + h * sy - r, x + w * sx + r, y + h * sy + r], fill=(190, 180, 165))


def ill_fire(d, x, y, w, h):
    """Night buildings, flames — arson in Papua."""
    d.rectangle([x, y, x + w, y + h], fill=(32, 28, 40))
    for bx, bw, bh in [(0.06, 0.20, 0.42), (0.30, 0.16, 0.55), (0.50, 0.22, 0.38), (0.74, 0.18, 0.50)]:
        d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + bw), y + h], fill=(14, 14, 22))
    for fx, fh, col in [(0.20, 0.55, (255, 122, 26)), (0.38, 0.75, (255, 80, 20)),
                        (0.58, 0.60, (255, 160, 40)), (0.78, 0.68, (255, 110, 26))]:
        cx = x + w * fx
        base = y + h
        d.polygon([(cx - w * 0.09, base), (cx - w * 0.03, base - h * fh * 0.7),
                   (cx, base - h * fh), (cx + w * 0.04, base - h * fh * 0.6),
                   (cx + w * 0.09, base)], fill=col)
        d.polygon([(cx - w * 0.045, base), (cx, base - h * fh * 0.55),
                   (cx + w * 0.045, base)], fill=(255, 220, 120))


def ill_storm(d, x, y, w, h):
    """Dark cloud, rain, lightning — the California storm."""
    d.rectangle([x, y, x + w, y + h], fill=(70, 96, 128))
    for cx, cy, r in [(0.30, 0.30, 22), (0.52, 0.22, 28), (0.72, 0.32, 24), (0.42, 0.38, 26)]:
        d.ellipse([x + w * cx - r, y + h * cy - r, x + w * cx + r, y + h * cy + r], fill=(52, 58, 86))
    d.polygon([(x + w * 0.62, y + h * 0.30), (x + w * 0.52, y + h * 0.58),
               (x + w * 0.60, y + h * 0.58), (x + w * 0.54, y + h * 0.82),
               (x + w * 0.70, y + h * 0.52), (x + w * 0.61, y + h * 0.52),
               (x + w * 0.70, y + h * 0.30)], fill=(255, 220, 60))
    for rx in (0.12, 0.28, 0.44, 0.82, 0.92):
        d.line([(x + w * rx, y + h * 0.62), (x + w * rx - 6, y + h * 0.92)], fill=(150, 190, 220), width=2)


def ill_chip(d, x, y, w, h):
    """A green AI chip with pins — Nvidia's top lawyer, chips in China."""
    d.rectangle([x, y, x + w, y + h], fill=(20, 40, 60))
    cx, cy = x + w * 0.5, y + h * 0.52
    s = min(w, h) * 0.42
    for i in range(5):
        yy = cy - s / 2 + i * s / 4
        d.line([(cx - s / 2 - 12, yy), (cx - s / 2, yy)], fill=(150, 190, 220), width=2)
        d.line([(cx + s / 2, yy), (cx + s / 2 + 12, yy)], fill=(150, 190, 220), width=2)
        xx = cx - s / 2 + i * s / 4
        d.line([(xx, cy - s / 2 - 12), (xx, cy - s / 2)], fill=(150, 190, 220), width=2)
        d.line([(xx, cy + s / 2), (xx, cy + s / 2 + 12)], fill=(150, 190, 220), width=2)
    d.rectangle([cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2], fill=(18, 110, 70), outline=(120, 220, 160), width=2)
    d.rectangle([cx - s / 4, cy - s / 4, cx + s / 4, cy + s / 4], fill=(12, 70, 46))
    d.text((cx - 5, cy - 8), "AI", font=F(SANSB, 13), fill=(220, 255, 230))

# ---------------------------------------------------------------- story data (AUDIT-v2.md)
# lead: tag, color, title, deck (<=72 chars, 2 lines), source, status, ill, lon, lat
LEADS = [
    dict(tag="CHINA  •  ASIA", color=RED, title="KIM ENDS BEIJING VISIT, HEADS HOME",
         deck="First state visit since 1982 ends in talks and a banquet; Xi pledges closer ties.",
         source="REUTERS", status="CONFIRMED", ill=ill_beijing, lon=116.4, lat=39.9),
    dict(tag="UNITED STATES", color=TEAL, title="EPSTEIN FILES BILL HEADS TO TRUMP",
         deck="The Senate passes the bill to release the Epstein files.",
         source="REUTERS", status="CONFIRMED", ill=ill_capitol, lon=-77.0, lat=38.9, dx=0, dy=0),
    dict(tag="UKRAINE  •  EUROPE", color=NAVY, title="KYIV HIT AS 24 KILLED ACROSS UKRAINE",
         deck="Russian strikes damage the German embassy in Kyiv.",
         source="BBC", status="CONFIRMED", ill=ill_kyiv, lon=30.5, lat=50.4),
    dict(tag="INDIA  •  ASIA", color=RED, title="RAJYA SABHA VOTES ON DELIMITATION TODAY",
         deck="The upper house votes on delimitation and women's quota bills.",
         source="IANS", status="TODAY", ill=ill_parliament, lon=77.2, lat=28.6),
    dict(tag="UNITED STATES  •  TECH", color=PURPLE, title="NVIDIA'S TOP LAWYER CONTRADICTS HUANG",
         deck="Teter answers in detail, contradicting Huang's testimony.",
         source="REUTERS", status="CONFIRMED", ill=ill_chip, lon=-77.0, lat=38.9, dx=11, dy=-11),
    dict(tag="SPORT  •  CHESS", color=GOLD, title="GUKESH MUST WIN GAME 8 TO SAVE TITLE",
         deck="With White today, the champion trails 4.5–2.5 and must win.",
         source="FIDE", status="TODAY", ill=ill_chess, lon=6.1, lat=46.2),
    dict(tag="UNITED STATES", color=TEAL, title="TRUMP SEEKS $1.5TN MILITARY BUDGET",
         deck="The president urges Congress to pass a $1.5 trillion budget.",
         source="REUTERS", status="REPORTED", ill=ill_dollar, lon=-77.0, lat=38.9, dx=-11, dy=9),
    dict(tag="EUROPE", color=NAVY, title="GERMANY PLANS €6.7BN SPACE DEFENCE",
         deck="Berlin moves to shield its armed forces in orbit.",
         source="REUTERS", status="REPORTED", ill=ill_satellite, lon=13.4, lat=52.5),
    dict(tag="AFRICA", color=GREEN, title="BOAT TOLL FEARED PAST 100 OFF MAURITANIA",
         deck="A migrant boat bound for Spain capsizes near Nouadhibou.",
         source="IOM / UN", status="REPORTED", ill=ill_sea, lon=-17.0, lat=20.9),
    dict(tag="MIDDLE EAST", color=OCHRE, title="ISRAEL RAZES SIX SETTLER OUTPOSTS",
         deck="Troops demolish outposts linked to attacks on Palestinians.",
         source="REUTERS", status="CONFIRMED", ill=ill_crack, lon=35.2, lat=31.9),
    dict(tag="ASIA-PACIFIC", color=TEAL, title="SIX KILLED AS ARSON TORCHES PAPUA TOWN",
         deck="Attackers torch dozens of buildings in Indonesia's Papua.",
         source="REUTERS", status="CONFIRMED", ill=ill_fire, lon=140.0, lat=-4.0),
    dict(tag="UNITED STATES  •  WEATHER", color=TEAL, title="STORM THREATENS SOUTHERN CALIFORNIA",
         deck="A powerful Pacific storm brings heavy rain and flooding.",
         source="NWS", status="TODAY", ill=ill_storm, lon=-117.0, lat=34.0),
]

# ALSO one-liners, shortened to fit one column line; (text, source)
ALSO = [
    ("UAE quits Sudan peace group", "Reuters"),
    ("Rubio warns of 'unimaginable' spillover", "Reuters"),
    ("Pakistan PM holds talks in Moscow", "Reuters"),
    ("UN: Israel may have committed war crimes in Lebanon", "UN"),
    ("Estonia closes its border with Russia indefinitely", "Reuters"),
    ("Senegal asks TikTok to remove migrant-boat content", "Reuters"),
    ("US judge approves a $35m Epstein estate settlement", "Reuters"),
    ("SpaceX targets 4 December for its 15th booster flight", "SpaceX"),
    ("Tusk: ex-government wiretapped his calls", "Reuters"),
    ("US Treasury: Iran isolation campaign is working", "Reuters"),
    ("Israel tests Arrow-4 missile defence — a success", "Reuters"),
    ("Three children killed in Pakistan blast", "Reuters"),
    ("Indian youth wing protests parliament expansion bills", "Reuters"),
    ("UN rights chief: act on Israel-Hezbollah violations", "Reuters"),
    ("Eurozone inflation eases to 3.7% in November", "Eurostat"),
    ("Russian ship Baltic Leader believed sunk off Egypt", "Reuters"),
    ("World Liberty token falls to 1¢; $1.84bn lost", "Reuters"),
    ("Canada reports AI-assisted cyberattack", "Reuters"),
    ("Dutch PM: US ASML curbs 'extremely unwise'", "Reuters"),
    ("UK summons Chinese ambassador", "Reuters"),
    ("Kim ends China visit, leaves by special train", "Reuters"),
    ("Chinese cloud giants shift budgets to domestic chips", "Reuters"),
    ("Nvidia's top servers reached Chinese firms", "NYT"),
    ("OpenAI models solve UK's 'hardest' cybersecurity test", "UK"),
    ("Poverty in France hits a 20-year high", "INSEE"),
    ("UK Parliament bans smart glasses over privacy", "UK Parl."),
    ("Two AAP MLAs quit, switch to BJP ahead of Punjab polls", "India"),
    ("South Africa beat Bangladesh in 1st ODI", "Cricbuzz"),
    ("Scientists find traces of an ancient mountain range", "The Conv."),
    ("Floodwaters sweep Tijuana in Pacific storms", "Reuters"),
    ("Peru: complaint vs ex-president Boluarte advances", "Peru News"),
    ("Coalition wins Victorian election in Australia", "ABC"),
]

STATS = [
    ("24", "KILLED IN KYIV STRIKES"),
    ("363–166", "LOK SABHA VOTE, TUESDAY"),
    ("4.5–2.5", "SINDAROV LEADS GUKESH"),
    ("$1.5TN", "TRUMP'S MILITARY BUDGET ASK"),
]

DATE_CHECK = [
    "Alaska quake 29–30 Nov", "Mexico quake 30 Nov", "China space test 1 Dec",
    "Buffett dies 1 Dec", "Kim arrives Beijing 1 Dec", "Chess Game 7 on 2 Dec",
]

TIMELINE = [
    ("00:14 UTC", "Moscow talks"),
    ("11:00 IST", "Rajya Sabha votes"),
    ("AFTERNOON", "Kyiv toll 24"),
    ("EVENING", "Game 8 in Geneva"),
    ("TONIGHT", "SpaceX targets Dec 4 flight"),
]

SOURCES_LINE = ("Sources: Reuters, BBC, AP, UN News, IOM, IANS, NDTV, The Hindu, FIDE, "
                "NYT, NASA, Eurostat, INSEE, Peru News, ABC")

M = 28
CW = W - 2 * M


def masthead_v2(d, accent=RED, title_size=50):
    d.rectangle([0, 0, W, H], fill=PAPER)
    d.text((M, 12), "ONE DAY  •  ONE PAGE  •  THE WORLD", font=F(SANSB, 12), fill=GREY)
    badge = "44 STORIES  •  9 REGIONS  •  12 LEADS"
    d.text((W - M - d.textlength(badge, font=F(SANSB, 12)), 12), badge, font=F(SANSB, 12), fill=GREY)
    t = "THE WORLD IN ONE DAY"
    f = F(SERIFB, title_size)
    d.text(((W - d.textlength(t, font=f)) / 2, 24), t, font=f, fill=INK)
    rule(d, M, 88, W - M, 3)
    rule(d, M, 94, W - M, 1)
    dt = "THURSDAY  3  DECEMBER  2026"
    f2 = F(SANSB, 18)
    d.text(((W - d.textlength(dt, font=f2)) / 2, 98), dt, font=f2, fill=accent)
    sub = "The day's most consequential stories, from every region — read it in one minute"
    f3 = F(SERIFI, 13)
    d.text(((W - d.textlength(sub, font=f3)) / 2, 118), sub, font=f3, fill=GREY)
    return 138


def stat_strip_v2(d, y, accent=RED):
    rule(d, M, y, W - M, 1)
    colw = CW / 4
    for i, (num, lab) in enumerate(STATS):
        x = M + i * colw + (10 if i else 0)
        d.text((x, y + 5), num, font=F(SERIFB, 22), fill=accent)
        para(d, x, y + 32, lab, F(SANSB, 9), colw - 20, 12, GREY)
        if i:
            d.line([(M + i * colw, y + 5), (M + i * colw, y + 46)], fill=LGREY, width=1)
    rule(d, M, y + 48, W - M, 1)
    return y + 54


def lead_card(im, d, x, y, w, h, lead, num, title_size=15, deck_size=10, scene_h=44):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=INK, width=1)
    scene_into(im, x + 1, y + 1, w - 2, scene_h - 1, lead["ill"])
    # number badge on the scene
    bx, by, bs = x + 5, y + 5, 19
    d.rectangle([bx, by, bx + bs, by + bs], fill=RED)
    ns = str(num)
    nf = F(SANSB, 12)
    d.text((bx + (bs - d.textlength(ns, font=nf)) / 2, by + 3), ns, font=nf, fill=(255, 255, 255))
    yy = y + scene_h + 5
    # kicker left, status right
    d.text((x + 10, yy), lead["tag"], font=F(SANSB, 10), fill=lead["color"])
    st = "● " + lead["status"]
    sf = F(SANSB, 9)
    d.text((x + w - 10 - d.textlength(st, font=sf), yy + 1), st, font=sf, fill=STATUS_COLOR[lead["status"]])
    yy += 15
    tfont = F(SERIFB, title_size)
    tlines = trunc_lines(d, lead["title"], tfont, w - 20, 2, title_size + 3)
    yy = para_lines(d, x + 10, yy, tlines, tfont, title_size + 3)
    yy += 2
    dfont = F(SANS, deck_size)
    dlines = trunc_lines(d, lead["deck"], dfont, w - 20, 2, deck_size + 3)
    yy = para_lines(d, x + 10, yy, dlines, dfont, deck_size + 3, (60, 60, 60))
    # source, bottom-left
    d.text((x + 10, y + h - 13), lead["source"], font=F(SANSB, 8), fill=GREY)
    return y + h


def hero_card(im, d, x, y, w, h, lead, num, title_size=26, deck_size=13, scene_h=110):
    """Big hero card (variant B): large scene, big title."""
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=INK, width=1)
    scene_into(im, x + 1, y + 1, w - 2, scene_h - 1, lead["ill"])
    bx, by, bs = x + 8, y + 8, 24
    d.rectangle([bx, by, bx + bs, by + bs], fill=RED)
    ns = str(num)
    nf = F(SANSB, 15)
    d.text((bx + (bs - d.textlength(ns, font=nf)) / 2, by + 4), ns, font=nf, fill=(255, 255, 255))
    yy = y + scene_h + 8
    d.text((x + 12, yy), lead["tag"], font=F(SANSB, 11), fill=lead["color"])
    st = "● " + lead["status"]
    sf = F(SANSB, 10)
    d.text((x + w - 12 - d.textlength(st, font=sf), yy + 1), st, font=sf, fill=STATUS_COLOR[lead["status"]])
    yy += 17
    tfont = F(SERIFB, title_size)
    tlines = trunc_lines(d, lead["title"], tfont, w - 24, 2, title_size + 4)
    yy = para_lines(d, x + 12, yy, tlines, tfont, title_size + 4)
    yy += 3
    dfont = F(SANS, deck_size)
    dlines = trunc_lines(d, lead["deck"], dfont, w - 24, 2, deck_size + 4)
    para_lines(d, x + 12, yy, dlines, dfont, deck_size + 4, (60, 60, 60))
    d.text((x + 12, y + h - 15), lead["source"], font=F(SANSB, 9), fill=GREY)
    return y + h


# ---------------------------------------------------------------- world map
CONTINENTS = {
    "N AMERICA": [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66), (-75, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 42), (-75, 35), (-80, 26), (-85, 20), (-90, 15), (-95, 16), (-100, 20), (-105, 22), (-110, 25), (-115, 30), (-120, 34), (-125, 40), (-125, 48), (-130, 55), (-140, 60), (-155, 58), (-165, 60)],
    "S AMERICA": [(-80, 10), (-75, 8), (-70, 10), (-60, 8), (-52, 5), (-50, 0), (-45, -5), (-40, -10), (-35, -15), (-40, -22), (-48, -28), (-55, -35), (-62, -40), (-68, -50), (-70, -55), (-73, -50), (-73, -40), (-72, -30), (-70, -20), (-75, -15), (-80, -10)],
    "EUROPE": [(-10, 36), (-9, 43), (-2, 48), (0, 50), (3, 52), (8, 55), (10, 58), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (30, 70), (20, 70), (15, 68), (10, 64), (5, 60), (5, 58), (-5, 50), (-10, 43)],
    "AFRICA": [(-17, 15), (-15, 25), (-10, 30), (-5, 35), (0, 36), (10, 37), (20, 32), (30, 31), (32, 28), (35, 22), (38, 18), (40, 15), (43, 11), (48, 10), (51, 12), (48, 5), (42, 0), (40, -10), (35, -20), (32, -28), (28, -33), (20, -35), (15, -30), (12, -20), (12, -10), (9, 0), (8, 4), (0, 5), (-8, 5), (-13, 8), (-17, 12)],
    "ASIA": [(30, 70), (40, 72), (60, 73), (80, 73), (100, 76), (120, 76), (140, 72), (160, 70), (170, 66), (178, 65), (170, 60), (162, 58), (158, 52), (150, 60), (142, 55), (140, 50), (135, 43), (130, 38), (127, 35), (122, 32), (120, 28), (115, 23), (110, 20), (105, 10), (100, 8), (98, 12), (95, 16), (92, 20), (90, 22), (88, 22), (85, 20), (80, 15), (77, 8), (75, 12), (72, 20), (68, 23), (65, 25), (60, 25), (57, 26), (55, 28), (52, 29), (50, 30), (48, 30), (44, 29), (40, 32), (36, 36), (33, 36), (30, 36), (28, 40), (28, 45), (30, 50), (30, 55), (30, 60), (30, 65)],
    "OCEANIA": [(113, -22), (114, -30), (115, -35), (120, -35), (125, -33), (130, -32), (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
}


def map_band(d, y, h, leads=LEADS, title="WHERE IT HAPPENED — THE 12 LEADS, PINNED"):
    d.rectangle([M, y, W - M, y + h], fill=(245, 240, 228), outline=LGREY, width=1)
    d.text((M + 12, y + 7), title, font=F(SANSB, 11), fill=NAVY)
    mx, my, mw, mh = M + 6, y + 26, CW - 12, h - 32

    def proj(lon, lat):
        return (mx + (lon + 168) / 360 * mw, my + (72 - lat) / 128 * mh)

    for name, pts in CONTINENTS.items():
        d.polygon([proj(lon, lat) for lon, lat in pts], fill=MAPLAND, outline=MAPLINE)
    for i, lead in enumerate(leads, 1):
        px, py = proj(lead["lon"], lead["lat"])
        px += lead.get("dx", 0)
        py += lead.get("dy", 0)
        r = 8
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255), width=1)
        ns = str(i)
        nf = F(SANSB, 9)
        d.text((px - d.textlength(ns, font=nf) / 2, py - 6), ns, font=nf, fill=(255, 255, 255))
    return y + h


def also_block(d, y, h, items, cols=3, title=None):
    title = title or f"ALSO TODAY — {len(items)} MORE STORIES"
    d.rectangle([M, y, W - M, y + h], fill=NAVY)
    d.text((M + 14, y + 8), title, font=F(SANSB, 12), fill=GOLDLT)
    colw = (CW - 28) / cols
    rows = (len(items) + cols - 1) // cols
    rh = (h - 34) / rows
    for i, (it, src) in enumerate(items):
        c, r = i % cols, i // cols
        x = M + 14 + c * colw
        yy = y + 30 + r * rh
        d.text((x, yy), "—", font=F(SANSB, 11), fill=GOLDLT)
        f = F(SANS, 10)
        s = it + "  ·  " + src
        if d.textlength(s, font=f) > colw - 24:
            s = it
            while s and d.textlength(s + " …  ·  " + src, font=f) > colw - 24:
                s = s[:-1].rstrip()
            s = s + " …  ·  " + src
        d.text((x + 14, yy), s, font=f, fill=(235, 235, 230))
    return y + h


def datecheck_band(d, y):
    d.text((M, y), "DATE CHECK — NOT 3 DECEMBER:", font=F(SANSB, 11), fill=RED)
    items = "  •  ".join(DATE_CHECK)
    d.text((M, y + 15), items, font=F(SANS, 10), fill=INK)
    return y + 30


def timeline_band(d, y):
    parts = []
    for t, what in TIMELINE:
        parts.append(f"{t}  {what}")
    line = "AROUND THE CLOCK:  " + "   •   ".join(parts)
    d.text((M, y), line, font=F(SANS, 10), fill=GREY)
    return y + 16


def footer_v2(d, y):
    rule(d, M, y, W - M, 2)
    l1 = "Every story happened or was first reported on Thursday 3 December 2026  •  Scenes are drawn, not photographs"
    d.text(((W - d.textlength(l1, font=F(SANS, 11))) / 2, y + 7), l1, font=F(SANS, 11), fill=GREY)
    d.text(((W - d.textlength(SOURCES_LINE, font=F(SANS, 9))) / 2, y + 22), SOURCES_LINE, font=F(SANS, 9), fill=GREY)
    return y + 36

# ---------------------------------------------------------------- layouts
def layout_A():
    """Dense winner-pattern: 12 leads (4x3) + map + ALSO 32 + DATE CHECK + timeline.
    44 stories."""
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    masthead_v2(d)
    stat_strip_v2(d, 142)
    # 12 leads, 4 cols x 3 rows, card 234x138, scene 40
    cw4 = 234
    for i, lead in enumerate(LEADS):
        x = M + (i % 4) * (cw4 + 10)
        y = 204 + (i // 4) * (138 + 8)
        lead_card(im, d, x, y, cw4, 138, lead, i + 1, title_size=15, deck_size=10, scene_h=40)
    map_band(d, 642, 104)
    also_block(d, 754, 168, ALSO, 3)
    datecheck_band(d, 928)
    timeline_band(d, 962)
    footer_v2(d, 982)
    return im


def layout_B():
    """Hero-led: 3 big heroes + 6 leads (3x2) + map + ALSO 24 + DATE CHECK.
    33 stories — tests big images vs breadth."""
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    masthead_v2(d)
    stat_strip_v2(d, 142)
    # heroes: lead 500 wide + two narrow 222, h=204
    hy, hh = 204, 204
    hero_card(im, d, M, hy, 500, hh, LEADS[0], 1, title_size=26, deck_size=12, scene_h=110)
    hero_card(im, d, M + 512, hy, 222, hh, LEADS[1], 2, title_size=16, deck_size=11, scene_h=80)
    hero_card(im, d, M + 746, hy, 222, hh, LEADS[2], 3, title_size=16, deck_size=11, scene_h=80)
    # 6 leads (4..9), 3 cols x 2 rows, card 316x132, scene 36, title 14
    cw3 = 316
    for i, lead in enumerate(LEADS[3:9], 4):
        x = M + ((i - 4) % 3) * (cw3 + 10)
        y = 416 + ((i - 4) // 3) * (132 + 8)
        lead_card(im, d, x, y, cw3, 132, lead, i, title_size=14, deck_size=10, scene_h=36)
    map_band(d, 696, 100)
    # ALSO 24: demoted leads 10-12 as one-liners + first 21 ALSO items
    demoted = [
        ("Israel razes six settler outposts", "Reuters"),
        ("Six killed as arson torches Papua town", "Reuters"),
        ("Storm threatens southern California with floods", "NWS"),
    ]
    also_b = demoted + ALSO[:21]
    also_block(d, 804, 136, also_b, 3, title="ALSO TODAY — 24 MORE STORIES")
    datecheck_band(d, 946)
    footer_v2(d, 982)
    return im


def layout_C():
    """Map-first: map right under the stat strip + 12 leads + ALSO 24 + DATE CHECK
    + timeline. 36 stories — tests map-first hierarchy."""
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    masthead_v2(d)
    stat_strip_v2(d, 142)
    map_band(d, 204, 118)
    cw4 = 234
    for i, lead in enumerate(LEADS):
        x = M + (i % 4) * (cw4 + 10)
        y = 330 + (i // 4) * (142 + 8)
        lead_card(im, d, x, y, cw4, 142, lead, i + 1, title_size=15, deck_size=10, scene_h=40)
    also_block(d, 780, 136, ALSO[:24], 3, title="ALSO TODAY — 24 MORE STORIES")
    datecheck_band(d, 922)
    timeline_band(d, 956)
    footer_v2(d, 978)
    return im


LAYOUTS = {"A": layout_A, "B": layout_B, "C": layout_C}

if __name__ == "__main__":
    import sys
    only = sys.argv[1:] or list(LAYOUTS)
    for key in only:
        im = LAYOUTS[key]()
        p = os.path.join(OUT, f"cand-v2-{key}.png")
        im.save(p, optimize=True)
        b = open(p, "rb").read()
        print(key, im.size, len(b), "bytes sha256", hashlib.sha256(b).hexdigest()[:16])
