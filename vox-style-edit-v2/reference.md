# Reference

Canvas 1080×1920 tall or 1920×1080 wide. Times in seconds.
`engine/vox.py` helpers:

- background(family, palette, t): varied ground, see backgrounds.md
- draw_strip(img, text, x, y, fs, bg, fg, wipe, rot): strip wipes in
- big_text(img, text, x, y, fs, color, serif, alpha, rot)
- paste_c(img, sprite, x, y, scale, rot, alpha, shadow): centred paste
- print_sprite(img, w): white-bordered falling print
- page_sprite(seed): handwritten page for dictation/documents
- hand_circle(img, cx, cy, r, color, prog): self-drawing circle
- rays(cx, cy, r, color, rot), circle_bg(img, cx, cy, r, color)
- pop_scale(t, d): arrival overshoot; seg(t,a,b), out_cubic, io, lerp, cl
- camera(img, t, fz, k, px, py): snap zoom settle + creep
- shutter_overlay(frame, t), flash(frame, gt, t), specks(frame, gt)
- render(render_frame, duration, out, mode): draft 540×960/15fps,
  full 1080×1920/60fps H.264
- contact_sheet(render_frame, times, out): inspect before final

`engine/sound.py`: voice_line(text, voice, speed) calm Kokoro,
soft_pop, paper_swish, little_tap, pen_scratch, click, snap, shutter,
thump, tick, mix(duration, voice_cues, sfx_cues) with ducking,
write_wav. Sounds are coded and seeded; vary seed and pitch.

Scripts: voice.py (audition/generate calm voice), words.py (word
timings), assets.py (brief/check asset quota), cutout.py (paper-edge
cutout + preview), check.py (gate), setup.sh (deps, ask first).

Reel folder: script.txt, scenes.json (idea, background, palette,
hero, support, texture, strips per scene), voice/lines.json,
words.json, photo-sources.txt, reel.py, film MP4.
