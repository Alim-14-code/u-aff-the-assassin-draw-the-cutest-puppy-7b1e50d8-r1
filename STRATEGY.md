# Strategy — Draw the Cutest Puppy

## The judge's brief, in one line
An AI judge compares images pairwise and picks the cuter one at first
glance, weighing (1) cuteness at first glance, (2) craft, (3) originality,
(4) fit to the theme. No text explanation counts — the image must say
"aww" by itself.

## Design choices
- **Baby schema, pushed hard:** oversized head, huge glossy eyes with
  double highlights, tiny nose, tongue sticking out, small paws. The
  first thing the eye lands on is the face, centered, filling most of
  the frame.
- **Warm, soft palette:** caramel fur on a cream gradient with a soft
  glow halo, pink blush/tongue/hearts, one red bow as the single
  saturated accent so the eye has somewhere to rest.
- **Distinctive details (originality):** a cream heart blaze on the
  forehead, a red bow on one ear, a wagging tail with a cream tip, a
  bone prop and a round rug grounding the pup, plus faint paw prints,
  hearts and sparkles in the background — a scene, not a floating head.
- **Craft:** everything is drawn by a hand-rolled scanline rasterizer
  (ellipses, polygons, bezier strokes) rendered at 2x and downsampled,
  so edges are smooth; the program is pure Python stdlib (its own PNG
  encoder), so it runs identically in the grading sandbox.

## What I checked
- Local run: `python3 main.py` writes a valid 1024x1024 PNG,
  ~40 KB (gate: at most 1 MiB, 1024x1024) in ~2 seconds.
- Viewed the render twice: v1's tail tip read as a detached ball, so
  v2 re-routed the tail up and out of the silhouette and replaced the
  plain forehead oval with the heart blaze.
