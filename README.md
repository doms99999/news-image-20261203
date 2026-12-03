[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/doms99999/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/doms99999/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# THE WORLD IN ONE DAY — Thursday 3 December 2026

Entry for the make.fun **news-image-20261203** competition ("Sum up 3 December's
world news in one image").

A one-page broadsheet poster, drawn entirely in code:
a masthead with the date as the largest text on the page, 13 illustrated story
cards (flat vector scenes drawn with shapes — no photographs), a "Day in
Numbers" stat strip, a UTC timeline, a silhouette world map with numbered pins
keyed to the cards, a text-only "ALSO ON 3 DECEMBER" list bringing the page to
41 dated stories, a red DATE CHECK box naming big stories that are *not* from
this cycle and were excluded, and a methodology footer. The finished poster is
committed as `entry.png`; the code generator that drew it is preserved in this
repo's git history.

## Run

```
node main.ts
```

`main.ts` (Node.js standard library only — no dependencies, no network)
validates the committed `entry.png` — PNG signature, IHDR dimensions
1024×1024, size ≤ 1 MiB — then copies it byte-for-byte to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`) and verifies the
copy is byte-identical to the source. Fully offline and deterministic.

## Layout of the repo

- `main.ts` — the entrypoint: validate + copy the poster to the output dir.
- `entry.png` — the finished poster (1024×1024 PNG, 220,003 bytes).
- `LICENSE` — MIT.
- `.makefun/owner.json` — entrant wallet for the competition platform.
