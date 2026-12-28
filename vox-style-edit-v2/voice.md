# Calm natural voice-over (v2 upgrade 1)

The voice is half the film. A fast, hyped, robotic read kills the
cutout style no matter how good the pictures are. Calm is built in
three places: script, prompt, measurement.

## 1. Write for a calm mouth
- One idea per line, 5–11 words. Short sentences land softly.
- Numbers as words: "seventeen oh seven", "eight hundred and sixty six".
- Concrete nouns, no hype words (unlock, seamless, revolutionary).
- Punctuation is pacing: commas are breaths, full stops are rests.
- End lines on a word that can land downward, not a cliffhanger squeak.
- Read it aloud in your head at coffee pace. If you run out of breath,
  the line is too long. Shorten words; never speed the voice.

## 2. Prompt and choose for calm
Free offline default: Kokoro `af_heart` at speed 0.88 (warm) or
`am_michael` at 0.94 (steady). Profiles live in `scripts/voice.py`.

ElevenLabs voice-design prompt:
"A calm documentary narrator in their thirties, warm and unhurried,
speaking to one curious friend. Natural breaths, gentle downward
endings, no announcer energy, no hype, no whisper. Clear diction,
slight smile, pauses that let ideas land."
Settings: model eleven_multilingual_v2, stability 0.62,
similarity_boost 0.75, style 0.12. High stability and low style are
what make it calm instead of acted. Paid: ask before generating.

Direction for any engine: "Read slowly and calmly, like explaining
something fascinating to a friend over coffee. Short pauses at
commas, longer at full stops. Never rush numbers. Land the last word
of each line softly."

Pronunciation respellings are for the TTS only (Euler -> Oyler,
Königsberg -> Koenigsberg, pi -> pie). On-screen text stays correct.
Add new respellings to the table in `scripts/voice.py` when a name
comes out wrong, and re-check with the word-timing transcript.

## 3. Measure every take
`scripts/voice.py audition "line"` renders both calm voices at three
speeds and prints words per minute for each. Calm band: 125–155 wpm.
Above 165 wpm the gate fails the line. Pick by the number plus your
ear, then generate one file per line and let the user hear the voice
before scenes are built. Gaps of about 0.24s between lines, film ends
about 1.5s after the last word.
