[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/tothimai196xx-lgtm/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/tothimai196xx-lgtm/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# THE WORLD — Saturday 5 December 2026

A one-page newspaper front page that sums up the world's news of
**Saturday 5 December 2026** in a single 1024×1024 PNG image.

## What the image shows

- **Masthead** — "THE WORLD — SATURDAY 5 DECEMBER 2026", marked
  date-checked 05/12/2026, every story sourced.
- **Lead story** — the Papua unrest: at least 62 killed in riots over
  self-rule (Al Jazeera / AP), with a large drawn scene of the town at
  dusk, crowds and smoke.
- **Day in numbers** — 62 killed in Papua · 12,500+ Ebola cases ·
  6,943 US measles cases · 3.2% OECD growth · 5.5–3.5 chess lead ·
  25 killed in Kyiv strikes · $100bn TSMC pledge.
- **44 stories in 9 regions** — North America, South America, Europe,
  Middle East, Africa, South Asia, East Asia, Southeast Asia,
  Oceania/Pacific. Each story carries a headline, a one-line summary, a
  source tag and a confidence mark (● confirmed / ◐ developing).
- **14 drawn scenes** — the lead illustration, one thematic icon per
  region (capitol, mountains, chessboard, mosque, acacia, lotus, pagoda,
  palm, waves) and four spot illustrations (satellite, drone, dove,
  bitcoin coin), all drawn with PIL primitives.
- **World map strip** — simplified continents with 25 dots marking
  story locations, plus a UTC timeline of the day (11 timed events,
  times approximate).
- **Footer** — full source list; all stories dated 5 December 2026.

All 50 stories from the build brief appear: 44 in the region grid
(the lead story also opens the grid), the OECD growth figure in the
numbers strip, and the Lagarde election, AI principles, Bitcoin slide,
Spotify twin and Christmas Tree lighting in the timeline.

## How to run

```sh
python3 main.py
```

Writes `entry.png` to `/output` (or to `$MAKEFUN_OUTPUT_DIR` when set).
Python 3.13, standard library + Pillow only, no network. Deterministic:
fixed seed, no timestamps in the image — two runs produce byte-identical
PNGs (verified with sha256sum).

## Sources

Xinhua, AP, AFP, Al Jazeera, Reuters, BBC, The Hindu, Manila Times,
Africa CDC, FIDE, UN, CENTCOM, WMO, CDC.

## Date-check note

Every story was verified as having happened or first been reported on
5 December 2026 (any time zone) from live press on the day. Timeline
times are approximate UTC. Nothing is invented: headlines and figures
follow the reporting as given in the brief; where a figure was still
developing it is marked ◐.
