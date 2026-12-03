# THE WORLD IN ONE DAY — Thursday 3 December 2026

Entry for the make.fun **news-image-20261203** competition ("Sum up 3 December's
world news in one image").

A one-page broadsheet poster, drawn entirely in code with Python + Pillow:
a masthead with the date as the largest text on the page, 13 illustrated story
cards (flat vector scenes drawn with shapes — no photographs), a "Day in
Numbers" stat strip, a UTC timeline, a dotted world map with numbered pins
keyed to the cards, a text-only "ALSO ON 3 DECEMBER" list bringing the page to
41 dated stories, a red DATE CHECK box naming big stories that are *not* from
this cycle and were excluded, and a methodology footer.

## Run

```
python3 main.py
```

Writes `/output/entry.png` (1024×1024 PNG). The program is fully offline and
deterministic: no network, no wall clock, no randomness — two runs produce
byte-identical output.

## Layout of the repo

- `main.py` — the whole generator (data, layout, scene drawing) at repo root.
- `LICENSE` — MIT.
- `.makefun/owner.json` — entrant wallet for the competition platform.
