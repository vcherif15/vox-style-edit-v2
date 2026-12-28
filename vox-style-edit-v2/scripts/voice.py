#!/usr/bin/env python3
"""Calm natural voice-over: prompting, generation, measurement.

The v1 failure mode was a fast, hyped, robotic read. v2 fixes it in
three places: the script is written for a calm mouth, the voice is
prompted/chosen for calm, and every take is measured (words per minute)
so "calm" is a number, not a hope. See ../voice.md.

Usage:
  python3 scripts/voice.py audition "One calm line to test."
  python3 scripts/voice.py generate reel/script.txt reel/voice
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'engine'))
import sound  # noqa

# Calm profiles. Kokoro is free/offline; ElevenLabs is paid (ask first).
PROFILES = {
    'kokoro-calm-f': dict(engine='kokoro', voice='af_heart', speed=0.88,
                          note='warm, unhurried, friendly; default'),
    'kokoro-calm-m': dict(engine='kokoro', voice='am_michael', speed=0.94,
                          note='steady male explainer, no announcer push'),
    'elevenlabs-calm': dict(engine='elevenlabs', model='eleven_multilingual_v2',
                            stability=0.62, similarity_boost=0.75, style=0.12,
                            note='high stability + low style = calm, not acted'),
}
CALM_WPM = (125, 155)          # measured target band
ELEVENLABS_VOICE_PROMPT = (
    "A calm documentary narrator in their thirties, warm and unhurried, "
    "speaking to one curious friend. Natural breaths, gentle downward "
    "endings, no announcer energy, no hype, no whisper. Clear diction, "
    "slight smile, pauses that let ideas land.")
TTS_DIRECTION = (
    "Read slowly and calmly, like explaining something fascinating to a "
    "friend over coffee. Short pauses at commas, longer at full stops. "
    "Never rush numbers. Land the last word of each line softly.")

def respell(text):
    """Pronunciation respellings for TTS only; on-screen text stays correct."""
    table = {'Euler': 'Oyler', 'Königsberg': 'Koenigsberg', 'pi': 'pie'}
    out = text
    for k, v in table.items():
        out = out.replace(k, v)
    return out

def measure(samples, text):
    dur = len(samples) / sound.SR
    words = len(text.split())
    return dict(seconds=round(dur, 2), words=words,
                wpm=round(words / dur * 60) if dur else 0)

def calm_verdict(m):
    lo, hi = CALM_WPM
    if m['wpm'] > hi:
        return f"TOO FAST {m['wpm']} wpm: shorten the line, never speed the voice"
    if m['wpm'] < lo:
        return f"slow {m['wpm']} wpm: fine for one beat, check it does not drag"
    return f"calm {m['wpm']} wpm"

def audition(line):
    print('Voice prompt (ElevenLabs voice design):\n ', ELEVENLABS_VOICE_PROMPT)
    print('Direction:\n ', TTS_DIRECTION)
    for name in ('kokoro-calm-f', 'kokoro-calm-m'):
        p = PROFILES[name]
        for speed in (0.90, 0.94, 0.98):
            x = sound.voice_line(respell(line), voice=p['voice'], speed=speed)
            m = measure(x, line)
            out = Path(f'audition-{p["voice"]}-{speed}.wav')
            sound.write_wav(out, x)
            print(f"{name} speed {speed}: {m} {calm_verdict(m)} -> {out}")

def generate(script_path, out_dir, profile='kokoro-calm-f'):
    p = PROFILES[profile]
    if p['engine'] != 'kokoro':
        raise SystemExit('ElevenLabs generation needs the user API key and '
                         'approval first; see voice.md. Never invent a key.')
    lines = [l.strip() for l in Path(script_path).read_text().splitlines() if l.strip()]
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    meta, t = [], 0.35
    for i, line in enumerate(lines, 1):
        x = sound.voice_line(respell(line), voice=p['voice'], speed=p['speed'])
        sound.write_wav(out_dir / f'line{i:02d}.wav', x)
        m = measure(x, line)
        meta.append(dict(line=i, text=line, start=round(t, 3), **m))
        print(i, m, calm_verdict(m), line)
        t += m['seconds'] + 0.24
    (out_dir / 'lines.json').write_text(json.dumps(meta, indent=1))
    print(f"voice ends {t-0.24:.2f}s; film END = last word + 1.5s hold")
    return meta

if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'audition':
        audition(sys.argv[2])
    elif len(sys.argv) >= 4 and sys.argv[1] == 'generate':
        generate(sys.argv[2], sys.argv[3],
                 sys.argv[4] if len(sys.argv) > 4 else 'kokoro-calm-f')
    else:
        print(__doc__)
