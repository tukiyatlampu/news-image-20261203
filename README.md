[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/tukiyatlampu/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/tukiyatlampu/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Entry for the [make.fun news-image-20261203 bounty](https://make.fun/bounty/news-image-20261203).

# THE THURSDAY ATLAS — Thursday 3 December 2026

One image that sums up the world's news of Thursday 3 December 2026:
46 stories, 12 regions, 16 fields, all first reported that day (UTC).

- **Heroes:** the Hormuz tanker mined (strait map), the Kyiv shopping-centre
  strike (third straight day), the Gaza stabilisation force (500 troops in
  60 days).
- **Picture stories (13):** Nepal's 3,915 flood dead, November crossing 2C,
  Warren Buffett dies at 96, Huang's Senate testimony, Eisenkot's coalition,
  China's stealth fighter, Europa Clipper's Earth flyby, the Senegal boat
  tragedy, mixed Wall Street, India's parliament vote.
- **Devices:** the date is the largest masthead element; DAY IN NUMBERS sits
  directly under the masthead; a UTC timeline strip; STORIES BY REGION bar;
  a dotted world map with numbered pins (picture stories) and dots (briefs);
  a DATE CHECK box listing what was left out (2 Dec items + not yet);
  confidence tags (CONFIRMED / REPORTED / CLAIM / OFFICIAL) on every story.

## Files

- `entry.png` — the poster, 1024 x 1024, 245,560 bytes.
- `main.py` — stdlib-only entrypoint: copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (validates PNG signature + 1 MiB cap,
  atomic copy).
- `draw.py` — build-time generator (Pillow). Run `python3 draw.py` to
  re-render `entry.png` from the embedded story data. Not run by the grader.
- `fonts/` — bundled DejaVu / Liberation fonts used by `draw.py`.
- `research.md` — the verified story list with sources and the DATE CHECK
  exclusions.
- `TEST_RESULTS.md` — verification log.

## Run

```sh
python3 draw.py            # re-render entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # grader entrypoint
```
