# TEST_RESULTS — news-image-20261203

## Poster (entry.png)

- 1024 x 1024, 245,560 bytes (cap 1 MiB), PNG signature verified.
- `main.py` (stdlib only) run twice to two output dirs: byte-identical
  outputs, both identical to the committed `entry.png`.
- Visual check at full size + 300 px thumbnail: the date
  "Thursday 3 December 2026" is the largest masthead element and reads at
  300 px, with the 3 consensus leads in the subtitle and the 6 DAY IN NUMBERS
  figures directly under the masthead.
- Weekday verified against the calendar: 3 Dec 2026 is a Thursday
  (`date -d 2026-12-03`).
- 46 stories (13 picture stories + 33 briefs), 12 region bands (every band
  carries at least one story; largest band Western Europe 8/46), 16 fields.
  Sport: 1 brief (Hamilton), never a picture story.
- Every picture story fills its card with a scene/diagram drawn for the
  story; hero #1 is a map (Strait of Hormuz); hero #2/#3 are full scenes.
- Confidence tag on every picture story and every brief.
- DATE CHECK lists 5 items from 2 Dec, 1 earlier item, 3 "not yet" items.

## Story verification (3 Dec 2026, first reports)

- Hormuz tanker mine, Kyiv mall strike (4 killed, Klitschko), Gaza force
  500/60 days, Nepal 3,915, November +2.05C, Buffett 96, Huang testimony,
  Eisenkot, AVIC jet, Europa Clipper flyby, Senegal boat + 15,754 Canary
  arrivals, markets S&P 7,405.98 +0.06% / Dow 51,156.87 -0.20% / Nasdaq
  24,773.02 +0.34%, India 177-65 — each confirmed against Reuters / AP /
  Al Jazeera / AFP / SCMP / BBC / NASA / FAO / UN / Oxfam / RNZ reporting
  of 3 Dec 2026 (see `research.md`).
- Markets: final closes used (S&P 7,405.98, Dow 51,156.87, Nasdaq
  24,773.02); preliminary prints that disagreed were not used.

## Gate

- News-image gate = kit check (`node cli/makefun.mjs check --kit <kit>
  --repo <repo> --transcripts <bundle>`), run before submit; result
  recorded in the submit report. No local scorer exists for this bounty.
