#!/usr/bin/env python3
"""news-image-20261203 — v3 GRIND renderer.

Applies the News 29 top 1-2 pattern (@mals620, @icantcodefyi — studied from
news29-top1.webp / news29-top2.webp) to the v2 page:
  (1) a HERO with a DRAWN DATA CHART (top 1-2 use a Spain hemicycle) — here the
      Lok Sabha vote 363-166 as a stacked bar with the two-thirds bar marked,
      plus a chess score bar in variant A;
  (2) a per-REGION COUNT STRIP summing to the story total (top 2);
  (3) a CHIP LEGEND defining OFFICIAL / CONFIRMED / REPORTED / TODAY (top 1-2);
  (4) NUMBERED ALSO items 13-44 with sources (top 1-2);
  (5) a MAP PIN LEGEND listing each numbered place (top 1-2).
Also fixes the v2 duplicate: ALSO #33 "Kim ends China visit" duplicated lead #1 —
replaced with a verified 3 Dec story: yen slides to 161.47 per dollar, a
four-month low (Argus weekly recap 12-03; swarms.news 3 Dec digest; One Turn
Japan, Thu 3 Dec; Reuters market story). Japan had no story in v2.
All v2 date fixes stay: Gukesh Game 8, Nvidia Teter, Rajya Sabha vote today,
Kim "ends visit". Total stays 44 stories, 9 regions, 12 leads.
PIL + Liberation fonts, deterministic. Story set: AUDIT-v2.md + AUDIT-v3 note.
"""
import hashlib
import os

from PIL import Image, ImageDraw

from draw_v2 import (
    LEADS, ALSO, DATE_CHECK, TIMELINE, SOURCES_LINE,
    masthead_v2, stat_strip_v2, lead_card, hero_card, map_band,
    datecheck_band, timeline_band, footer_v2, scene_into,
    F, SERIFB, SANSB, SANS,
    W, H, M, CW, PAPER, INK, RED, NAVY, GREY, LGREY, CARD, GREEN, OCHRE,
    GOLD, GOLDLT, TEAL, PURPLE, STATUS_COLOR,
    ill_beijing, ill_capitol, ill_kyiv, ill_sea, ill_doc, ill_dollar,
    ill_satellite, ill_chess, ill_parliament, ill_chip, ill_crack,
    ill_fire, ill_storm,
)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "candidates-v3")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- story set v3
# ALSO #33 (index 20) replaced: yen story, verified 3 Dec 2026, Reuters.
ALSO_V3 = list(ALSO)
ALSO_V3[20] = ("Yen slides to 161.47 per dollar, a four-month low", "Reuters")
# Display shortenings (same verified stories; long lines truncated with "…" in
# the first render pass): keep one-liners inside one column line.
ALSO_V3[6] = ("US judge OKs $35m Epstein estate deal", "Reuters")
ALSO_V3[12] = ("Indian youth wing protests expansion bills", "Reuters")
ALSO_V3[15] = ("Russian ship Baltic Leader feared sunk off Egypt", "Reuters")
ALSO_V3[26] = ("Two AAP MLAs quit, switch to BJP", "India")
ALSO_V3[30] = ("Peru: complaint vs ex-president Boluarte", "Peru News")
ALSO_V3[5] = ("Senegal asks TikTok to remove boat content", "Reuters")
ALSO_V3[7] = ("SpaceX targets Dec 4 for 15th booster flight", "SpaceX")
ALSO_V3[21] = ("Chinese cloud giants shift to domestic chips", "Reuters")
ALSO_V3[28] = ("Scientists find traces of ancient mountains", "The Conv.")

# Region counts, every story assigned to exactly one region; sum = 44.
# E ASIA 3 (Kim, yen, cloud) · S ASIA 5 (Rajya Sabha, Pak PM, Pak blast,
# Indian youth, AAP) · SE ASIA 1 (Papua) · MIDEAST 5 (Israel outposts, UAE,
# UN Lebanon, Arrow-4, UN rights) · EUROPE 12 (Kyiv, Gukesh, Germany, Rubio,
# Estonia, Tusk, Eurozone, Dutch PM, UK summons, OpenAI UK, France, UK Parl.)
# · AFRICA 4 (Mauritania, Senegal, ship Egypt, SA cricket) · N AMER 11
# (Epstein bill, Nvidia, Trump budget, California, US judge, SpaceX, US
# Treasury, World Liberty, Canada, Nvidia servers, Tijuana) · S AMER 1 (Peru)
# · OCEANIA 1 (Victoria) · GLOBAL 1 (ancient mountain range).
REGION_STRIP = ("E. ASIA 3  ·  S. ASIA 5  ·  SE ASIA 1  ·  MIDEAST 5  ·  EUROPE 12  ·  "
                "AFRICA 4  ·  N. AMER. 11  ·  S. AMER. 1  ·  OCEANIA 1  ·  GLOBAL 1   =  44")

PLACE = {
    "KIM ENDS BEIJING VISIT, HEADS HOME": "Beijing",
    "EPSTEIN FILES BILL HEADS TO TRUMP": "Washington",
    "KYIV HIT AS 24 KILLED ACROSS UKRAINE": "Kyiv",
    "RAJYA SABHA VOTES ON DELIMITATION TODAY": "New Delhi",
    "NVIDIA'S TOP LAWYER CONTRADICTS HUANG": "Washington",
    "GUKESH MUST WIN GAME 8 TO SAVE TITLE": "Geneva",
    "TRUMP SEEKS $1.5TN MILITARY BUDGET": "Washington",
    "GERMANY PLANS €6.7BN SPACE DEFENCE": "Berlin",
    "BOAT TOLL FEARED PAST 100 OFF MAURITANIA": "Nouadhibou",
    "ISRAEL RAZES SIX SETTLER OUTPOSTS": "West Bank",
    "SIX KILLED AS ARSON TORCHES PAPUA TOWN": "Papua",
    "STORM THREATENS SOUTHERN CALIFORNIA": "California",
}

BY_TITLE = {l["title"]: l for l in LEADS}


def lead(title, ill=None):
    d = dict(BY_TITLE[title])
    d["place"] = PLACE[title]
    if ill is not None:
        d["ill"] = ill
    return d


# ---------------------------------------------------------------- chart illustrations
def ill_votebar(d, x, y, w, h):
    """Lok Sabha vote, Tuesday: 363 FOR vs 166 AGAINST of 529, two-thirds bar 353.
    Drawn data chart (the top 1-2 hemicycle, in bar form — more legible here)."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 32, 56))
    if h >= 80:
        d.text((x + 10, y + 7), "LOK SABHA VOTE  •  TUESDAY", font=F(SANSB, 11), fill=(220, 220, 210))
        bx, by, bw, bh = x + 10, y + 26, w - 20, 30
        d.text((x + 10, y + h - 20), "529 VOTES CAST  •  PASSED  •  ⅔ BAR 353",
               font=F(SANSB, 10), fill=(180, 180, 170))
    else:
        # compact: bar + caption below (the red segment is too narrow to
        # hold "166 AGAINST" inside it at this width)
        bx, by, bw, bh = x + 8, y + 6, w - 16, 14
        fw = bw * 363 / 529
        d.rectangle([bx, by, bx + fw, by + bh], fill=(46, 110, 55))
        d.rectangle([bx + fw, by, bx + bw, by + bh], fill=(176, 30, 36))
        tx = bx + bw * 353 / 529
        d.line([(tx, by - 3), (tx, by + bh + 3)], fill=(255, 255, 255), width=2)
        cap = "363 FOR  •  166 AGAINST"
        d.text(((w - d.textlength(cap, font=F(SANSB, 10))) / 2 + x, y + h - 14),
               cap, font=F(SANSB, 10), fill=(255, 255, 255))
        return
    fw = bw * 363 / 529
    d.rectangle([bx, by, bx + fw, by + bh], fill=(46, 110, 55))
    d.rectangle([bx + fw, by, bx + bw, by + bh], fill=(176, 30, 36))
    # two-thirds tick at 353/529
    tx = bx + bw * 353 / 529
    d.line([(tx, by - 4), (tx, by + bh + 4)], fill=(255, 255, 255), width=2)
    fs = 15 if h >= 80 else 11
    fnum = F(SERIFB, fs)
    d.text((bx + 8, by + (bh - fs) / 2 - 1), "363 FOR", font=fnum, fill=(255, 255, 255))
    ag = "166 AGAINST"
    d.text((bx + bw - 8 - d.textlength(ag, font=fnum), by + (bh - fs) / 2 - 1),
           ag, font=fnum, fill=(255, 255, 255))


def ill_scorebar(d, x, y, w, h):
    """Chess title match: Sindarov 4.5 — Gukesh 2.5, 7 of 14 games played,
    first to 7.5. Legend above the bar (labels never sit inside a segment
    too narrow to hold them), bar below, caption at the bottom."""
    d.rectangle([x, y, x + w, y + h], fill=(58, 40, 26))
    d.text((x + 10, y + 7), "TITLE MATCH  •  GENEVA", font=F(SANSB, 11), fill=(230, 220, 200))
    fnum = F(SERIFB, 15)
    d.rectangle([x + 10, y + 26, x + 22, y + 38], fill=(178, 140, 30))
    d.text((x + 27, y + 25), "SINDAROV 4.5", font=fnum, fill=(255, 255, 255))
    g = "GUKESH 2.5"
    gx = x + w - 10 - d.textlength(g, font=fnum) - 16
    d.rectangle([gx, y + 26, gx + 12, y + 38], fill=(232, 214, 170))
    d.text((gx + 17, y + 25), g, font=fnum, fill=(255, 255, 255))
    bx, by, bw, bh = x + 10, y + 46, w - 20, 20
    s_w = bw * 4.5 / 14
    g_w = bw * 2.5 / 14
    d.rectangle([bx, by, bx + s_w, by + bh], fill=(178, 140, 30))
    d.rectangle([bx + s_w, by, bx + s_w + g_w, by + bh], fill=(232, 214, 170))
    d.rectangle([bx + s_w + g_w, by, bx + bw, by + bh], fill=(38, 28, 20),
                outline=(120, 100, 70), width=1)
    d.text((x + 10, y + h - 20), "FIRST TO 7.5  •  7 OF 14 PLAYED", font=F(SANSB, 10), fill=(210, 200, 180))


# ---------------------------------------------------------------- new bands
def region_strip(d, y):
    d.rectangle([M, y, W - M, y + 16], fill=NAVY)
    f = F(SANSB, 10)
    d.text(((W - d.textlength(REGION_STRIP, font=f)) / 2, y + 3), REGION_STRIP,
           font=f, fill=(255, 255, 255))
    return y + 16


def legend_band(d, y):
    """Chip definitions, top 1-2 style. One line, 9px."""
    parts = [("OFFICIAL", NAVY, "an authority's own word or count"),
             ("CONFIRMED", GREEN, "two or more outlets"),
             ("REPORTED", OCHRE, "one outlet or monitor"),
             ("TODAY", RED, "happening today")]
    x = M
    for name, col, defi in parts:
        f = F(SANSB, 9)
        bw = d.textlength(name, font=f) + 10
        d.rectangle([x, y, x + bw, y + 12], fill=col)
        d.text((x + 5, y + 1), name, font=f, fill=(255, 255, 255))
        x += bw + 5
        d.text((x, y + 1), defi, font=F(SANS, 9), fill=GREY)
        x += d.textlength(defi, font=F(SANS, 9)) + 16
    return y + 14


def also_block_v3(d, y, h, items, cols=3, start=13, title=None):
    """ALSO block with numbered items (top 1-2 style: '14 Kyiv: ...')."""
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
        num = str(start + i)
        nf = F(SANSB, 10)
        d.text((x, yy), num, font=nf, fill=GOLDLT)
        f = F(SANS, 10)
        s = it + "  ·  " + src
        tx = x + d.textlength(num + "  ", font=nf)
        if d.textlength(s, font=f) > colw - 24 - d.textlength(num + "  ", font=nf):
            s = it
            while s and d.textlength(s + " …  ·  " + src, font=f) > colw - 24 - d.textlength(num + "  ", font=nf):
                s = s[:-1].rstrip()
            s = s + " …  ·  " + src
        d.text((tx, yy), s, font=f, fill=(235, 235, 230))
    return y + h


def map_band_v3(d, x, y, w, h, leads, title="WHERE IT HAPPENED — THE 12 LEADS, PINNED"):
    """Map + numbered place legend underneath (top 1-2 style). Legend wraps to
    two lines when the band is narrow (variant B's top-right map)."""
    d.rectangle([x, y, x + w, y + h], fill=(245, 240, 228), outline=LGREY, width=1)
    d.text((x + 12, y + 7), title, font=F(SANSB, 11), fill=NAVY)
    mx, my, mw = x + 6, y + 26, w - 12
    leg_lines = ["   ·   ".join(f"{i} {ld['place']}" for i, ld in enumerate(leads, 1))]
    fleg = F(SANS, 9)
    if d.textlength(leg_lines[0], font=fleg) > w - 24:
        half = (len(leads) + 1) // 2
        leg_lines = [
            "   ·   ".join(f"{i} {ld['place']}" for i, ld in enumerate(leads[:half], 1)),
            "   ·   ".join(f"{i} {ld['place']}" for i, ld in enumerate(leads[half:], half + 1)),
        ]
    mh = h - 26 - 12 * len(leg_lines) - 6

    def proj(lon, lat):
        return (mx + (lon + 168) / 360 * mw, my + (72 - lat) / 128 * mh)

    from draw_v2 import CONTINENTS
    for name, pts in CONTINENTS.items():
        d.polygon([proj(lon, lat) for lon, lat in pts], fill=(216, 210, 196),
                  outline=(150, 144, 130))
    for i, ld in enumerate(leads, 1):
        px, py = proj(ld["lon"], ld["lat"])
        px += ld.get("dx", 0)
        py += ld.get("dy", 0)
        r = 8
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255), width=1)
        ns = str(i)
        nf = F(SANSB, 9)
        d.text((px - d.textlength(ns, font=nf) / 2, py - 6), ns, font=nf, fill=(255, 255, 255))
    for j, line in enumerate(leg_lines):
        d.text((x + 12, y + h - 12 * len(leg_lines) - 3 + j * 12), line, font=fleg, fill=GREY)
    return y + h


def hero_chart_card(im, d, x, y, w, h, ld, num, title_size=26, deck_size=13,
                    scene_h=110, why=None):
    """Big hero with a drawn chart scene + optional WHY IT MATTERS line."""
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=INK, width=1)
    scene_into(im, x + 1, y + 1, w - 2, scene_h - 1, ld["ill"])
    bx, by, bs = x + 8, y + 8, 24
    d.rectangle([bx, by, bx + bs, by + bs], fill=RED)
    ns = str(num)
    nf = F(SANSB, 15)
    d.text((bx + (bs - d.textlength(ns, font=nf)) / 2, by + 4), ns, font=nf, fill=(255, 255, 255))
    yy = y + scene_h + 8
    d.text((x + 12, yy), ld["tag"], font=F(SANSB, 11), fill=ld["color"])
    st = "● " + ld["status"]
    sf = F(SANSB, 10)
    d.text((x + w - 12 - d.textlength(st, font=sf), yy + 1), st, font=sf, fill=STATUS_COLOR[ld["status"]])
    yy += 17
    tfont = F(SERIFB, title_size)
    from draw_v2 import trunc_lines, para_lines
    tlines = trunc_lines(d, ld["title"], tfont, w - 24, 2, title_size + 4)
    yy = para_lines(d, x + 12, yy, tlines, tfont, title_size + 4)
    yy += 3
    dfont = F(SANS, deck_size)
    dlines = trunc_lines(d, ld["deck"], dfont, w - 24, 2, deck_size + 4)
    yy = para_lines(d, x + 12, yy, dlines, dfont, deck_size + 4, (60, 60, 60))
    if why:
        yy += 2
        d.text((x + 12, yy), why, font=F(SANSB, 11), fill=RED)
        yy += 15
    d.text((x + 12, y + h - 15), ld["source"], font=F(SANSB, 9), fill=GREY)
    return y + h


# ---------------------------------------------------------------- layouts
def layout_A():
    """Top-2 pattern: 3 heroes (Kim scene, vote chart, chess score bar) + 9 small
    leads (5 + 4, two rows) + region strip + legend + numbered ALSO + map
    legend. 44 stories. Card heights sized from the measured text flow:
    hero 210 (scene 84 + kicker 17 + title 2x23 + deck 2x15 + source),
    small 126 (scene 32 + kicker 14 + title 2x16 + deck 2x12 + source)."""
    leads = [
        lead("KIM ENDS BEIJING VISIT, HEADS HOME"),
        lead("RAJYA SABHA VOTES ON DELIMITATION TODAY", ill_votebar),
        lead("GUKESH MUST WIN GAME 8 TO SAVE TITLE", ill_scorebar),
        lead("EPSTEIN FILES BILL HEADS TO TRUMP"),
        lead("KYIV HIT AS 24 KILLED ACROSS UKRAINE"),
        lead("NVIDIA'S TOP LAWYER CONTRADICTS HUANG"),
        lead("TRUMP SEEKS $1.5TN MILITARY BUDGET"),
        lead("GERMANY PLANS €6.7BN SPACE DEFENCE"),
        lead("BOAT TOLL FEARED PAST 100 OFF MAURITANIA"),
        lead("ISRAEL RAZES SIX SETTLER OUTPOSTS"),
        lead("SIX KILLED AS ARSON TORCHES PAPUA TOWN"),
        lead("STORM THREATENS SOUTHERN CALIFORNIA"),
    ]
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    masthead_v2(d)
    y = 132
    y = region_strip(d, y)          # 132-148
    y += 4
    # 3 heroes, 316 wide, 210 tall, scene 84
    hw = 316
    for i in range(3):
        hero_card(im, d, M + i * (hw + 10), y, hw, 210, leads[i], i + 1,
                  title_size=19, deck_size=11, scene_h=84)
    y += 210 + 8
    # 9 small leads, two rows: 5 x 185 + 4 x 234, 126 tall, scene 32
    w5 = (CW - 4 * 10) // 5
    for j, ld in enumerate(leads[3:8], 4):
        # narrow card: "UNITED STATES • TECH" + status chip would collide —
        # shorten the kicker for the Nvidia card only
        if j == 6:
            ld = dict(ld, tag="US  •  TECH")
        lead_card(im, d, M + (j - 4) * (w5 + 10), y, w5, 126, ld, j,
                  title_size=13, deck_size=9, scene_h=32)
    y += 126 + 8
    cw4 = 234
    for j, ld in enumerate(leads[8:], 9):
        lead_card(im, d, M + (j - 9) * (cw4 + 10), y, cw4, 126, ld, j,
                  title_size=13, deck_size=9, scene_h=32)
    y += 126 + 8
    y = map_band_v3(d, M, y, CW, 92, leads)
    y += 8
    y = also_block_v3(d, y, 152, ALSO_V3, 3)
    y += 8
    y = datecheck_band(d, y)
    y += 4
    y = timeline_band(d, y)
    y += 4
    y = legend_band(d, y)
    y += 4
    y = footer_v2(d, y)
    assert y <= H, f"layout A overflows: bottom {y}"
    print("A bottom", y)
    return im


def layout_B():
    """Top-1 pattern: 1 big chart hero (delimitation #1) + map top-right +
    11 small leads + region strip + legend + numbered ALSO. 44 stories."""
    leads = [
        lead("RAJYA SABHA VOTES ON DELIMITATION TODAY", ill_votebar),
        lead("KIM ENDS BEIJING VISIT, HEADS HOME"),
        lead("EPSTEIN FILES BILL HEADS TO TRUMP"),
        lead("KYIV HIT AS 24 KILLED ACROSS UKRAINE"),
        lead("GUKESH MUST WIN GAME 8 TO SAVE TITLE"),
        lead("NVIDIA'S TOP LAWYER CONTRADICTS HUANG"),
        lead("TRUMP SEEKS $1.5TN MILITARY BUDGET"),
        lead("GERMANY PLANS €6.7BN SPACE DEFENCE"),
        lead("BOAT TOLL FEARED PAST 100 OFF MAURITANIA"),
        lead("ISRAEL RAZES SIX SETTLER OUTPOSTS"),
        lead("SIX KILLED AS ARSON TORCHES PAPUA TOWN"),
        lead("STORM THREATENS SOUTHERN CALIFORNIA"),
    ]
    # hero title shortened to one line at 26px; deck 2 lines at 12px.
    # (Full title "RAJYA SABHA VOTES ON DELIMITATION TODAY" stays in AUDIT.)
    leads[0]["title"] = "RAJYA SABHA VOTES TODAY"
    leads[0]["deck"] = ("The upper house votes on delimitation and women's quota bills; "
                        "Lok Sabha passed them 363–166 on Tuesday.")
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    masthead_v2(d)
    y = 132
    y = region_strip(d, y)          # 132-148
    y += 6
    hero_chart_card(im, d, M, y, 500, 200, leads[0], 1, title_size=26,
                    deck_size=12, scene_h=92)
    map_band_v3(d, M + 512, y, 456, 200, leads)
    y += 200 + 6
    # 11 small leads, 4 cols x 3 rows, card 234x124, scene 32
    cw4 = 234
    for i, ld in enumerate(leads[1:], 2):
        x = M + ((i - 2) % 4) * (cw4 + 10)
        yy = y + ((i - 2) // 4) * (124 + 8)
        lead_card(im, d, x, yy, cw4, 124, ld, i, title_size=13, deck_size=9, scene_h=32)
    y += 3 * 124 + 2 * 8 + 8
    y = also_block_v3(d, y, 144, ALSO_V3, 3)
    y += 8
    y = datecheck_band(d, y)
    y += 4
    y = timeline_band(d, y)
    y += 4
    y = legend_band(d, y)
    y += 4
    y = footer_v2(d, y)
    assert y <= H, f"layout B overflows: bottom {y}"
    print("B bottom", y)
    return im


def layout_C():
    """v2 layout A + all top 1-2 pattern elements: region strip, chip legend,
    numbered ALSO, map legend, and a vote-bar chart inside the delimitation
    card's scene. 44 stories."""
    leads = [
        lead("KIM ENDS BEIJING VISIT, HEADS HOME"),
        lead("EPSTEIN FILES BILL HEADS TO TRUMP"),
        lead("KYIV HIT AS 24 KILLED ACROSS UKRAINE"),
        lead("RAJYA SABHA VOTES ON DELIMITATION TODAY", ill_votebar),
        lead("NVIDIA'S TOP LAWYER CONTRADICTS HUANG"),
        lead("GUKESH MUST WIN GAME 8 TO SAVE TITLE"),
        lead("TRUMP SEEKS $1.5TN MILITARY BUDGET"),
        lead("GERMANY PLANS €6.7BN SPACE DEFENCE"),
        lead("BOAT TOLL FEARED PAST 100 OFF MAURITANIA"),
        lead("ISRAEL RAZES SIX SETTLER OUTPOSTS"),
        lead("SIX KILLED AS ARSON TORCHES PAPUA TOWN"),
        lead("STORM THREATENS SOUTHERN CALIFORNIA"),
    ]
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    masthead_v2(d)
    y = 138
    y = stat_strip_v2(d, y)         # 138-192
    y += 2
    y = region_strip(d, y)          # 194-210
    y += 6
    cw4 = 234
    for i, ld in enumerate(leads):
        x = M + (i % 4) * (cw4 + 10)
        yy = y + (i // 4) * (138 + 8)
        lead_card(im, d, x, yy, cw4, 138, ld, i + 1, title_size=15, deck_size=10, scene_h=40)
    y += 3 * 138 + 2 * 8 + 6
    y = map_band_v3(d, M, y, CW, 100, leads)
    y += 8
    y = also_block_v3(d, y, 144, ALSO_V3, 3)
    y += 8
    y = datecheck_band(d, y)
    y += 4
    y = timeline_band(d, y)
    y += 4
    y = legend_band(d, y)
    y += 4
    y = footer_v2(d, y)
    assert y <= H, f"layout C overflows: bottom {y}"
    print("C bottom", y)
    return im


LAYOUTS = {"A": layout_A, "B": layout_B, "C": layout_C}

if __name__ == "__main__":
    import sys
    only = sys.argv[1:] or list(LAYOUTS)
    for key in only:
        im = LAYOUTS[key]()
        p = os.path.join(OUT, f"cand-v3-{key}.png")
        im.save(p, optimize=True)
        b = open(p, "rb").read()
        print(key, im.size, len(b), "bytes sha256", hashlib.sha256(b).hexdigest()[:16])
