# AUDIT-v3 — news-image-20261203, slot 1 GRIND v3 (pemenang turnamen: layout B)

Entry: `entry.png` = winner of the v3 tournament (see candidates-v3.md),
1024×1024 RGB PNG, 176.548 byte, sha256
`a6a90e492aaeaeaf852ad9f2914e52e4131462e65eb9551074548718a8b92bf8`,
deterministic (2 runs byte-identical). v2 backed up as `v2-entry.png`
(sha256 `e6d70a3590941765772d27b8bfd0c0b5ebfd1dcb5a466dd0e2fc69deb3d427e3`).
Program: `main.ts` (starter copy pattern, Node stdlib only) — UNCHANGED from v2.
LICENSE starter byte-identical — UNCHANGED.

## What changed vs v2

v2 already had the top-10 pattern (44 stories, 9 regions, 12 leads, map, ALSO 32,
DATE CHECK, timeline, sources + chips). v3 adds the five elements the News 29
top 1–2 entries have that v2 lacked (studied from `news29-top1.webp`
@mals620, 45 stories, 10 regions; `news29-top2.webp` @icantcodefyi, 49 stories,
13 regions):

1. **Drawn data-chart hero.** Top 1–2 use a drawn Spain hemicycle + big numbers.
   Here: the Lok Sabha vote 363–166 as a stacked bar (green 363 FOR / red 166
   AGAINST of 529, white tick at the two-thirds bar 353, caption "529 VOTES CAST
   • PASSED • ⅔ BAR 353"). Numbers verified: Lok Sabha passed the delimitation
   bills 363–166 on Tuesday 1 Dec (AUDIT-v2). The hero is the Rajya Sabha vote
   TODAY; its deck frames the Tuesday vote as context ("Lok Sabha passed them
   363–166 on Tuesday") — no wrong date claim. Hero display title shortened to
   "RAJYA SABHA VOTES TODAY" (one line at 26px); full title
   "RAJYA SABHA VOTES ON DELIMITATION TODAY" stays the story's title in this audit.
2. **Region count strip** (top-2 pattern): "E. ASIA 3 · S. ASIA 5 · SE ASIA 1 ·
   MIDEAST 5 · EUROPE 12 · AFRICA 4 · N. AMER. 11 · S. AMER. 1 · OCEANIA 1 ·
   GLOBAL 1 = 44". Assignment (each story exactly one region, sum verified 44):
   E ASIA 3 = Kim, yen, Chinese cloud giants. S ASIA 5 = Rajya Sabha, Pakistan PM
   Moscow, Pakistan blast, Indian youth wing, AAP MLAs. SE ASIA 1 = Papua arson.
   MIDEAST 5 = Israel outposts, UAE quits Sudan group, UN Lebanon, Arrow-4 test,
   UN rights chief. EUROPE 12 = Kyiv, Gukesh (Geneva), Germany space, Rubio
   Ukraine warning, Estonia border, Tusk, Eurozone inflation, Dutch PM, UK
   summons, OpenAI UK test, France poverty, UK Parliament. AFRICA 4 = Mauritania
   boat, Senegal TikTok, Russian ship off Egypt, South Africa cricket.
   N AMER 11 = Epstein bill, Nvidia lawyer, Trump budget, California storm, US
   judge, SpaceX, US Treasury, World Liberty token, Canada cyberattack, Nvidia
   servers, Tijuana floods. S AMER 1 = Peru. OCEANIA 1 = Victorian election.
   GLOBAL 1 = ancient mountain range (The Conversation; location not pinned).
3. **Chip legend** (top 1–2 pattern): OFFICIAL an authority's own word or count ·
   CONFIRMED two or more outlets · REPORTED one outlet or monitor · TODAY
   happening today. Only the four chips actually used are defined (no CLAIM —
   v2/v3 use none).
4. **Numbered ALSO 13–44** with sources (top 1–2 pattern).
5. **Map pin legend** listing each numbered place under the map (top 1–2 pattern).
   Washington appears 3× (leads 3, 6, 7 in v3 order) — pins are offset
   (dx/dy from v2) so all three show.

## ALSO #33 replacement (the v2 duplicate — FIXED)

v2 ALSO #33 "Kim ends China visit, leaves by special train" duplicated lead #1
("KIM ENDS BEIJING VISIT, HEADS HOME"). Replaced with:
**"Yen slides to 161.47 per dollar, a four-month low" — Reuters.**
Verified 3 Dec 2026: Argus weekly recap ("12-03 | Japan Yen weakens to 161.47
per dollar, a four-month low, raising intervention watch"); swarms.news 3 Dec
digest ("Also on Thursday 3 December: 1. YEN — Yen at 161.47"); One Turn Japan,
Thursday 3 Dec ("Yen weak at 160 per dollar; US yields above 5% ... finance
minister warned authorities stand ready to act"). Japan had zero stories in v2.

## Display shortenings (same verified stories, one-liners kept inside one line)

- "US judge approves a $35m Epstein estate settlement" → "US judge OKs $35m
  Epstein estate deal"
- "Indian youth wing protests parliament expansion bills" → "Indian youth wing
  protests expansion bills"
- "Russian ship Baltic Leader believed sunk off Egypt" → "Russian ship Baltic
  Leader feared sunk off Egypt"
- "Two AAP MLAs quit, switch to BJP ahead of Punjab polls" → "Two AAP MLAs quit,
  switch to BJP"
- "Peru: complaint vs ex-president Boluarte advances" → "Peru: complaint vs
  ex-president Boluarte"
- "Senegal asks TikTok to remove migrant-boat content" → "Senegal asks TikTok to
  remove boat content"
- "SpaceX targets 4 December for its 15th booster flight" → "SpaceX targets Dec 4
  for 15th booster flight"
- "Chinese cloud giants shift budgets to domestic chips" → "Chinese cloud giants
  shift to domestic chips"
- "Scientists find traces of an ancient mountain range" → "Scientists find traces
  of ancient mountains"

## Date fixes carried over from v2 (do not reintroduce the v1 errors)

Gukesh Game 8 (not Game 7) · Nvidia lawyer Teter (not Huang) · Rajya Sabha votes
today (not Lok Sabha) · Kim "ends visit" (not "welcomes"). See AUDIT-v2.md for
sources. DATE CHECK and timeline unchanged from v2.

## Lead order in the winning layout B

Delimitation (#1, hero) · Kim (#2) · Epstein (#3) · Kyiv (#4) · Gukesh (#5) ·
Nvidia (#6) · Trump (#7) · Germany (#8) · Mauritania (#9) · Israel (#10) ·
Papua (#11) · California (#12). Editorial call: the delimitation vote is the
day's biggest democratic event and the chart story, mirroring top 1 (whose hero
is also its #1 story). Map pins and ALSO numbering (13–44) follow this order.

## Kit compliance (unchanged from v2)

PNG 1024×1024, ≤1 MiB, deterministic (2 runs byte-identical). No network at
runtime. `transcripts_required: true` (no strict flag). Judge z-ai/glm-5.3-flash
pairwise. All illustrations are flat vector-style drawings; "Scenes are drawn,
not photographs" in the footer.
