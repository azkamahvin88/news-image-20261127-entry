# Design — news-image-20261127 (Phase 1 scaffold)

## Files

- `main.py` — pure-stdlib Python 3.13 renderer (no PIL, no network, no
  wall clock, no randomness). Writes `/output/entry.png` (or
  `$MAKEFUN_OUTPUT_DIR/entry.png`).
- `entry.png` — reference render of the scaffold (105,898 bytes).
- `fonts/` — DejaVu Serif Bold, DejaVu Sans, DejaVu Sans Bold (OFL).
  The renderer parses these TTFs itself (cmap format 4, glyf simple +
  composite, quadratic flattening, 2x-supersampled coverage) so the image
  is identical in any Python 3.13 stdlib-only sandbox.
- `study.md` — top-10 study + design decisions.
- `design.md` — this file.

## Layout (1024x1024, y-budget)

| y | Section |
|---|---------|
| 8–30 | Masthead: `THE WORLD IN ONE DAY` (left) + `48 STORIES · 9 REGIONS · EVERY ONE FIRST REPORTED FRI 27 NOV 2026` (right); double rule |
| 44–98 | Giant serif headline: `Friday 27 November 2026` (54px) |
| 104–121 | Strapline (3 lead stories, serif italic, 1 line, 14px) |
| 130–172 | Stat strip, 6 cells: 48 STORIES / 9 REGIONS / 11 DRAWN SCENES / 37 ALSO LISTED / 17 SOURCES / 15 FIELDS |
| 178–200 | Colour region bar (9 segments, counts sum to 48) + label line |
| 204–222 | Black `THE DAY IN UTC` strip (6 timed items) |
| 228–378 | 3 hero scenes (317x150 each): container ship w/ tariff % / rocket launch + Tiangong / Kospi chart; caption bar + number badge |
| 384–486 | 3 hero text blocks: kicker (place · field + confidence chip + PLACEHOLDER tag) + headline (2 lines) + body (2 lines) + WHY IT MATTERS (1 line, source in parens) |
| 490–630 / 632–772 | 8 small story cards (235 wide, 2 rows of 4): scene 46px + kicker + headline (2 lines) + body (2 lines) + WHY IT MATTERS (2 lines) |
| 778–950 | Map (300x146, pins 1–11 = story numbers) + ALSO list (37 items, 2 columns, 8.5px, `[PH]` prefix) |
| 962–990 | DATE CHECK, red frame, 2 lines |
| 996–1018 | HOW SURE legend + footer (placeholder notice) |

Text budgets are enforced by measurement, not hope: every headline /
body / WHY line was checked with `wrap_text` against its pixel width
before rendering (see study.md verification notes).

## Data model (in `main.py`)

- `FEATURED`: 11 stories — num, region, field, place, conf
  (OFFICIAL/CONFIRMED/REPORTED/CLAIM), scene key, caption, headline,
  body, why, source (one short source), lon/lat for the map pin.
- `ALSO`: 37 items — (num 12–48, city, headline, source).
- `STATS`, `REGION_BAR` (counts sum to 48), `UTC_ITEMS` (6),
  `DATE_CHECK_ITEMS` (4 other-day items with their real dates),
  `STRAPLINE` (the 3 hero headlines).
- `SCENES`: 11 flat vector scene painters (ship, rocket, chart,
  parliament, refinery, court, market, mine, storm, store, gaza).
  Chips/labels sit top-right so the top-left number badge never covers them.

## Phase 2 status: FINAL (28 Nov 2026, builder)

Data replaced with verified Friday 27 November 2026 news (48 stories,
11 featured + 37 ALSO, 9 regions, 15 fields, 11 unique sources). All
PLACEHOLDER tags removed. New hero scene `coast` (satellite + sinking
coastline) for story #3; `chart` redrawn as a rising Wall Street chart;
stale scene chips corrected (`parliament` chip removed, `court` now
BERSALAH, `market` AI CHIPS, `storm` 500.000 GELAP). Every text block
re-measured with the renderer's own wrap (71 checks pass). Render 2x
from different cwds → identical md5 `1b738d47190edcf042973db740360baf`,
104,111 bytes, 1024x1024. Visual inspection (full page + zooms) passed.

## Phase 1 status: PLACEHOLDER

All 48 stories are placeholders, marked in the image: a red
`PLACEHOLDER` tag on every featured kicker, `[PH]` on every ALSO item,
and a footer line stating Phase 2 replaces all stories with verified
27 Nov news. The placeholder copy reuses the previous rounds' lead
topics as structural stand-ins only — it must NOT be submitted as-is.

## Phase 2 plan (28 Nov morning WIB, after 28 Nov 07:00 WIB)

1. **Research the real 27 Nov 2026 news** (day ended everywhere on
   Earth): Reuters, AP, AFP, BBC, Yonhap, Xinhua, Al Jazeera, national
   wires. Pick the day's most consequential stories across 9 regions /
   15 fields; keep the same 3 hero slots (lead story / space-or-science
   / markets) unless the day's news dictates a different trio.
2. **Verify the date of EVERY story** = happened or first reported
   Friday 27 Nov 2026 (UTC, any time zone). Anything from 25/26 Nov
   moves to DATE CHECK with its real date — never into the story grid.
   Check every number for plausibility (no impossible figures like r3's
   10.7m). Keep WHY IT MATTERS honest (no hype, no speculation as fact).
3. **Replace data only**: edit `FEATURED` / `ALSO` / `STATS` /
   `REGION_BAR` / `UTC_ITEMS` / `DATE_CHECK_ITEMS` / `STRAPLINE` in
   `main.py`; remove the PLACEHOLDER tags (kicker tag + `[PH]` prefixes +
   footer notice) once data is real. Keep layout, scenes, map, and the
   48-story / 9-region / 15-field structure (adjust counts only if the
   real story set forces it; keep total 48–50).
4. **Scene fit**: if a real lead story needs a different hero scene
   (e.g. a summit, a storm, a court verdict), add a painter to `SCENES`
   in the same flat style and point the story's `scene` key at it.
   Keep heroes as full scenes, never charts-in-boxes.
5. **Re-verify**: 2 runs → identical md5; visual inspection (full page +
   zooms); check every text block still fits its budget (re-run the wrap
   check); entry.png <250 KB; no assert/exit that can fail.
6. **Repo + submit (Phase 2 / coordinator)**: create the GitHub repo
   ONLY after the competition opens (27 Nov 07:00 WIB), add
   `.makefun/owner.json` with wallet
   `7dqS1TvuGfbpASwj7L2z7w2fbtE2xK7Buh2VVCQ2ANsY`, LICENSE (MIT),
   commit, bundle transcripts, `makefun check`, then submit.
   Force_Last: the newest submission replaces older ones, so do not
   submit the placeholder scaffold.

## Known limitations / polish ideas for Phase 2

- Hero scenes are flat vector drawings (stdlib-only constraint); winners'
  scenes are more detailed. If time allows, enrich the 3 heroes with
  more shapes/shading — but never at the cost of the text budgets.
- Small scenes are schematic icons; keep them that way (they read at
  thumbnail size) and spend detail on the heroes.
- The rocket smoke and storm lightning are simple shapes; fine as-is.
- Map continents are simplified polygons (equirectangular); pins are
  what the judge checks — verify each real story's lon/lat when data
  is replaced.
