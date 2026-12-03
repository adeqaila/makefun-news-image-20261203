#!/usr/bin/env python3
"""news-image-20261203 — v4 GRIND renderer.

User corrections after v3 (16:32–16:36 WIB):
  (1) "gambar tiap beritanya kurang besar dan realistic" — every lead's scene
      was a thin ~32px strip, too flat. v4 scenes are ~50% of card height and
      REDRAWN richer: gradient skies, depth layers (background silhouette,
      midground landmark, foreground detail), shading, recognizable objects.
      Scenes are still drawn with code only (kit: no network/photos at runtime;
      footer: "Scenes are drawn, not photographs").
  (2) "gunakan layout dan penyimpan berita nya seperti top 1-2" — layouts are
      variations INSIDE the top 1-2 family (no new layout): A = top-1 model
      (hero + map top-right, 4-col grid, ALSO 3 cols below); B = top-2 model
      (stat strip + region strip + UTC strip on top, 3 big leads, 5-col grid,
      map + ALSO side by side); C = hybrid (hero + map top, 3-col tall grid,
      9 leads + ALSO 35). Continuous numbering everywhere: leads 1–N,
      ALSO N+1–44, every story with its source.
  (3) "jangan sampe terlewat detailnya top 1-2" — v4 MUST carry EVERY top 1-2
      detail (checklist in candidates-v4.md): masthead top line + big serif
      date + red 3-story deck, per-region count strip, big-number stat strip,
      dark UTC strip under the masthead, hero with drawn data chart, number
      badge + scene + status chip + kicker + headline + deck WITH SPECIFIC
      NUMBERS + date+source line on every lead, scene fact tag (top 1-2 style:
      "14 KILLED", "54.3% YES", "LANDED 21:21 UTC"), WHY IT MATTERS on the
      hero (top 1) / on all 3 big leads (top 2), map with numbered pins +
      place legend, ALSO numbered continuation in 3 cols, DATE CHECK box with
      the deliberately-left-out items + dates, chip legend, footer with sources.
Story set: 44 stories, 9 regions, 12 leads — unchanged from v3 (AUDIT-v2.md +
AUDIT-v3.md). All v2/v3 date fixes stay (Gukesh Game 8, Teter, Rajya Sabha,
Kim "ends visit"). Deterministic PIL + Liberation fonts.
"""
import hashlib
import math
import os
import random

from PIL import Image, ImageDraw

from draw_v2 import (
    LEADS, DATE_CHECK, TIMELINE, SOURCES_LINE,
    masthead_v2, stat_strip_v2, lead_card, hero_card, map_band,
    datecheck_band, timeline_band, footer_v2, scene_into,
    trunc_lines, para_lines, rule,
    F, SERIFB, SANSB, SANS, SERIFI,
    W, H, M, CW, PAPER, INK, RED, NAVY, GREY, LGREY, CARD, GREEN, OCHRE,
    GOLD, GOLDLT, TEAL, PURPLE, STATUS_COLOR,
)
from draw_v3 import (
    ALSO_V3, REGION_STRIP, PLACE, lead, ill_votebar, ill_scorebar,
    region_strip, legend_band, also_block_v3, map_band_v3, hero_chart_card,
    BY_TITLE,
)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "candidates-v4")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- helpers
def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(d, x, y, w, h, top, bottom, steps=14):
    """Vertical gradient sky: deterministic horizontal bands."""
    for i in range(steps):
        t0, t1 = i / steps, (i + 1) / steps
        d.rectangle([x, y + h * t0, x + w, y + h * t1 + 1],
                    fill=_lerp(top, bottom, (t0 + t1) / 2))


def star5(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


def scene_tag(d, x, y, w, text):
    """Top-1/2 style fact tag, black pill top-right of the scene."""
    f = F(SANSB, 9)
    tw = d.textlength(text, font=f) + 10
    d.rectangle([x + w - tw - 4, y + 4, x + w - 4, y + 17], fill=(12, 12, 12))
    d.text((x + w - tw + 1, y + 6), text, font=f, fill=GOLDLT)


# ---------------------------------------------------------------- enriched scenes
def s_beijing(d, x, y, w, h):
    """Tiananmen gate at dusk: gradient sky, stars, gate with two roof tiers,
    columns + arches, flag poles, trees, red carpet. (Kim ends Beijing visit.)"""
    vgrad(d, x, y, w, h, (176, 44, 44), (116, 14, 20))
    # sun glow, upper right
    for r, col in [(26, (240, 180, 90)), (16, (250, 210, 130)), (9, (255, 235, 180))]:
        d.ellipse([x + w * 0.84 - r, y + h * 0.16 - r, x + w * 0.84 + r, y + h * 0.16 + r], fill=col)
    # gold stars, upper left
    for sx, sy, r in [(0.08, 0.14, 8), (0.19, 0.09, 5), (0.25, 0.20, 5), (0.06, 0.30, 4)]:
        star5(d, x + w * sx, y + h * sy, r, (240, 200, 60))
    # distant mountains
    d.polygon([(x, y + h * 0.62), (x + w * 0.18, y + h * 0.48), (x + w * 0.34, y + h * 0.60),
               (x + w * 0.52, y + h * 0.46), (x + w * 0.70, y + h * 0.60),
               (x + w * 0.86, y + h * 0.50), (x + w, y + h * 0.62), (x + w, y + h), (x, y + h)],
              fill=(96, 12, 18))
    # gate: cream base, two red roof tiers
    gw = w * 0.60
    gx = x + w * 0.5 - gw / 2
    base_y, base_h = y + h * 0.46, h * 0.48
    d.rectangle([gx, base_y, gx + gw, base_y + base_h], fill=(232, 214, 170))
    d.rectangle([gx, base_y, gx + gw, base_y + 3], fill=(200, 180, 140))
    d.polygon([(gx - 12, base_y), (gx + gw + 12, base_y),
               (gx + gw - 4, base_y - h * 0.09), (gx + 4, base_y - h * 0.09)], fill=(200, 30, 36))
    tw = gw * 0.46
    tx = x + w * 0.5 - tw / 2
    d.rectangle([tx, base_y - h * 0.20, tx + tw, base_y - h * 0.09], fill=(232, 214, 170))
    d.polygon([(tx - 9, base_y - h * 0.20), (tx + tw + 9, base_y - h * 0.20),
               (tx + tw - 3, base_y - h * 0.28), (tx + 3, base_y - h * 0.28)], fill=(200, 30, 36))
    # 5 arches
    for i in range(5):
        ax = gx + gw * (0.10 + i * 0.18)
        d.rectangle([ax, base_y + base_h * 0.48, ax + gw * 0.10, base_y + base_h], fill=(90, 10, 14))
        d.pieslice([ax, base_y + base_h * 0.32, ax + gw * 0.10, base_y + base_h * 0.58], 180, 360,
                   fill=(90, 10, 14))
    # flag poles with red flags, flanking the gate
    for fx in (gx - w * 0.07, gx + gw + w * 0.07):
        d.line([(fx, y + h * 0.30), (fx, y + h * 0.94)], fill=(60, 60, 60), width=2)
        d.polygon([(fx, y + h * 0.30), (fx + w * 0.09, y + h * 0.34), (fx, y + h * 0.38)], fill=(220, 30, 36))
    # trees, both sides
    for tx0 in (0.03, 0.90):
        cx0 = x + w * tx0
        for ox, oy, r in [(0, 0, 10), (7, 5, 8), (-7, 5, 8)]:
            d.ellipse([cx0 + ox - r, y + h * 0.82 + oy - r, cx0 + ox + r, y + h * 0.82 + oy + r],
                      fill=(24, 70, 34))
    # red carpet + ground shadow
    d.polygon([(x + w * 0.42, y + h), (x + w * 0.47, base_y + base_h), (x + w * 0.53, base_y + base_h),
               (x + w * 0.58, y + h)], fill=(150, 20, 26))
    d.rectangle([x, y + h - 4, x + w, y + h], fill=(100, 10, 16))


def s_capitol(d, x, y, w, h):
    """US Capitol: gradient sky, sun, clouds, dome + columns + steps, lawn,
    trees, flag. (Epstein files bill passes the Senate.)"""
    vgrad(d, x, y, w, h, (150, 190, 222), (238, 232, 214))
    # sun + clouds
    d.ellipse([x + w * 0.10 - 12, y + h * 0.10 - 12, x + w * 0.10 + 12, y + h * 0.10 + 12],
              fill=(255, 240, 190))
    for cx, cy, r in [(0.72, 0.14, 14), (0.80, 0.20, 11), (0.30, 0.08, 10)]:
        d.ellipse([x + w * cx - r, y + h * cy - r * 0.6, x + w * cx + r, y + h * cy + r * 0.6],
                  fill=(255, 255, 255))
    cx = x + w * 0.5
    # dome
    d.pieslice([cx - w * 0.19, y + h * 0.08, cx + w * 0.19, y + h * 0.60], 180, 360, fill=(250, 250, 246))
    d.rectangle([cx - w * 0.19, y + h * 0.34, cx + w * 0.19, y + h * 0.44], fill=(250, 250, 246))
    d.rectangle([cx - w * 0.23, y + h * 0.44, cx + w * 0.23, y + h * 0.50], fill=(235, 235, 230))
    d.line([(cx, y + h * 0.02), (cx, y + h * 0.10)], fill=(120, 30, 30), width=2)
    d.ellipse([cx - 3, y + h * 0.01, cx + 3, y + h * 0.07], fill=(200, 40, 40))
    # wings + windows
    for wx0 in (0.06, 0.68):
        d.rectangle([x + w * wx0, y + h * 0.52, x + w * (wx0 + 0.26), y + h * 0.86], fill=(244, 244, 238))
        for wy in (0.58, 0.68, 0.78):
            for wx in (0.03, 0.10, 0.17):
                d.rectangle([x + w * (wx0 + wx), y + h * wy, x + w * (wx0 + wx + 0.035), y + h * wy + 5],
                            fill=(90, 100, 120))
    # columns
    for i in range(7):
        colx = cx - w * 0.30 + i * w * 0.10
        d.rectangle([colx, y + h * 0.50, colx + w * 0.035, y + h * 0.86], fill=(250, 250, 246))
        d.rectangle([colx - 2, y + h * 0.50, colx + w * 0.035 + 2, y + h * 0.53], fill=(220, 220, 210))
    # steps + lawn + path
    d.rectangle([x, y + h * 0.86, x + w, y + h], fill=(74, 120, 60))
    d.polygon([(cx - w * 0.06, y + h), (cx - w * 0.03, y + h * 0.86), (cx + w * 0.03, y + h * 0.86),
               (cx + w * 0.06, y + h)], fill=(226, 220, 200))
    d.rectangle([x + w * 0.06, y + h * 0.86, x + w * 0.94, y + h * 0.90], fill=(210, 205, 190))
    # trees
    for tx0 in (0.04, 0.94):
        cx0 = x + w * tx0
        for ox, oy, r in [(0, 0, 11), (8, 6, 8), (-8, 6, 8)]:
            d.ellipse([cx0 + ox - r, y + h * 0.72 + oy - r, cx0 + ox + r, y + h * 0.72 + oy + r],
                      fill=(34, 96, 52))
    # flag, right
    d.line([(x + w * 0.88, y + h * 0.10), (x + w * 0.88, y + h * 0.42)], fill=INK, width=2)
    d.polygon([(x + w * 0.88, y + h * 0.10), (x + w * 0.99, y + h * 0.15), (x + w * 0.88, y + h * 0.20)],
              fill=RED)


def s_kyiv(d, x, y, w, h):
    """Kyiv under attack: dusk gradient, stars, moon, three explosion bursts
    with glow rings, smoke columns, skyline with lit windows, antenna."""
    vgrad(d, x, y, w, h, (36, 40, 76), (120, 66, 58))
    rnd = random.Random(7)
    for _ in range(18):
        sx, sy = rnd.random(), rnd.random() * 0.45
        r = 1 if rnd.random() < 0.75 else 2
        d.ellipse([x + w * sx - r, y + h * sy - r, x + w * sx + r, y + h * sy + r], fill=(255, 255, 255))
    d.ellipse([x + w * 0.88 - 9, y + h * 0.12 - 9, x + w * 0.88 + 9, y + h * 0.12 + 9],
              fill=(235, 228, 200))
    # explosion bursts: glow ring + star + core
    for bx, by, r in [(0.20, 0.26, 24), (0.58, 0.20, 30), (0.84, 0.38, 18)]:
        cx, cy = x + w * bx, y + h * by
        d.ellipse([cx - r * 1.5, cy - r * 1.5, cx + r * 1.5, cy + r * 1.5], fill=(255, 160, 0))
        for rr, col in [(r, (255, 196, 0)), (r * 0.62, (255, 122, 26)), (r * 0.32, (255, 240, 180))]:
            pts = []
            for i in range(16):
                ang = i * math.pi / 8
                r2 = rr * (1 if i % 2 == 0 else 0.55)
                pts.append((cx + r2 * math.cos(ang), cy + r2 * math.sin(ang)))
            d.polygon(pts, fill=col)
    # smoke columns, layered
    for sx, sy, r in [(0.30, 0.44, 15), (0.68, 0.36, 19), (0.52, 0.50, 12)]:
        for ox, oy, rr, col in [(0, 0, r, (110, 110, 120)), (-r * 0.5, -r * 0.7, r * 0.7, (90, 90, 100)),
                                (r * 0.4, -r * 1.2, r * 0.55, (70, 70, 82))]:
            d.ellipse([x + w * sx + ox - rr, y + h * sy + oy - rr, x + w * sx + ox + rr,
                       y + h * sy + oy + rr], fill=col)
    # skyline, deterministic widths
    rnd = random.Random(7)
    nrows = 1 if h < 55 else (2 if h < 80 else 3)
    pitch = 11 if h < 80 else 13
    bx = x
    while bx < x + w:
        bw = rnd.randint(18, 42)
        bh = rnd.randint(int(h * 0.28), int(h * 0.58))
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(14, 16, 28))
        for wy in range(nrows):
            wyy = y + h - bh + 6 + wy * pitch
            if wyy + 4 > y + h:
                break
            for wx in range(max(1, bw // 14)):
                if rnd.random() < 0.5:
                    d.rectangle([bx + 4 + wx * 14, wyy, bx + 9 + wx * 14, wyy + 4], fill=(255, 200, 90))
        bx += bw + 3
    # antenna with red light on the tallest block
    ax = x + w * 0.62
    d.line([(ax, y + h * 0.30), (ax, y + h * 0.10)], fill=(200, 200, 200), width=2)
    d.ellipse([ax - 3, y + h * 0.08, ax + 3, y + h * 0.14], fill=(255, 60, 60))


def s_chip(d, x, y, w, h):
    """AI chip on a circuit board: dark navy, glowing traces, green chip with
    pins, mini chips, binary dots. (Nvidia's top lawyer, chips in China.)"""
    vgrad(d, x, y, w, h, (14, 28, 52), (10, 20, 40))
    rnd = random.Random(11)
    # circuit traces
    for _ in range(8):
        ty = y + h * rnd.random()
        tx0 = x + w * rnd.random() * 0.5
        d.line([(tx0, ty), (tx0 + w * 0.22, ty)], fill=(40, 90, 120), width=1)
        d.ellipse([tx0 + w * 0.22 - 2, ty - 2, tx0 + w * 0.22 + 2, ty + 2], fill=(80, 160, 200))
    for _ in range(22):
        sx, sy = rnd.random(), rnd.random()
        d.ellipse([x + w * sx - 1, y + h * sy - 1, x + w * sx + 1, y + h * sy + 1], fill=(120, 200, 220))
    cx, cy = x + w * 0.5, y + h * 0.52
    s = min(w, h) * 0.44
    # glow
    for k, col in [(1.35, (16, 90, 60)), (1.18, (18, 110, 70))]:
        d.rectangle([cx - s * k / 2, cy - s * k / 2, cx + s * k / 2, cy + s * k / 2], fill=col)
    # pins
    for i in range(5):
        yy = cy - s / 2 + i * s / 4
        d.line([(cx - s / 2 - 12, yy), (cx - s / 2, yy)], fill=(150, 190, 220), width=2)
        d.line([(cx + s / 2, yy), (cx + s / 2 + 12, yy)], fill=(150, 190, 220), width=2)
        xx = cx - s / 2 + i * s / 4
        d.line([(xx, cy - s / 2 - 12), (xx, cy - s / 2)], fill=(150, 190, 220), width=2)
        d.line([(xx, cy + s / 2), (xx, cy + s / 2 + 12)], fill=(150, 190, 220), width=2)
    d.rectangle([cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2], fill=(18, 110, 70),
                outline=(120, 220, 160), width=2)
    d.rectangle([cx - s / 4, cy - s / 4, cx + s / 4, cy + s / 4], fill=(12, 70, 46))
    d.text((cx - 6, cy - 8), "AI", font=F(SANSB, 13), fill=(220, 255, 230))
    # mini chips, corners
    for mx0, my0 in [(0.10, 0.12), (0.86, 0.78)]:
        mx, my = x + w * mx0, y + h * my0
        d.rectangle([mx - 8, my - 6, mx + 8, my + 6], fill=(24, 90, 60), outline=(100, 180, 140), width=1)


def s_chess(d, x, y, w, h):
    """Title-match chess: warm table, spotlight, full board with kings,
    pawns and a match clock. (Gukesh must win Game 8.)"""
    vgrad(d, x, y, w, h, (72, 50, 32), (46, 30, 20))
    # spotlight cone from top centre
    d.polygon([(x + w * 0.42, y), (x + w * 0.58, y), (x + w * 0.78, y + h), (x + w * 0.22, y + h)],
              fill=(96, 68, 42))
    sq = min(w * 0.60 / 8, h * 0.88 / 2)
    bw, bh = sq * 8, sq * 2
    bx, by = x + (w - bw) / 2 - w * 0.08, y + (h - bh) / 2
    d.rectangle([bx - 3, by - 3, bx + bw + 3, by + bh + 3], fill=(30, 20, 12))
    for r in range(2):
        for c in range(8):
            col = (232, 214, 170) if (r + c) % 2 == 0 else (120, 82, 52)
            d.rectangle([bx + c * sq, by + r * sq, bx + (c + 1) * sq, by + (r + 1) * sq], fill=col)

    def piece(px, py, white):
        kr = max(4, sq * 0.30)
        d.ellipse([px - kr, py - kr * 0.7, px + kr, py + kr * 0.7], fill=(20, 12, 8))
        col = (255, 255, 255) if white else (28, 28, 28)
        out = (70, 70, 70) if white else (210, 210, 210)
        d.ellipse([px - kr, py - kr, px + kr, py + kr], fill=col, outline=out, width=1)
        d.line([(px, py - kr - 4), (px, py - kr + 1)], fill=col, width=2)
        d.line([(px - 3, py - kr - 1), (px + 3, py - kr - 1)], fill=col, width=2)

    piece(bx + sq * 0.5, by + sq * 1.5, True)
    piece(bx + sq * 3.5, by + sq * 1.5, True)
    piece(bx + sq * 7.5, by + sq * 0.5, False)
    piece(bx + sq * 4.5, by + sq * 0.5, False)
    # match clock, right
    kx = x + w * 0.86
    ky = y + h * 0.5
    d.rectangle([kx - 16, ky - 14, kx + 16, ky + 14], fill=(24, 18, 12), outline=(180, 150, 100), width=1)
    for ox in (-8, 8):
        d.ellipse([kx + ox - 6, ky - 6, kx + ox + 6, ky + 6], fill=(240, 235, 220))
        d.line([(kx + ox, ky), (kx + ox + 3, ky - 4)], fill=(30, 30, 30), width=1)


def s_dollar(d, x, y, w, h):
    """$1.5tn ask: green gradient, Capitol silhouette, gold coin stacks,
    dollar bills, stars. (Trump seeks a $1.5tn military budget.)"""
    vgrad(d, x, y, w, h, (26, 72, 46), (12, 38, 26))
    for sx, sy in [(0.10, 0.14), (0.88, 0.12), (0.92, 0.72), (0.06, 0.68), (0.50, 0.08)]:
        star5(d, x + w * sx, y + h * sy, 5, (240, 200, 90))
    # Capitol silhouette, dark green
    cx = x + w * 0.5
    d.pieslice([cx - w * 0.16, y + h * 0.10, cx + w * 0.16, y + h * 0.52], 180, 360, fill=(10, 34, 22))
    d.rectangle([cx - w * 0.16, y + h * 0.31, cx + w * 0.16, y + h * 0.42], fill=(10, 34, 22))
    for i in range(5):
        colx = cx - w * 0.22 + i * w * 0.10
        d.rectangle([colx, y + h * 0.44, colx + w * 0.03, y + h * 0.66], fill=(10, 34, 22))
    d.rectangle([x + w * 0.10, y + h * 0.66, x + w * 0.90, y + h * 0.70], fill=(10, 34, 22))
    # dollar bills, flanking
    for bx0 in (0.08, 0.78):
        bx = x + w * bx0
        d.rectangle([bx, y + h * 0.42, bx + w * 0.13, y + h * 0.60], fill=(216, 228, 200),
                    outline=(120, 150, 110), width=1)
        d.text((bx + w * 0.045, y + h * 0.46), "$", font=F(SANSB, 11), fill=(24, 90, 50))
    # gold coin stacks
    for sx0, n in [(0.24, 5), (0.46, 6), (0.66, 5)]:
        cx0 = x + w * sx0
        for i in range(n):
            cy0 = y + h * 0.88 - i * 5
            d.ellipse([cx0 - 13, cy0 - 4, cx0 + 13, cy0 + 4], fill=(220, 180, 60),
                      outline=(150, 110, 30), width=1)
    d.rectangle([x, y + h - 4, x + w, y + h], fill=(8, 28, 18))


def s_satellite(d, x, y, w, h):
    """Space defence: starfield, Earth arc with clouds, satellite with gold
    panels + dish, orbit ring, moon. (Germany plans €6.7bn space defence.)"""
    vgrad(d, x, y, w, h, (8, 14, 32), (14, 22, 48))
    rnd = random.Random(11)
    for _ in range(26):
        sx, sy = rnd.random(), rnd.random() * 0.7
        r = 1 if rnd.random() < 0.7 else 2
        d.ellipse([x + w * sx - r, y + h * sy - r, x + w * sx + r, y + h * sy + r], fill=(255, 255, 255))
    # moon
    d.ellipse([x + w * 0.82 - 10, y + h * 0.12 - 10, x + w * 0.82 + 10, y + h * 0.12 + 10],
              fill=(238, 230, 200))
    d.ellipse([x + w * 0.80 - 2, y + h * 0.10 - 2, x + w * 0.80 + 2, y + h * 0.10 + 2], fill=(200, 190, 160))
    # orbit ring
    d.arc([x - w * 0.10, y - h * 0.55, x + w * 1.10, y + h * 0.75], 200, 340, fill=(120, 180, 230), width=1)
    # Earth arc, bottom
    ex, ey, er = x + w * 0.5, y + h * 1.45, w * 0.75
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(36, 84, 150))
    d.ellipse([ex - er, ey - er, ex + er, ey + er * 0.92], fill=(52, 110, 180))
    for cx0, cy0, r in [(0.28, 0.86, 12), (0.62, 0.90, 16), (0.45, 0.94, 10)]:
        d.ellipse([x + w * cx0 - r, y + h * cy0 - r * 0.5, x + w * cx0 + r, y + h * cy0 + r * 0.5],
                  fill=(240, 244, 248))
    d.ellipse([x + w * 0.30 - 9, y + h * 0.88 - 5, x + w * 0.30 + 9, y + h * 0.88 + 5], fill=(60, 140, 80))
    # satellite
    cx, cy = x + w * 0.42, y + h * 0.34
    d.rectangle([x + w * 0.08, cy - 7, x + w * 0.28, cy + 7], fill=(40, 90, 160),
                outline=(120, 180, 230), width=1)
    d.rectangle([x + w * 0.58, cy - 7, x + w * 0.78, cy + 7], fill=(40, 90, 160),
                outline=(120, 180, 230), width=1)
    d.rectangle([cx - 14, cy - 10, cx + 14, cy + 10], fill=(200, 200, 195), outline=(120, 120, 115), width=1)
    d.polygon([(cx, cy - 10), (cx + 10, cy - 22), (cx + 18, cy - 22), (cx + 5, cy - 10)],
              fill=(220, 220, 215))
    d.line([(cx, cy - 22), (cx, cy - 30)], fill=(200, 200, 200), width=1)
    d.ellipse([cx - 2, cy - 32, cx + 2, cy - 28], fill=(255, 80, 80))


def s_sea(d, x, y, w, h):
    """Capsized migrant boat: sky + low sun, sea gradient, big waves with
    foam, tilted hull + torn sail, lifebuoy, gulls. (Boat toll feared past 100.)"""
    vgrad(d, x, y, w, h * 0.42, (120, 160, 200), (214, 206, 188))
    d.ellipse([x + w * 0.78 - 11, y + h * 0.10 - 11, x + w * 0.78 + 11, y + h * 0.10 + 11],
              fill=(250, 200, 130))
    for cx0, cy0, r in [(0.16, 0.12, 12), (0.30, 0.18, 9)]:
        d.ellipse([x + w * cx0 - r, y + h * cy0 - r * 0.55, x + w * cx0 + r, y + h * cy0 + r * 0.55],
                  fill=(245, 244, 238))
    for gx0, gy0 in [(0.55, 0.10), (0.62, 0.16), (0.38, 0.08)]:
        d.arc([x + w * gx0 - 5, y + h * gy0 - 3, x + w * gx0 + 5, y + h * gy0 + 3], 200, 340,
              fill=(60, 60, 60), width=1)
    vgrad(d, x, y + h * 0.42, w, h * 0.58, (34, 76, 116), (14, 36, 64))
    # big waves with foam crests
    for wy in (0.52, 0.68, 0.84):
        for k in range(3):
            wx = x + w * (0.05 + k * 0.32)
            d.arc([wx, y + h * wy, wx + w * 0.26, y + h * wy + 14], 180, 360, fill=(190, 220, 240), width=3)
            d.arc([wx + w * 0.03, y + h * wy + 3, wx + w * 0.20, y + h * wy + 12], 180, 360,
                  fill=(150, 190, 220), width=2)
    # capsized hull, tilted
    cx, cy = x + w * 0.46, y + h * 0.58
    d.polygon([(cx - w * 0.24, cy - h * 0.02), (cx + w * 0.20, cy - h * 0.10),
               (cx + w * 0.14, cy + h * 0.08), (cx - w * 0.18, cy + h * 0.10)], fill=(44, 32, 24))
    d.polygon([(cx - w * 0.24, cy - h * 0.02), (cx + w * 0.20, cy - h * 0.10),
               (cx + w * 0.19, cy - h * 0.06), (cx - w * 0.22, cy + h * 0.01)], fill=(90, 60, 40))
    d.line([(cx - w * 0.02, cy - h * 0.06), (cx - w * 0.06, cy - h * 0.30)], fill=(200, 190, 170), width=3)
    d.polygon([(cx - w * 0.06, cy - h * 0.30), (cx + w * 0.10, cy - h * 0.12), (cx - w * 0.06, cy - h * 0.12)],
              fill=(232, 222, 200))
    # lifebuoy
    lx, ly = x + w * 0.80, y + h * 0.72
    d.ellipse([lx - 11, ly - 11, lx + 11, ly + 11], fill=(240, 110, 30))
    d.ellipse([lx - 5, ly - 5, lx + 5, ly + 5], fill=(34, 76, 116))
    for a in (45, 135, 225, 315):
        sx0 = lx + 8 * math.cos(math.radians(a))
        sy0 = ly + 8 * math.sin(math.radians(a))
        d.rectangle([sx0 - 3, sy0 - 3, sx0 + 3, sy0 + 3], fill=(255, 255, 255))


def s_crack(d, x, y, w, h):
    """Demolished outpost: sky, brick wall with a jagged crack, rubble,
    dust, yellow bulldozer. (Israel razes six settler outposts.)"""
    vgrad(d, x, y, w, h, (206, 196, 172), (176, 156, 130))
    # brick wall
    d.rectangle([x, y, x + w, y + h * 0.78], fill=(198, 178, 150))
    for r in range(4):
        ly = y + h * (0.12 + r * 0.17)
        d.line([(x, ly), (x + w, ly)], fill=(160, 144, 122), width=1)
        for c in range(4):
            lx = x + w * (0.10 + c * 0.25) + (w * 0.12 if r % 2 else 0)
            d.line([(lx, ly), (lx, ly + h * 0.17)], fill=(160, 144, 122), width=1)
    # jagged crack
    pts = [(x + w * 0.52, y), (x + w * 0.60, y + h * 0.20), (x + w * 0.48, y + h * 0.38),
           (x + w * 0.58, y + h * 0.55), (x + w * 0.46, y + h * 0.78), (x + w * 0.40, y + h * 0.78),
           (x + w * 0.50, y + h * 0.55), (x + w * 0.40, y + h * 0.38), (x + w * 0.52, y + h * 0.20),
           (x + w * 0.44, y)]
    d.polygon(pts, fill=(38, 30, 24))
    # bulldozer, right
    bx, by = x + w * 0.74, y + h * 0.72
    d.rectangle([bx - 16, by - 14, bx + 16, by + 2], fill=(232, 180, 40), outline=(140, 100, 20), width=1)
    d.rectangle([bx - 4, by - 24, bx + 12, by - 12], fill=(240, 200, 70), outline=(140, 100, 20), width=1)
    d.rectangle([bx + 18, by - 8, bx + 26, by + 6], fill=(180, 140, 40))
    for wx0 in (-10, 8):
        d.ellipse([bx + wx0 - 6, by + 2, bx + wx0 + 6, by + 14], fill=(30, 30, 30))
    # rubble + dust
    d.polygon([(x + w * 0.06, y + h), (x + w * 0.20, y + h * 0.80), (x + w * 0.36, y + h),
               (x + w * 0.52, y + h * 0.86), (x + w * 0.66, y + h)], fill=(150, 138, 120))
    for sx0, sy0, r in [(0.22, 0.72, 9), (0.42, 0.78, 11), (0.60, 0.74, 8)]:
        d.ellipse([x + w * sx0 - r, y + h * sy0 - r, x + w * sx0 + r, y + h * sy0 + r],
                  fill=(214, 204, 186))
    d.rectangle([x, y + h - 5, x + w, y + h], fill=(120, 108, 92))


def s_fire(d, x, y, w, h):
    """Arson in Papua: night gradient, buildings with lit windows, layered
    flames, embers, smoke. (Six killed as arson torches Papua town.)"""
    vgrad(d, x, y, w, h, (30, 26, 44), (84, 42, 28))
    d.ellipse([x + w * 0.10 - 8, y + h * 0.10 - 8, x + w * 0.10 + 8, y + h * 0.10 + 8],
              fill=(235, 225, 195))
    # buildings
    for bx0, bw0, bh0 in [(0.04, 0.20, 0.42), (0.28, 0.16, 0.56), (0.48, 0.22, 0.38), (0.74, 0.18, 0.50)]:
        d.rectangle([x + w * bx0, y + h - h * bh0, x + w * (bx0 + bw0), y + h], fill=(12, 12, 20))
        for wy in (0.18, 0.42, 0.66):
            if h * bh0 * wy > 8:
                d.rectangle([x + w * (bx0 + 0.04), y + h - h * bh0 * wy, x + w * (bx0 + 0.10),
                             y + h - h * bh0 * wy + 4], fill=(255, 200, 90))
    # glow behind flames
    for r, col in [(34, (200, 80, 30)), (24, (230, 120, 40)), (14, (255, 170, 60))]:
        d.ellipse([x + w * 0.40 - r, y + h * 0.78 - r, x + w * 0.40 + r, y + h * 0.78 + r], fill=col)
    # flames, layered tongues
    for fx, fh, col in [(0.20, 0.55, (255, 122, 26)), (0.38, 0.78, (255, 80, 20)),
                        (0.58, 0.62, (255, 160, 40)), (0.78, 0.68, (255, 110, 26))]:
        cx = x + w * fx
        base = y + h
        d.polygon([(cx - w * 0.09, base), (cx - w * 0.03, base - h * fh * 0.7),
                   (cx, base - h * fh), (cx + w * 0.04, base - h * fh * 0.6),
                   (cx + w * 0.09, base)], fill=col)
        d.polygon([(cx - w * 0.045, base), (cx, base - h * fh * 0.55),
                   (cx + w * 0.045, base)], fill=(255, 220, 120))
    # embers rising
    rnd = random.Random(5)
    for _ in range(12):
        ex0, ey0 = rnd.random(), rnd.random() * 0.5
        d.ellipse([x + w * ex0 - 1, y + h * ey0 - 1, x + w * ex0 + 1, y + h * ey0 + 1],
                  fill=(255, 190, 80))
    # smoke
    for sx0, sy0, r in [(0.34, 0.30, 13), (0.60, 0.24, 16), (0.76, 0.34, 11)]:
        d.ellipse([x + w * sx0 - r, y + h * sy0 - r, x + w * sx0 + r, y + h * sy0 + r], fill=(90, 84, 92))


def s_storm(d, x, y, w, h):
    """California storm: grey-blue sky, layered rain clouds, lightning bolt,
    rain streaks, bending palms, flood water. (Storm threatens S. California.)"""
    vgrad(d, x, y, w, h, (64, 86, 118), (38, 50, 78))
    # rain clouds, layered
    for cx0, cy0, r, col in [(0.28, 0.22, 22, (58, 64, 92)), (0.50, 0.16, 28, (48, 54, 80)),
                             (0.72, 0.24, 24, (58, 64, 92)), (0.40, 0.30, 26, (66, 72, 100))]:
        d.ellipse([x + w * cx0 - r, y + h * cy0 - r * 0.6, x + w * cx0 + r, y + h * cy0 + r * 0.6], fill=col)
    # lightning with glow
    d.ellipse([x + w * 0.60 - 16, y + h * 0.22 - 12, x + w * 0.60 + 16, y + h * 0.22 + 12],
              fill=(255, 230, 120))
    d.polygon([(x + w * 0.62, y + h * 0.20), (x + w * 0.52, y + h * 0.46),
               (x + w * 0.60, y + h * 0.46), (x + w * 0.54, y + h * 0.68),
               (x + w * 0.70, y + h * 0.42), (x + w * 0.61, y + h * 0.42),
               (x + w * 0.70, y + h * 0.20)], fill=(255, 220, 60))
    # rain streaks
    for rx in (0.08, 0.20, 0.32, 0.44, 0.78, 0.88, 0.94):
        d.line([(x + w * rx, y + h * 0.52), (x + w * rx - 6, y + h * 0.82)], fill=(150, 190, 220), width=2)
    # bending palms
    for px0 in (0.14, 0.86):
        px = x + w * px0
        d.polygon([(px - 3, y + h), (px - 1, y + h * 0.62), (px + 8, y + h * 0.42),
                   (px + 12, y + h * 0.44), (px + 4, y + h * 0.64), (px + 3, y + h)],
                  fill=(70, 52, 34))
        for ang in (-70, -40, -10, 20):
            ex0 = px + 10 + 14 * math.cos(math.radians(ang))
            ey0 = y + h * 0.43 + 8 * math.sin(math.radians(ang))
            d.line([(px + 10, y + h * 0.43), (ex0, ey0)], fill=(40, 110, 60), width=3)
    # flood water with reflections
    d.rectangle([x, y + h * 0.84, x + w, y + h], fill=(52, 78, 110))
    for rx0 in (0.20, 0.45, 0.70):
        d.line([(x + w * rx0, y + h * 0.90), (x + w * rx0 + w * 0.12, y + h * 0.90)],
               fill=(180, 210, 235), width=2)


# ---------------------------------------------------------------- per-lead data (v4)
TAG = {
    "KIM ENDS BEIJING VISIT, HEADS HOME": "SINCE 1982",
    "EPSTEIN FILES BILL HEADS TO TRUMP": "PASSED SENATE",
    "KYIV HIT AS 24 KILLED ACROSS UKRAINE": "24 KILLED",
    "NVIDIA'S TOP LAWYER CONTRADICTS HUANG": "CLOSED-DOOR",
    "GUKESH MUST WIN GAME 8 TO SAVE TITLE": "4.5–2.5",
    "TRUMP SEEKS $1.5TN MILITARY BUDGET": "$1.5TN",
    "GERMANY PLANS €6.7BN SPACE DEFENCE": "€6.7BN",
    "BOAT TOLL FEARED PAST 100 OFF MAURITANIA": "100+ FEARED",
    "ISRAEL RAZES SIX SETTLER OUTPOSTS": "6 OUTPOSTS",
    "SIX KILLED AS ARSON TORCHES PAPUA TOWN": "6 KILLED",
    "STORM THREATENS SOUTHERN CALIFORNIA": "PACIFIC STORM",
}

WHY = {
    "RAJYA SABHA VOTES ON DELIMITATION TODAY":
        "WHY IT MATTERS: Redraws India's electoral map and reserves seats for women.",
    "KIM ENDS BEIJING VISIT, HEADS HOME":
        "WHY IT MATTERS: Ends Kim's first state visit since 1982; Xi pledges closer ties.",
    "KYIV HIT AS 24 KILLED ACROSS UKRAINE":
        "WHY IT MATTERS: Strikes hit the German embassy and the British envoy's residence.",
}

SHORT_TAG = {
    "NVIDIA'S TOP LAWYER CONTRADICTS HUANG": "US  •  TECH",
    "STORM THREATENS SOUTHERN CALIFORNIA": "US  •  WEATHER",
    "SIX KILLED AS ARSON TORCHES PAPUA TOWN": "ASIA-PAC.",
}

SCENE_V4 = {
    "KIM ENDS BEIJING VISIT, HEADS HOME": s_beijing,
    "EPSTEIN FILES BILL HEADS TO TRUMP": s_capitol,
    "KYIV HIT AS 24 KILLED ACROSS UKRAINE": s_kyiv,
    "NVIDIA'S TOP LAWYER CONTRADICTS HUANG": s_chip,
    "GUKESH MUST WIN GAME 8 TO SAVE TITLE": s_chess,
    "TRUMP SEEKS $1.5TN MILITARY BUDGET": s_dollar,
    "GERMANY PLANS €6.7BN SPACE DEFENCE": s_satellite,
    "BOAT TOLL FEARED PAST 100 OFF MAURITANIA": s_sea,
    "ISRAEL RAZES SIX SETTLER OUTPOSTS": s_crack,
    "SIX KILLED AS ARSON TORCHES PAPUA TOWN": s_fire,
    "STORM THREATENS SOUTHERN CALIFORNIA": s_storm,
}


def ill_votebar_v4(d, x, y, w, h):
    """Lok Sabha vote chart, v4: full mode from h>=64 (tightened layout) and
    the title shifted right so the hero number badge never covers 'LOK'.
    (v3's ill_votebar needed h>=80 and put the title under the badge.)"""
    d.rectangle([x, y, x + w, y + h], fill=(24, 32, 56))
    if h >= 64:
        d.text((x + 38, y + 5), "LOK SABHA VOTE  •  TUESDAY", font=F(SANSB, 10), fill=(220, 220, 210))
        bx, by, bw, bh = x + 10, y + 20, w - 20, 26
        d.text((x + 10, y + h - 16), "529 VOTES CAST  •  PASSED  •  ⅔ BAR 353",
               font=F(SANSB, 10), fill=(180, 180, 170))
    else:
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
    tx = bx + bw * 353 / 529
    d.line([(tx, by - 4), (tx, by + bh + 4)], fill=(255, 255, 255), width=2)
    fnum = F(SERIFB, 13)
    d.text((bx + 40, by + 6), "363 FOR", font=fnum, fill=(255, 255, 255))
    ag = "166 AGAINST"
    d.text((bx + bw - 8 - d.textlength(ag, font=fnum), by + 6),
           ag, font=fnum, fill=(255, 255, 255))


WHY_SHORT = {
    # One-line WHY for variant B's 316px big cards (10px, trunc-guarded).
    "RAJYA SABHA VOTES ON DELIMITATION TODAY": "WHY IT MATTERS: Redraws India's map; reserves seats.",
    "KIM ENDS BEIJING VISIT, HEADS HOME": "WHY IT MATTERS: Ends Kim's first visit since 1982.",
    "KYIV HIT AS 24 KILLED ACROSS UKRAINE": "WHY IT MATTERS: German embassy hit in Kyiv.",
}


# ALSO shortenings for variant B's narrow ALSO column (616px, 3 cols, 8px):
# every item ≤32 chars so it survives with its source. Same verified facts.
ALSO_B = [
    ("UAE quits Sudan peace group", "Reuters"),
    ("Rubio warns Ukraine spillover", "Reuters"),
    ("Pakistan PM in Moscow talks", "Reuters"),
    ("UN: Israel war crimes, Lebanon", "UN"),
    ("Estonia shuts Russia border", "Reuters"),
    ("Senegal: TikTok boat clips", "Reuters"),
    ("Judge OKs $35m Epstein deal", "Reuters"),
    ("SpaceX targets Dec 4 flight", "SpaceX"),
    ("Tusk: ex-govt tapped my calls", "Reuters"),
    ("US: Iran isolation is working", "Reuters"),
    ("Israel tests Arrow-4, success", "Reuters"),
    ("Three children killed, Pakistan", "Reuters"),
    ("Indian youth protest expansion", "Reuters"),
    ("UN: act on Lebanon violations", "Reuters"),
    ("Eurozone inflation eases: 3.7%", "Eurostat"),
    ("Russian ship feared sunk, Egypt", "Reuters"),
    ("World Liberty token falls to 1¢", "Reuters"),
    ("Canada reports AI cyberattack", "Reuters"),
    ("Dutch PM: ASML curbs 'unwise'", "Reuters"),
    ("UK summons Chinese envoy", "Reuters"),
    ("Yen slides to 161.47 per dollar", "Reuters"),
    ("China cloud giants go domestic", "Reuters"),
    ("Nvidia servers reached China", "NYT"),
    ("OpenAI solves UK's hardest test", "UK"),
    ("France poverty hits 20-year high", "INSEE"),
    ("MPs ban smart glasses", "UK Parl."),
    ("Two AAP MLAs quit, join BJP", "India"),
    ("South Africa beat Bangladesh", "Cricbuzz"),
    ("Ancient mountains traced", "The Conv."),
    ("Floodwaters sweep Tijuana", "Reuters"),
    ("Peru: complaint vs Boluarte", "Peru News"),
    ("Coalition wins in Victoria", "ABC"),
]


def map_band_v4(d, x, y, w, h, leads, title="WHERE IT HAPPENED — THE 12 LEADS, PINNED"):
    """map_band_v3 with greedy legend packing: legend lines are built item by
    item so no line ever exceeds the band width. (v3's half-split still cut
    'California' off the second line of variant B's 340px map.)"""
    d.rectangle([x, y, x + w, y + h], fill=(245, 240, 228), outline=LGREY, width=1)
    d.text((x + 12, y + 7), title, font=F(SANSB, 11), fill=NAVY)
    mx, my, mw = x + 6, y + 26, w - 12
    fleg = F(SANS, 9)
    items = [f"{i} {ld['place']}" for i, ld in enumerate(leads, 1)]
    leg_lines, cur = [], ""
    for it in items:
        cand = it if not cur else cur + "   ·   " + it
        if d.textlength(cand, font=fleg) > w - 24 and cur:
            leg_lines.append(cur)
            cur = it
        else:
            cur = cand
    if cur:
        leg_lines.append(cur)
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


def lead_v4(title, ill=None):
    d = lead(title)
    d["ill"] = ill if ill is not None else SCENE_V4[title]
    d["tag_text"] = TAG.get(title)
    return d


# ---------------------------------------------------------------- v4 bands
def masthead_v4(d):
    """Top-1/2 masthead: paper line + counts, big serif date title, red
    3-story deck (replaces v3's grey italic sub). Returns y after the deck."""
    d.rectangle([0, 0, W, H], fill=PAPER)
    d.text((M, 10), "ONE DAY  •  ONE PAGE  •  THE WORLD", font=F(SANSB, 12), fill=GREY)
    badge = "44 STORIES  •  9 REGIONS  •  12 LEADS"
    d.text((W - M - d.textlength(badge, font=F(SANSB, 12)), 10), badge, font=F(SANSB, 12), fill=GREY)
    t = "THE WORLD IN ONE DAY"
    f = F(SERIFB, 42)
    d.text(((W - d.textlength(t, font=f)) / 2, 22), t, font=f, fill=INK)
    rule(d, M, 72, W - M, 3)
    rule(d, M, 77, W - M, 1)
    dt = "THURSDAY  3  DECEMBER  2026"
    f2 = F(SANSB, 15)
    d.text(((W - d.textlength(dt, font=f2)) / 2, 80), dt, font=f2, fill=RED)
    deck = "Rajya Sabha votes on delimitation  •  Kim ends Beijing visit  •  Kyiv hit as 24 killed"
    f3 = F(SANSB, 11)
    d.text(((W - d.textlength(deck, font=f3)) / 2, 97), deck, font=f3, fill=RED)
    return 110


def utc_strip(d, y):
    """Dark UTC strip under the masthead (top 1-2: 'SUN IN UTC ...')."""
    d.rectangle([M, y, W - M, y + 15], fill=NAVY)
    line = ("THU IN UTC    00:14  Moscow talks     •     05:30  Rajya Sabha reconvenes     •     "
            "AFTERNOON  Kyiv toll 24     •     EVENING  Game 8 in Geneva     •     TONIGHT  SpaceX Dec 4 flight")
    d.text((M + 10, y + 3), line, font=F(SANSB, 9), fill=(255, 255, 255))
    return y + 15


STATS6 = [
    ("24", "KILLED IN KYIV"),
    ("363–166", "LOK SABHA VOTE"),
    ("4.5–2.5", "SINDAROV–GUKESH"),
    ("$1.5TN", "TRUMP BUDGET ASK"),
    ("161.47", "YEN PER DOLLAR"),
    ("6", "KILLED IN PAPUA"),
]


def stat_strip_6(d, y):
    """Top-2 stat strip: 6 cells, big gold number + white label, navy band."""
    d.rectangle([M, y, W - M, y + 44], fill=NAVY)
    colw = CW / 6
    for i, (num, lab) in enumerate(STATS6):
        cx = M + i * colw + colw / 2
        nf = F(SERIFB, 19)
        d.text((cx - d.textlength(num, font=nf) / 2, y + 4), num, font=nf, fill=GOLDLT)
        lf = F(SANSB, 8)
        d.text((cx - d.textlength(lab, font=lf) / 2, y + 28), lab, font=lf, fill=(255, 255, 255))
        if i:
            d.line([(M + i * colw, y + 5), (M + i * colw, y + 39)], fill=(90, 100, 130), width=1)
    return y + 44


def stat_strip_1line(d, y):
    """Compact one-line stat strip (variants A/C): gold numbers + white labels."""
    d.rectangle([M, y, W - M, y + 22], fill=NAVY)
    fnum = F(SERIFB, 13)
    flab = F(SANS, 10)
    sep = "   •   "
    total = 0
    for num, lab in STATS6:
        total += d.textlength(num + " ", font=fnum) + d.textlength(lab, font=flab)
    total += d.textlength(sep, font=flab) * (len(STATS6) - 1)
    x = (W - total) / 2
    for i, (num, lab) in enumerate(STATS6):
        d.text((x, y + 4), num, font=fnum, fill=GOLDLT)
        x += d.textlength(num + " ", font=fnum)
        d.text((x, y + 6), lab, font=flab, fill=(255, 255, 255))
        x += d.textlength(lab, font=flab)
        if i < len(STATS6) - 1:
            d.text((x, y + 6), sep, font=flab, fill=(180, 180, 180))
            x += d.textlength(sep, font=flab)
    return y + 22


def region_strip_v4(d, y):
    d.rectangle([M, y, W - M, y + 13], fill=NAVY)
    f = F(SANSB, 9)
    d.text(((W - d.textlength(REGION_STRIP, font=f)) / 2, y + 2), REGION_STRIP, font=f, fill=(255, 255, 255))
    return y + 13


def datecheck_box(d, y):
    """Top-1 style DATE CHECK: red-bordered box, what was left out + dates,
    and the one unsettled figure (Mauritania toll range)."""
    h = 44
    d.rectangle([M, y, W - M, y + h], outline=RED, width=2)
    d.text((M + 10, y + 5),
           "DATE CHECK — Every story here happened, or was first reported, on Thursday 3 December 2026.",
           font=F(SANSB, 10), fill=RED)
    d.text((M + 10, y + 18),
           "Left out as not-3-Dec:  29–30 Nov — Alaska, Mexico quakes  •  1 Dec — China space test, Buffett dies, Kim arrives Beijing  •  2 Dec — Chess Game 7.",
           font=F(SANS, 10), fill=INK)
    d.text((M + 10, y + 31),
           "Toll not settled: Mauritania boat deaths reported 50–224; this page uses the IOM 100+ figure.",
           font=F(SANS, 10), fill=INK)
    return y + h


def footer_v4(d, y):
    rule(d, M, y, W - M, 2)
    l1 = "Every story happened or was first reported on Thursday 3 December 2026  •  Scenes are drawn, not photographs"
    d.text(((W - d.textlength(l1, font=F(SANS, 10))) / 2, y + 5), l1, font=F(SANS, 10), fill=GREY)
    d.text(((W - d.textlength(SOURCES_LINE, font=F(SANS, 8))) / 2, y + 17), SOURCES_LINE,
           font=F(SANS, 8), fill=GREY)
    return y + 25


def also_block_v4(d, y, h, items, cols=3, start=13, title=None, font_size=10, x0=None, wdt=None):
    """ALSO block, numbered continuation (top 1-2 style). Optional x0/wdt for
    the side-by-side map+ALSO row in variant B."""
    x0 = M if x0 is None else x0
    wdt = CW if wdt is None else wdt
    title = title or f"ALSO TODAY — {len(items)} MORE STORIES"
    d.rectangle([x0, y, x0 + wdt, y + h], fill=NAVY)
    d.text((x0 + 14, y + 7), title, font=F(SANSB, 12), fill=GOLDLT)
    colw = (wdt - 28) / cols
    rows = (len(items) + cols - 1) // cols
    rh = (h - 30) / rows
    for i, (it, src) in enumerate(items):
        c, r = i % cols, i // cols
        x = x0 + 14 + c * colw
        yy = y + 28 + r * rh
        num = str(start + i)
        nf = F(SANSB, font_size)
        d.text((x, yy), num, font=nf, fill=GOLDLT)
        f = F(SANS, font_size)
        s = it + "  ·  " + src
        tx = x + d.textlength(num + "  ", font=nf)
        if d.textlength(s, font=f) > colw - 24 - d.textlength(num + "  ", font=nf):
            s = it
            while s and d.textlength(s + " …  ·  " + src, font=f) > colw - 24 - d.textlength(num + "  ", font=nf):
                s = s[:-1].rstrip()
            s = s + " …  ·  " + src
        d.text((tx, yy), s, font=f, fill=(235, 235, 230))
    return y + h


# ---------------------------------------------------------------- v4 cards
def lead_card_v4(im, d, x, y, w, h, ld, num, title_size=14, deck_size=9, scene_h=60,
                 deck_lines=1, deck=None):
    """Small lead card: big scene + number badge + scene fact tag + kicker +
    status chip + headline + deck + 'Thu 3 Dec · source' line."""
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=INK, width=1)
    scene_into(im, x + 1, y + 1, w - 2, scene_h - 1, ld["ill"])
    bx, by, bs = x + 5, y + 5, 19
    d.rectangle([bx, by, bx + bs, by + bs], fill=RED)
    ns = str(num)
    nf = F(SANSB, 12)
    d.text((bx + (bs - d.textlength(ns, font=nf)) / 2, by + 3), ns, font=nf, fill=(255, 255, 255))
    if ld.get("tag_text"):
        scene_tag(d, x + 1, y + 1, w - 2, ld["tag_text"])
    yy = y + scene_h + 5
    tag = ld["tag"]
    kf = F(SANSB, 10)
    st = "● " + ld["status"]
    sf = F(SANSB, 9)
    if d.textlength(tag, font=kf) + d.textlength(st, font=sf) + 24 > w:
        tag = SHORT_TAG.get(ld["title"], tag)
    d.text((x + 10, yy), tag, font=kf, fill=ld["color"])
    d.text((x + w - 10 - d.textlength(st, font=sf), yy + 1), st, font=sf, fill=STATUS_COLOR[ld["status"]])
    yy += 15
    tfont = F(SERIFB, title_size)
    tlines = trunc_lines(d, ld["title"], tfont, w - 20, 2, title_size + 3)
    yy = para_lines(d, x + 10, yy, tlines, tfont, title_size + 3)
    yy += 2
    dfont = F(SANS, deck_size)
    dtext = deck if deck is not None else ld["deck"]
    dlines = trunc_lines(d, dtext, dfont, w - 20, deck_lines, deck_size + 3)
    yy = para_lines(d, x + 10, yy, dlines, dfont, deck_size + 3, (60, 60, 60))
    d.text((x + 10, y + h - 13), "Thu 3 Dec · " + ld["source"], font=F(SANSB, 8), fill=GREY)
    return y + h


def hero_chart_card_v4(im, d, x, y, w, h, ld, num, title_size=26, deck_size=12, scene_h=76, why=None):
    """Big hero with the drawn vote chart + WHY IT MATTERS (top-1 pattern)."""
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
    tlines = trunc_lines(d, ld["title"], tfont, w - 24, 2, title_size + 4)
    yy = para_lines(d, x + 12, yy, tlines, tfont, title_size + 4)
    yy += 3
    dfont = F(SANS, deck_size)
    dlines = trunc_lines(d, ld["deck"], dfont, w - 24, 2, deck_size + 4)
    yy = para_lines(d, x + 12, yy, dlines, dfont, deck_size + 4, (60, 60, 60))
    if why:
        yy += 2
        wfs = 11 if w >= 400 else 9
        wlines = trunc_lines(d, why, F(SANSB, wfs), w - 24, 1, wfs + 4)
        yy = para_lines(d, x + 12, yy, wlines, F(SANSB, wfs), wfs + 4, RED)
        yy += 0
    d.text((x + 12, y + h - 15), "Thu 3 Dec · " + ld["source"], font=F(SANSB, 9), fill=GREY)
    return y + h


def big_card_v4(im, d, x, y, w, h, ld, num, title_size=16, deck_size=12, scene_h=96, why=None):
    """Variant-B big lead: large scene + tag + headline + deck + WHY IT MATTERS."""
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=INK, width=1)
    scene_into(im, x + 1, y + 1, w - 2, scene_h - 1, ld["ill"])
    bx, by, bs = x + 6, y + 6, 22
    d.rectangle([bx, by, bx + bs, by + bs], fill=RED)
    ns = str(num)
    nf = F(SANSB, 14)
    d.text((bx + (bs - d.textlength(ns, font=nf)) / 2, by + 3), ns, font=nf, fill=(255, 255, 255))
    if ld.get("tag_text"):
        scene_tag(d, x + 1, y + 1, w - 2, ld["tag_text"])
    yy = y + scene_h + 6
    d.text((x + 12, yy), ld["tag"], font=F(SANSB, 11), fill=ld["color"])
    st = "● " + ld["status"]
    sf = F(SANSB, 10)
    d.text((x + w - 12 - d.textlength(st, font=sf), yy + 1), st, font=sf, fill=STATUS_COLOR[ld["status"]])
    yy += 16
    tfont = F(SERIFB, title_size)
    tlines = trunc_lines(d, ld["title"], tfont, w - 24, 2, title_size + 3)
    yy = para_lines(d, x + 12, yy, tlines, tfont, title_size + 3)
    yy += 3
    dfont = F(SANS, deck_size)
    dlines = trunc_lines(d, ld["deck"], dfont, w - 24, 2, deck_size + 3)
    yy = para_lines(d, x + 12, yy, dlines, dfont, deck_size + 3, (60, 60, 60))
    if why:
        yy += 2
        wlines = trunc_lines(d, why, F(SANSB, 9), w - 24, 1, 13)
        yy = para_lines(d, x + 12, yy, wlines, F(SANSB, 9), 13, RED)
        yy += 1
    d.text((x + 12, y + h - 14), "Thu 3 Dec · " + ld["source"], font=F(SANSB, 9), fill=GREY)
    return y + h


# Short decks (≤34 chars) for variant B's narrow small cards — same verified
# facts as the full decks, shortened so they fit one 9px line in 170px.
SHORT_DECK = {
    "KIM ENDS BEIJING VISIT, HEADS HOME": "First state visit since 1982 ends.",
    "EPSTEIN FILES BILL HEADS TO TRUMP": "Senate passes the bill.",
    "KYIV HIT AS 24 KILLED ACROSS UKRAINE": "German embassy damaged.",
    "GUKESH MUST WIN GAME 8 TO SAVE TITLE": "Trails 4.5–2.5; must win today.",
    "NVIDIA'S TOP LAWYER CONTRADICTS HUANG": "Teter contradicts Huang.",
    "TRUMP SEEKS $1.5TN MILITARY BUDGET": "Urges Congress to pass $1.5tn.",
    "GERMANY PLANS €6.7BN SPACE DEFENCE": "Berlin shields forces in orbit.",
    "BOAT TOLL FEARED PAST 100 OFF MAURITANIA": "Boat capsizes near Nouadhibou.",
    "ISRAEL RAZES SIX SETTLER OUTPOSTS": "Troops demolish six outposts.",
    "SIX KILLED AS ARSON TORCHES PAPUA TOWN": "Attackers torch dozens of buildings.",
    "STORM THREATENS SOUTHERN CALIFORNIA": "Heavy rain and flooding coming.",
}

# ---------------------------------------------------------------- layouts
def _hero_delim():
    """Delimitation hero lead (v3 B display form): chart scene, short title,
    2-line deck framing Tuesday's Lok Sabha vote as context for today's
    Rajya Sabha vote."""
    ld = lead_v4("RAJYA SABHA VOTES ON DELIMITATION TODAY", ill_votebar_v4)
    ld["title"] = "RAJYA SABHA VOTES TODAY"
    ld["deck"] = ("The upper house votes on delimitation and women's quota bills; "
                  "Lok Sabha passed them 363–166 on Tuesday.")
    return ld


def layout_A():
    """Top-1 model (@mals620): hero + map top-right, 11 small leads 4x3,
    ALSO 32 full-width, DATE CHECK box, chip legend. 44 stories."""
    leads = [
        _hero_delim(),
        lead_v4("KIM ENDS BEIJING VISIT, HEADS HOME"),
        lead_v4("EPSTEIN FILES BILL HEADS TO TRUMP"),
        lead_v4("KYIV HIT AS 24 KILLED ACROSS UKRAINE"),
        lead_v4("GUKESH MUST WIN GAME 8 TO SAVE TITLE"),
        lead_v4("NVIDIA'S TOP LAWYER CONTRADICTS HUANG"),
        lead_v4("TRUMP SEEKS $1.5TN MILITARY BUDGET"),
        lead_v4("GERMANY PLANS €6.7BN SPACE DEFENCE"),
        lead_v4("BOAT TOLL FEARED PAST 100 OFF MAURITANIA"),
        lead_v4("ISRAEL RAZES SIX SETTLER OUTPOSTS"),
        lead_v4("SIX KILLED AS ARSON TORCHES PAPUA TOWN"),
        lead_v4("STORM THREATENS SOUTHERN CALIFORNIA"),
    ]
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    y = masthead_v4(d)              # 110
    y = utc_strip(d, y)             # 125
    y = stat_strip_1line(d, y)      # 147
    y = region_strip_v4(d, y)       # 160
    y += 4                          # 164
    hero_chart_card_v4(im, d, M, y, 500, 200, leads[0], 1, title_size=26,
                       deck_size=12, scene_h=80,
                       why=WHY["RAJYA SABHA VOTES ON DELIMITATION TODAY"])
    map_band_v3(d, M + 512, y, 456, 200, leads)
    y += 200 + 6                    # 370
    cw4 = 234
    for i, ld in enumerate(leads[1:], 2):
        x = M + ((i - 2) % 4) * (cw4 + 10)
        yy = y + ((i - 2) // 4) * (134 + 8)
        lead_card_v4(im, d, x, yy, cw4, 134, ld, i, title_size=14, deck_size=9,
                     scene_h=53, deck_lines=1, deck=SHORT_DECK.get(ld["title"]))
    y += 3 * 134 + 2 * 8 + 6        # 794
    y = also_block_v4(d, y, 130, ALSO_V3, 3, start=13, font_size=9)   # 924
    y += 6                          # 930
    y = datecheck_box(d, y)         # 974
    y += 4                          # 978
    y = legend_band(d, y)           # 992
    y += 2                          # 994
    y = footer_v4(d, y)             # 1019
    assert y <= H, f"layout A overflows: bottom {y}"
    print("A bottom", y)
    return im


def layout_B():
    """Top-2 model (@icantcodefyi): stat strip + region strip + UTC strip on
    top, 3 big leads, 9 small leads 5x2, map + ALSO side by side, DATE CHECK
    box, chip legend. 44 stories."""
    big = [
        _hero_delim(),
        lead_v4("KIM ENDS BEIJING VISIT, HEADS HOME"),
        lead_v4("KYIV HIT AS 24 KILLED ACROSS UKRAINE"),
    ]
    big[0]["deck"] = ("The upper house votes on delimitation; "
                      "Lok Sabha passed them 363–166 on Tuesday.")
    small = [
        lead_v4("EPSTEIN FILES BILL HEADS TO TRUMP"),
        lead_v4("GUKESH MUST WIN GAME 8 TO SAVE TITLE"),
        lead_v4("NVIDIA'S TOP LAWYER CONTRADICTS HUANG"),
        lead_v4("TRUMP SEEKS $1.5TN MILITARY BUDGET"),
        lead_v4("GERMANY PLANS €6.7BN SPACE DEFENCE"),
        lead_v4("BOAT TOLL FEARED PAST 100 OFF MAURITANIA"),
        lead_v4("ISRAEL RAZES SIX SETTLER OUTPOSTS"),
        lead_v4("SIX KILLED AS ARSON TORCHES PAPUA TOWN"),
        lead_v4("STORM THREATENS SOUTHERN CALIFORNIA"),
    ]
    all_leads = big + small
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    y = masthead_v4(d)              # 110
    y = stat_strip_6(d, y)          # 154
    y = region_strip_v4(d, y)       # 167
    y = utc_strip(d, y)             # 182
    y += 4                          # 186
    bw3 = 316
    for i, ld in enumerate(big, 1):
        title = "RAJYA SABHA VOTES TODAY" if i == 1 else ld["title"]
        ld2 = dict(ld, title=title) if i == 1 else ld
        if i == 1:
            hero_chart_card_v4(im, d, M + (i - 1) * (bw3 + 10), y, bw3, 218, ld2, i,
                               title_size=20, deck_size=12, scene_h=96,
                               why=WHY_SHORT["RAJYA SABHA VOTES ON DELIMITATION TODAY"])
        else:
            big_card_v4(im, d, M + (i - 1) * (bw3 + 10), y, bw3, 218, ld2, i,
                        title_size=16, deck_size=12, scene_h=96,
                        why=WHY_SHORT[ld["title"]])
    y += 218 + 8                    # 412
    cw5 = 190
    for i, ld in enumerate(small, 4):
        x = M + ((i - 4) % 5) * (cw5 + 10)
        yy = y + ((i - 4) // 5) * (166 + 8)
        lead_card_v4(im, d, x, yy, cw5, 166, ld, i, title_size=13, deck_size=9,
                     scene_h=88, deck_lines=1, deck=SHORT_DECK.get(ld["title"]))
    y += 2 * 166 + 8 + 8            # 762
    map_band_v4(d, M, y, 340, 166, all_leads)
    also_block_v4(d, y, 166, ALSO_B, 3, start=13, font_size=8,
                  x0=M + 352, wdt=616, title="ALSO TODAY — 32 MORE STORIES")
    y += 166 + 8                    # 936
    y = datecheck_box(d, y)         # 980
    y += 4                          # 984
    y = legend_band(d, y)           # 998
    y += 2                          # 1000
    y = footer_v4(d, y)             # 1025
    assert y <= H, f"layout B overflows: bottom {y}"
    print("B bottom", y)
    return im


def layout_C():
    """Hybrid: hero + map top (top-1), 9 leads in a 3x3 tall grid (biggest
    scene area per card), 3 demoted leads join ALSO (35 items, numbered
    10–44). 44 stories."""
    leads = [
        _hero_delim(),
        lead_v4("KIM ENDS BEIJING VISIT, HEADS HOME"),
        lead_v4("EPSTEIN FILES BILL HEADS TO TRUMP"),
        lead_v4("KYIV HIT AS 24 KILLED ACROSS UKRAINE"),
        lead_v4("GUKESH MUST WIN GAME 8 TO SAVE TITLE"),
        lead_v4("BOAT TOLL FEARED PAST 100 OFF MAURITANIA"),
        lead_v4("ISRAEL RAZES SIX SETTLER OUTPOSTS"),
        lead_v4("SIX KILLED AS ARSON TORCHES PAPUA TOWN"),
        lead_v4("STORM THREATENS SOUTHERN CALIFORNIA"),
    ]
    also_c = [
        ("Nvidia's top lawyer contradicts Huang", "Reuters"),
        ("Trump seeks $1.5tn military budget", "Reuters"),
        ("Germany plans €6.7bn space defence", "Reuters"),
    ] + ALSO_V3
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    y = masthead_v4(d)              # 110
    y = utc_strip(d, y)             # 125
    y = stat_strip_1line(d, y)      # 147
    y = region_strip_v4(d, y)       # 160
    y += 4                          # 164
    hero_chart_card_v4(im, d, M, y, 500, 184, leads[0], 1, title_size=26,
                       deck_size=12, scene_h=66,
                       why=WHY["RAJYA SABHA VOTES ON DELIMITATION TODAY"])
    map_band_v3(d, M + 512, y, 456, 184, leads, title="WHERE IT HAPPENED — THE 9 LEADS, PINNED")
    y += 184 + 6                    # 354
    cw3 = 316
    for i, ld in enumerate(leads[1:], 2):
        x = M + ((i - 2) % 3) * (cw3 + 10)
        yy = y + ((i - 2) // 3) * (136 + 8)
        lead_card_v4(im, d, x, yy, cw3, 136, ld, i, title_size=14, deck_size=10,
                     scene_h=55, deck_lines=1, deck=SHORT_DECK.get(ld["title"]))
    y += 3 * 136 + 2 * 8 + 6        # 784
    y = also_block_v4(d, y, 144, also_c, 3, start=10, font_size=9,
                      title="ALSO TODAY — 35 MORE STORIES")   # 928
    y += 6                          # 934
    y = datecheck_box(d, y)         # 978
    y += 4                          # 982
    y = legend_band(d, y)           # 996
    y += 2                          # 998
    y = footer_v4(d, y)             # 1023
    assert y <= H, f"layout C overflows: bottom {y}"
    print("C bottom", y)
    return im


LAYOUTS = {"A": layout_A, "B": layout_B, "C": layout_C}

if __name__ == "__main__":
    import sys
    only = sys.argv[1:] or list(LAYOUTS)
    for key in only:
        im = LAYOUTS[key]()
        p = os.path.join(OUT, f"cand-v4-{key}.png")
        im.save(p, optimize=True)
        b = open(p, "rb").read()
        print(key, im.size, len(b), "bytes sha256", hashlib.sha256(b).hexdigest()[:16])

