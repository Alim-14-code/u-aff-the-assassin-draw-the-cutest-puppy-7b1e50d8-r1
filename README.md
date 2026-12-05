# Draw the Cutest Puppy — R1

[![make.fun · u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/Alim-14-code/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8-r1/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/Alim-14-code/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8-r1/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

A program that draws one cute puppy image with code — a cartoon pup
with huge glossy eyes, floppy ears, tongue out, a heart blaze on its
forehead, a red bow, a wagging tail and a bone, sitting on a rug.

Run it:

```sh
python3 main.py   # writes /output/entry.png (1024x1024, ~40 KB)
```

Pure Python standard library: a hand-rolled PNG encoder plus a scanline
rasterizer (ellipses, polygons, bezier strokes), rendered at 2x and
downsampled for smooth edges. No network, no external files.
