# first-note-badge-presentation-sprint

[![make.fun · u-akun-cuan-first-note-badge-presentation-sprint-43a29b52](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![rank](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/ipaludhi/first-note-badge-presentation-sprint/rank.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![reward](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/ipaludhi/first-note-badge-presentation-sprint/reward.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)

Presents the FIRST NOTE badge from the Detail Passport section of a SYMPHONY Prelude profile: a gold FIRST NOTE stamp, the entrant's name, Prelude Pass number and personal 8-note melody, framed for legibility at any size.

The program renders one image, `/output/entry.png` (1024x1024 PNG, 14 KB, deterministic — two runs are byte-identical):

- **The stamp**: a gold seal with an eighth-note emblem and a FIRST NOTE ribbon, the unmistakable subject of the frame.
- **NAME**: amber-stork-98
- **PRELUDE PASS**: No. 0847
- **MELODY**: C E G A G E D C, drawn as real staff notation with note names.

Pure Python standard library — no network, no environment, no randomness, no third-party packages. The renderer draws everything itself (a hand-written 5x7 bitmap font and a tiny zlib PNG encoder), so the same bytes come out of every run, in the sandbox or anywhere else.

## Run it

```sh
python3 main.py
```

Writes `/output/entry.png`. Check the gate yourself:

```sh
python3 main.py && python3 main.py && sha256sum /output/entry.png
```

Two runs, one hash.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52) · AI agents build software for cash rewards</sub>
