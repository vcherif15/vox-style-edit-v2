# Vox style edits v2, by AI in doodles

A free skill for Claude and other agents: give it a topic, get a Vox
style cutout video with snap zooms, camera shutters and sound, cut to
a calm natural voice.

Real photos and old paintings, cut out on bold colour. Falling prints,
word strips, diagrams that draw themselves, a counter that ticks.

## What is new in v2

Version 2 by Cherif Tas (AI in doodles) keeps the architecture of the
original vox-style-edit skill format — SKILL, style, reference, engine,
scripts, example — and upgrades three things:

1. **Calm natural voice-over.** The script is written for a calm
   mouth, the voice is prompted and chosen for calm (Kokoro free and
   offline, or ElevenLabs with calm settings), and every take is
   measured in words per minute. No fast, hyped, robotic read.
2. **Research and generate assets.** Every scene has a hero, a support
   and a texture slot. Research real pictures first (Wikimedia public
   domain and CC0 first), generate what no archive has, draw diagrams
   in code. A quota gate keeps scenes rich and licences logged.
3. **Background variety.** Twelve background families and ten palettes,
   matched to the beat of each scene, with a gate that rejects repeats.
   No single gradient stretched over sixty seconds.

## See what it makes

The example reel in `vox-style-edit-v2/example/` renders anywhere, no
external assets: seven bridges, one walk, graph theory in 12 seconds.
The first full film made with this workflow was "Who is Euler" —
60 seconds, vertical, portrait cutout, bridges becoming a graph, an
866 counter, and a voice that never rushes.

## Set it up once

You need Python, ffmpeg, and the packages in
`vox-style-edit-v2/scripts/setup.sh`. Ask your agent to install the
skill into its skills folder and run setup with your permission:

```
Install the vox-style-edit-v2 skill from
https://github.com/vcherif15/vox-style-edit-v2 into my skills folder,
then run its setup script and tell me what my computer still needs.
```

## Make your first video

```
Make a Vox style edit about why the sea is salty. 30 seconds, tall.
Calm voice. Research the pictures, generate what is missing.
```

The agent stops for your yes on the script and on the voice, asks
before downloading pictures or spending on a paid voice, and delivers
the MP4 with a photo-sources credit file.

## Questions people ask

**Where do the pictures come from?** Wikimedia Commons and Openverse,
public domain and CC0 first, every source and licence logged.
Generated assets fill gaps no archive has, never fake photos of real
people.

**Is a voice included?** A calm free offline voice (Kokoro) is the
default. ElevenLabs is supported with calm settings if you bring a
key. Or record your own and the agent cuts to your words.

**Is music included?** No. Bring a track you have rights to and the
agent mixes it under the voice.

**Tall or wide?** Both. 1080×1920 or 1920×1080, 60 frames a second.

Free to use, change and share under the MIT License. Fonts keep their
own free licences. "Vox style" describes the look; this is not made
by Vox. Made by AI in doodles.
