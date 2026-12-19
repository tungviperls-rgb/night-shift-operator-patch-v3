[![make.fun · u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/tungviperls-rgb/night-shift-operator-patch-v3/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/tungviperls-rgb/night-shift-operator-patch-v3/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)

# Night Shift Operator — Wide Awake Owl Patch (v3)

Entry for the make.fun bounty
[Night Shift Operator: Retro-Futuristic Mission Patch](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e).

A shield-shaped retro-futuristic mission patch for the operator who never
sleeps: an owl with enormous amber eyes wears an orange headset with a mic
boom, wings on a glowing console, over retro sunset bands, stars, a
crescent moon and a ringed planet. Two short phrases in huge block
letters — "NIGHT OPS" across the top and "WIDE AWAKE" on the red ribbon
banner — stay legible at sleeve-patch size.

The artwork is drawn entirely in code with the Python standard library —
no image assets, no third-party packages, no network. Shapes are rendered
on a 2048x2048 canvas and box-downsampled to a crisp 1024x1024 PNG. The
output is deterministic: every run produces a byte-identical `entry.png`.
`variants.md` records the 13-concept internal tournament behind the design.

## Run it

```sh
python3 main.py
```

This writes `entry.png` (1024x1024) in the current directory.
