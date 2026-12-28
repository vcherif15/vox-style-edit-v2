# Research and generate assets (v2 upgrade 2)

v1 researched photos only, so scenes starved. v2 fills three slots
per scene, by research first, generation second, drawing third.

## The three slots
- hero: the subject cutout — person, object, building. Researched
  real picture whenever one exists. A named person means their face.
- support: a second real picture as a falling print or band — place,
  document, map, title page.
- texture: generated or drawn layer — diagram, page, pattern, prop.

Quota, enforced by `scripts/assets.py check`: at least 2 slots filled
per scene, a hero in every scene, every asset logged in
`photo-sources.txt` with source and licence.

## Research first
Order: Wikimedia Commons (public domain / CC0 first), Openverse with
licence filter, Pexels for modern photos, user-supplied files.
Queries that work: "{subject} portrait painting wikimedia commons",
"{place} engraving wikimedia commons", "{place} old map wikimedia",
"{subject} manuscript title page wikimedia". Prefer at least 1600px
on the long side. Unknown licence means do not use the picture.
CC-BY needs credit in the post description; say so on delivery.

## Generate what no archive has
For a diagram object, a clean prop, a texture — never a fake photo of
a real person or event. Prompt template in `scripts/assets.py`:
single subject, plain solid background, editorial collage style, flat
even light, no text, no watermark, clean edges, margin on all sides,
because it will be cut out onto a bold ground. Log generated assets
as generated, with the prompt, in `photo-sources.txt`.

## Draw the rest in code
Diagrams (graphs, bridges, routes, counters), dictated pages, word
strips and grounds are drawn by the engine. They are assets too and
fill the texture slot honestly.

## Cutouts
`scripts/cutout.py in.jpg out.png preview.jpg` removes the background
and adds a white paper edge. Inspect every preview on a bold colour:
reject ragged edges, missing limbs, leftover background blobs. Try
another picture rather than shipping a bad cutout.
