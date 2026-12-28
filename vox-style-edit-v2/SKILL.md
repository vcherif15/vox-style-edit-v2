---
name: vox-style-edit-v2
description: Turn a topic into a Vox-style cutout explainer video — layered real-picture cutouts on varied bold backgrounds, snap zooms, camera shutters, falling prints, word strips, coded sound, cuts timed to a calm natural voice. Use for Vox-style, cutout explainer, biography-in-60-seconds and reel requests.
---

# Vox Style Edit v2 — AI in doodles

Give it a topic, get a cutout video that never stands still.
Version 2 by Cherif Tas (AI in doodles). Same architecture as the
original vox-style-edit skill format — SKILL + style + reference +
engine + scripts + example — with three upgrades:

1. **Calm natural voice** (`voice.md`, `scripts/voice.py`): the script
   is written for a calm mouth, the voice is prompted and chosen for
   calm, and every take is measured in words per minute. No fast,
   hyped, robotic read.
2. **Research and generate assets** (`assets.md`, `scripts/assets.py`):
   every scene has a hero, a support and a texture slot. Research real
   pictures first, generate what no archive has, draw the rest. Scenes
   never starve on one picture.
3. **Background variety** (`backgrounds.md`, `engine/backgrounds.py`):
   twelve background families and ten palettes with a variety gate.
   No family repeats in adjacent scenes, no family+palette pair
   repeats in a film.

## Workflow

1. **Setup once.** Run `scripts/setup.sh` only with the user's yes.
   Needs Python, ffmpeg, Pillow, numpy, OpenCV, faster-whisper,
   Kokoro for the free offline voice, and OFL fonts in `engine/fonts/`.
   If a step needs an API key (ElevenLabs voice, Pexels photos), ask
   the user. Never invent a key.
2. **Ask three things, only if not already given:** format (tall
   1080×1920 for Reels/Shorts/TikTok, wide 1920×1080 for YouTube),
   voice (calm profile in `voice.md`, or the user records their own),
   music (user supplies a track they have rights to, or none; never
   fetch copyrighted music).
3. **Script.** One idea per line, 12–18 lines for about 60 seconds,
   strong opening hook, written for the ear: short sentences, concrete
   nouns, numbers as words, calm pacing built into the words
   (`voice.md`). Check every fact, date and number against a source.
   Show the script and get approval before any paid voice generation.
4. **Voice.** `scripts/voice.py audition` first, pick the calmest
   take by measured pace, then `generate` one file per line. Let the
   user hear it before building scenes. Shorten words to fit timing;
   never speed the voice up.
5. **Word timings.** `scripts/words.py` writes word start times.
   Every cut and every new element lands on a spoken word from this
   file, never guessed. Pictures start 0.02–0.05s before their word.
6. **Assets.** Write `scenes.json` with hero/support/texture per scene
   plus background family and palette. Run `scripts/assets.py brief`,
   research real pictures (Wikimedia public domain/CC0 first,
   Openverse, Pexels), generate only what research cannot find, draw
   diagrams and pages in code. Log every asset with source and licence
   in `photo-sources.txt`. Unknown licence means do not use it.
   Cut heroes out with `scripts/cutout.py`, inspect the preview, and
   reject ragged edges or leftover background.
7. **Backgrounds.** Assign each scene a family and palette by its beat
   (`backgrounds.md`). The gate enforces variety.
8. **Build scenes** in `reel.py` with `engine/vox.py` following
   `style.md` (look) and `reference.md` (API). `example/reel.py` is
   the model. Snap zoom or shutter on cuts, slow creep always, word
   strips wipe in, hero drifts, prints fall, one idea per scene.
9. **Preview.** Draft render at half size, 15fps. Contact sheet at
   every scene hold and transition. Fix overlapping text, cut-off
   subjects, empty frames and blank strip bars before the final.
10. **Sound.** Coded effects from `engine/sound.py`: toggle on cuts,
    shutter, snap, pops, paper, ticks, one thump for the big moment.
    Vary pitch and seed so no two sounds are identical. Music sits
    about 18dB under the voice and ducks further under speech.
11. **Gate.** `scripts/check.py reel/ film.mp4` must pass: background
    variety, asset quota and licences, strip copy rules, voice pace,
    resolution, duration, loudness. Prove the gate fails on a bad
    fixture before trusting its pass.
12. **Final render.** 1080×1920 or 1920×1080, 60fps, H.264 + AAC,
    about −14 to −16 LUFS, no clipping, text legible on a phone.
    Watch it end to end. Deliver the MP4 plus `photo-sources.txt`
    credits, and state duration, format and anything to credit.
    Do not publish anywhere unless asked.

## Anti-slop rules

- Real pictures and paintings carry scenes; type alone is not a scene.
- No numbered eyebrow labels, no comma-separated word lists on screen,
  no full stop at the end of on-screen text.
- One dominant ground per scene, changed on the cut to signal a new idea.
- If it feels like slides, add zooms and cuts, not more objects.
- Never a generated fake photo of a real person or event.
- Report failures plainly with the fallback. Never silently degrade.
