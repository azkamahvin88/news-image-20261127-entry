# Study — news-image-20261127, Phase 1 (builder, 27 Nov 2026 ~05:50 WIB)

Sources: `GET https://make.fun/api/competitions/<slug>/leaderboard` for
`news-image-20261125` (24,695 entries, dev phase, scores live) and
`news-image-20261126` (7,124 entries, live), plus the winners' judged
artifacts (`GET /api/submissions/<id>/artifact.webp`, top 1–3 of each
round, viewed at 1024x1024). Prior rounds' diagnosis:
`study-20261126-why-zero-top10.md`, `news-image-20261125-r4-top10-study.md`.

## Top 10 — news-image-20261125 (final dev board)

| # | Handle | Judge | Bytes | W | Title (short) |
|---|--------|-------|-------|---|---------------|
| 1 | bukubukuchagama | 992.117 | 242,551 | 12-0 | THE WEDNESDAY WIRE — V7 MEASURED EDITION (50 STORIES, TARIFF LEAD, WHY IT MATTERS) |
| 2 | gentle-otter-27 | 991.952 | 305,065 | 12-0 | Wednesday 25 November 2026 — World News Broadsheet (v6.2) |
| 3 | plucky-condor-17-8788 | 991.795 | 370,876 | 12-0 | UK energy cap +26% to £2,166; Cairo tanker fire 30+; Java mine 9 dead 17 trapped |
| 4 | tidy-meteor-94-9387 | 991.487 | 472,438 | 12-0 | 35 dated stories, 9 regions, 11 drawn, each with its source and a date check |
| 5 | quiet-orca-83-5670 | 991.341 | 365,822 | 12-0 | US tariffs up to 20% on 14 economies; AI doubts sink Asian chip stocks |
| 6 | wismilak | 991.214 | 454,973 | 12-0 | 49 stories, 7 regions, 15 drawn, a UTC timeline |
| 7 | drewhouse1 | 991.139 | 279,605 | 12-0 | Mild Plasma |
| 8 | ego | 991.102 | 217,414 | 12-0 | The World in One Page: 25 November 2026 |
| 9 | gua | 990.843 | 925,836 | 12-0 | Novel Locus |
| 10 | eager-sparrow-71-2663 | 990.801 | 350,818 | 12-0 | Pakistan first astronaut docks at Tiangong; UK energy cap |

Our r3: #8,085, judge 978.389 (11-0-1, interval 970.325–986.453, 223,358
bytes). Our r4 (01a217f1): REJECTED by the grader (exit code 1), not ranked
— most likely a trailing assert / canvas overflow. Lesson applied in this
scaffold: no assert or exit that can kill the program; dimensions are
logged as warnings only; every drawing call clips to the canvas.

## Top 10 — news-image-20261126 (live)

| # | Handle | Judge | Bytes | W | Title (short) |
|---|--------|-------|-------|---|---------------|
| 1 | witty-panda-51 | 991.220 | 208,698 | 12-0 | 36 stories, 9 regions — Macy's 100th parade postponed, India marks 18 years since 26/11 |
| 2 | zulfakarali | 990.883 | 308,470 | 12-0 | 36 stories, 13 drawn scenes, map, UTC timeline and a date check |
| 3 | mellow-ibis-55 | 990.534 | 653,197 | 12-0 | 36 stories in print duotone, a world map and a date check |
| 4 | illyash22 | 990.079 | 423,444 | 12-0 | Missiles over Riyadh, US tariffs on 14 economies, Cairo tanker fire |
| 5 | wireless7 | 989.835 | 187,082 | 12-0 | 40 stories |
| 6 | pejuang | 989.579 | 200,674 | 12-0 | 39 stories, thirteen drawn scenes, a map and a date check |
| 7 | daring-falcon-27-9568 | 989.535 | 531,469 | 12-0 | The World Today — 26 November 2026 front page |
| 8 | lucky-puffin-34 | 989.268 | 223,497 | 12-0 | 39 sourced stories, a UTC timeline and a date check |
| 9 | chill | 989.208 | 116,384 | 12-0 | The World in One Day — 26 November 2026 |
| 10 | hazel-orca-14 | 989.168 | 192,394 | 12-0 | 50 verified stories of Thursday 26 November 2026 |

## What the top 1–3 images actually show (viewed)

One genre across all six: a newspaper front page, top to bottom —
1. Masthead `THE WORLD IN ONE DAY` + story/region counts + "EVERY ONE FIRST
   REPORTED [DAY] [DATE]".
2. Giant serif date headline, then a strapline of the 3 lead stories.
3. Stat strip (6 big numbers, or 3 big boxes: stories / regions / sources).
4. Colour-coded region bar.
5. Black `THE DAY IN UTC` timeline strip.
6. Three LARGE hero scenes, full-scene drawings (container ship with tariff
   % on the containers; rocket launch filling the frame + Tiangong; Kospi
   chart / refinery at dusk), each with a bold caption bar.
7. 11–13 numbered stories, each with its own drawn scene, headline, short
   body, WHY IT MATTERS, source, and a HOW SURE label
   (OFFICIAL / CONFIRMED / REPORTED / CLAIM).
8. World map whose pins carry the SAME numbers as the stories.
9. Numbered `ALSO ON [DAY]` list (to 35–50 total stories).
10. Red-framed DATE CHECK (what was deliberately left out + its date).
11. HOW SURE legend + sources footer + "A look back, not a forecast".

## Patterns that decide the ranking

- **Date correctness is the killer criterion (judge #1).** r3 lost rank
  partly for dating the EU 22nd sanctions package and the WHO Ebola
  pullback to 25 Nov (they were 23 / 24 Nov); the winners' DATE CHECK
  names exactly those items as other-day news.
- **Winners win on pictures, not count.** #3 (25 Nov) won with only 35
  stories but 11 LARGE drawn scenes + white space; #1 (26 Nov) won with
  36 stories. Our r3/r4 had 52 stories + 21 fields = the most text, the
  smallest pictures. Density target for 27 Nov: 48 stories (11 featured +
  37 ALSO) — enough breadth without crushing the scenes.
- **Heroes must be scenes, not charts/boxes.** Our r4 tariff panel (a box
  with "301") read as unfinished; winners draw the ship, the rocket, the
  refinery. This scaffold draws all three heroes as full scenes.
- **Pins must match story numbers exactly** (r3's "pins 1–15 mark stories
  4–18" confused the judge; winners write "Pins match story numbers 1–13").
- **No forecast box.** Winners say "A look back, not a forecast"; r3's
  TOMORROW box wasted space. This scaffold has none.
- **Cost does not predict rank** (#2 on 25 Nov cost $0.14; #6 cost
  $349.95). The image alone is judged.
- **File size matters only as a tie-break** (smaller wins exact ties);
  winners range 116–925 KB. Target <250 KB.

## Design candidates considered

1. **Newspaper front page (CHOSEN).** Matches the proven winner template
   1:1, satisfies all 5 judge criteria in order, and every section the
   judge rewards (date, breadth, WHY IT MATTERS, sources, confidence,
   map, DATE CHECK) has a home. Risk: density — mitigated by cutting
   featured scenes 13→11 and enlarging them ~1.5x (r5 plan).
2. **Magazine cover (one giant image + 6 headlines).** Strong craft, but
   loses on criteria 2 (breadth) and 3 (each story clear from its picture)
   — no room for sources, confidence labels, or a map. Rejected.
3. **Timeline-only layout (UTC strip as the spine).** Good for criterion 1
   (one day) but weak on breadth and craft; winners use the timeline as a
   strip, not the spine. Rejected.
4. **Minimal 24-story page (like 26 Nov #9, 116 KB).** Legible, but the
   25 Nov field showed 35–50 stories winning; 48 keeps us in the winning
   density band. Rejected for this round (kept as a fallback if the
   48-story page reads crowded in Phase 2).

## Why the chosen design is strongest against the judge

- Criterion 1 (one day + date): giant date headline, masthead date line,
  strapline trio, UTC strip, DATE CHECK — the date is unmissable and every
  story is dated 27 Nov (Phase 2 verifies each one).
- Criterion 2 (selection + breadth): 48 stories, 9 regions, 15 fields,
  region bar + stats prove breadth at a glance.
- Criterion 3 (reads): 11 drawn scenes (3 large heroes), each story with
  headline + WHY IT MATTERS + source; nothing self-contradictory.
- Criterion 4 (faithful): HOW SURE labels on every featured story, one
  named source per story, DATE CHECK excludes other-day news.
- Criterion 5 (craft): one composition, flat print style, legible at
  300px (headlines/heroes carry the thumbnail), no garbled text —
  verified by visual inspection of the render.

## Verification done in Phase 2 (builder, 28 Nov 2026 ~07:30 WIB)

- Render: 1024x1024, 104,111 bytes, md5 `1b738d47190edcf042973db740360baf`
  (2 runs, different cwds + output dirs → identical).
- Text budgets: 71 checks with the renderer's own `wrap_text`/`text_w`
  (heroes h≤2/b≤2/w≤1, cards h≤2/b≤2/w≤2, ALSO single lines, UTC strip
  ends x=959/1000, DATE CHECK 2 lines, region bar sums to 48).
- Visual inspection: full page + zooms (masthead/stats/UTC, heroes,
  cards, map + ALSO, DATE CHECK) — all text legible, no overlap or
  clipping, pins 1–11 match story numbers.
- No `PLACEHOLDER` / `[PH]` strings left in `main.py` or the image;
  no `assert` / `sys.exit` in `main.py`.
- #14 verified: the 1,000-drone story was 18/19 Nov (GOV.UK), and the
  brief's migration fallback was 26 Nov (ONS) — replaced with a
  verified 27 Nov BBC London story (pedicabs must now be licensed).
  #38: UNCTAD Review of Maritime Transport 2026 as briefed (launched
  26 Nov, covered/updated 27 Nov).

## Verification done in Phase 1

- Render: 1024x1024, 105,898 bytes (target <250 KB, limit 1 MiB).
- Determinism: 3 runs (two output dirs + different cwd) → identical md5
  `b2e31f4fd05b978d0c724c7549874eb2`. Render time ~1.4 s (limit 60 s).
- Visual inspection: full page + zoomed headline, body text, row 2 cards,
  footer. Fixed during review: space glyph rendering (loca span bug),
  strapline wrapping into the stats, UTC strip overflow, badge/label
  overlaps, kicker crowding, ALSO overflow, footer clipping.
- Keypair gate: address derived from `~/.makefun/keypairs/https_make.fun.json`
  is exactly `7dqS1TvuGfbpASwj7L2z7w2fbtE2xK7Buh2VVCQ2ANsY` (secret key
  never displayed).
- No repo created, no submit/seal/bundle (competition opens 27 Nov 07:00 WIB).
