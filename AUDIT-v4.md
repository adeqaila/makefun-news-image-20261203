# AUDIT-v4 — news-image-20261203, slot 1 GRIND v4 (pemenang turnamen: layout B)

Entry: `entry.png` = winner of the v4 tournament (see candidates-v4.md),
1024×1024 RGB PNG, 197.703 byte, sha256
`dc05e99d0465ea6d5c3a0b93ed7982eb2e2625cbaa54cf3ff4cea336799cf320`,
deterministic (2 runs byte-identical). v3 backed up as `v3-entry.png`
(sha256 `a6a90e492aaeaeaf852ad9f2914e52e4131462e65eb9551074548718a8b92bf8`).
Program: `main.ts` (starter copy pattern, Node stdlib only) — UNCHANGED from v2/v3.
LICENSE starter byte-identical — UNCHANGED.

## Stories: 44, unchanged from v3 (see AUDIT-v3.md for the full list)

The 44 stories are the same verified 3-December stories as v3 — 12 leads
+ 32 ALSO. No story was added, dropped, or re-dated in v4. What changed is
presentation only (bigger redrawn scenes + top-1/top-2 layout family).
The 4 date corrections from v2/v3 are all still in place:

1. **Gukesh** — lead #5: "GUKESH MUST WIN GAME 8 TO SAVE TITLE", trails
   4.5–2.5, must win today (Game 8 played 3 Dec; Game 7 was 2 Dec).
2. **Nvidia** — lead #6: "NVIDIA'S TOP LAWYER CONTRADICTS HUANG" (Tim
   Teter grilled 3 Dec, closed-door; Huang testified 2 Dec).
3. **Delimitation** — lead #1 (hero): "RAJYA SABHA VOTES ON DELIMITATION
   TODAY"; the 363–166 vote was the Lok Sabha on Tuesday (shown as
   context in the chart + deck, not as today's event).
4. **Kim** — lead #2: "KIM ENDS BEIJING VISIT, HEADS HOME" (arrival was
   1 Dec; the 3 Dec story is the visit ending). ALSO #33 no longer
   duplicates Kim: it is the yen story (161.47/dollar, Reuters).

Region counts (strip, sums to 44): E. Asia 3 · S. Asia 5 · SE Asia 1 ·
Mideast 5 · Europe 12 · Africa 4 · N. Amer. 11 · S. Amer. 1 · Oceania 1 ·
Global 1 = 44. 9 regions.

## ALSO shortenings (variant B only)

Variant B's ALSO column is narrower (616px, 3 cols, 8px font), so its 32
items were shortened to ≤32 characters each. Same verified facts as
ALSO_V3, only wording compressed — checked item by item:

- "Rubio warns Ukraine spillover" (was "…warns of Ukraine spillover")
- "Pakistan PM in Moscow talks" (was "…holds Moscow talks")
- "Senegal: TikTok boat clips" (was "…remove TikTok boat clips")
- "Judge OKs $35m Epstein deal" (was "US judge OKs $35m Epstein deal")
- "Eurozone inflation eases: 3.7%" (was "…eases to 3.7%")
- "UK summons Chinese envoy" (was "…Chinese ambassador")
- "MPs ban smart glasses" (was "UK Parliament bans smart glasses")

All 32 ALSO_B strings measured programmatically against the column width
(172px at 8px): **0 exceed the limit** — no item is truncated on the page.

## What changed vs v3 (presentation)

- All 11 lead scenes redrawn with more elements, gradients/shading and
  depth (see candidates-v4.md for the per-scene inventory). Scenes are
  bigger: B's small cards 88px (53% of card height) vs v3 ~1/3.
- Layout now strictly inside the top-1/top-2 family (B = top-2 model:
  6-number stat strip + region + UTC on top, 3 big leads, 9 small,
  map + ALSO side by side).
- Hero chart: `ill_votebar_v4` — full chart mode from scene height 64
  (v3 needed 80), title shifted clear of the number badge, "363 FOR"
  shifted clear of the badge.
- WHY IT MATTERS on all 3 big leads (was: hero only in v3 B).
- Map legend: greedy packing, never overflows the band (v3's half-split
  cut "California" on the narrow map).
- DATE CHECK now also notes the unsettled Mauritania toll range
  (50–224 reported; page uses the IOM 100+ figure).
