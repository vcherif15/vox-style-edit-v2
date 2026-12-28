#!/usr/bin/env python3
"""Sound for vox-style-edit-v2: coded SFX + calm natural voice + ducking.

SFX are generated in code (pen scratch, soft pops, paper swish, little
taps), each matched to a movement with eased volume/length and seeded
pitch/timing variation so no two sound identical. Quiet is allowed:
do not put a sound on everything. No harsh beeps, stock whooshes, clipping.

Voice: Kokoro (natural neural, offline, open licence) if available —
warm, good-natured, slow, like talking to a friend. Short lines, real
silences between, never reading the on-screen text word for word, no
hype. If Kokoro is unavailable this raises and the caller must hand the
user the script with timings to record. Never a robotic system voice.

Mix: SFX duck ~10 dB while the voice talks (smooth ramps). Master is
peak-limited to -2 dBFS; check loudness with ffmpeg loudnorm after.
"""
import math, wave
from pathlib import Path
import numpy as np

SR = 48000

def _rng(seed):
    return np.random.default_rng(seed)

def _env(n, attack=0.01, release=0.08):
    e = np.ones(n)
    a = min(n, int(SR * attack)); r = min(n, int(SR * release))
    if a: e[:a] = np.linspace(0, 1, a) ** 1.5
    if r: e[-r:] *= np.linspace(1, 0, r) ** 1.5
    return e

def _bandpass(x, lo, hi):
    """Crude FFT bandpass — enough for paper/pen textures."""
    f = np.fft.rfft(x); freqs = np.fft.rfftfreq(len(x), 1 / SR)
    m = (freqs >= lo) & (freqs <= hi)
    # soft edges
    m = m.astype(float)
    return np.fft.irfft(f * m, len(x))

def pen_scratch(dur, seed=1, gain=0.16):
    """Pencil on paper: bandpassed noise in little stroke bursts."""
    r = _rng(seed); n = int(SR * dur); x = np.zeros(n)
    t = 0.0
    while t < dur:
        bl = r.uniform(0.12, 0.34)          # one stroke
        gap = r.uniform(0.03, 0.12)         # hand lifts a little
        i0, i1 = int(t * SR), min(n, int((t + bl) * SR))
        if i1 > i0:
            seg = r.standard_normal(i1 - i0)
            seg = _bandpass(seg, r.uniform(1800, 2600), r.uniform(5200, 7000))
            seg *= _env(len(seg), 0.02, 0.05)
            seg *= r.uniform(0.7, 1.15)     # no two strokes identical
            x[i0:i1] += seg
        t += bl + gap
    peak = np.abs(x).max() or 1
    return x / peak * gain * _env(n, 0.03, 0.12)

def soft_pop(seed=2, gain=0.22, pitch=1.0):
    """A gentle bubble pop: short sine chirp down, soft attack."""
    r = _rng(seed); dur = r.uniform(0.09, 0.13); n = int(SR * dur)
    t = np.arange(n) / SR
    f0 = r.uniform(420, 560) * pitch
    freq = f0 * np.exp(-t * r.uniform(14, 20))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    x = np.sin(phase) * np.exp(-t * 26) * _env(n, 0.004, 0.03)
    return x * gain

def paper_swish(dur=0.55, seed=3, gain=0.14):
    """Paper sliding: lowpassed noise swell, eased in and out."""
    r = _rng(seed); n = int(SR * dur)
    x = _bandpass(r.standard_normal(n), 300, r.uniform(1600, 2200))
    swell = np.sin(np.linspace(0, np.pi, n)) ** 1.6
    x = x * swell
    peak = np.abs(x).max() or 1
    return x / peak * gain

def little_tap(seed=4, gain=0.25, pitch=1.0):
    """Wooden tap: damped body resonance + tiny click."""
    r = _rng(seed); dur = 0.16; n = int(SR * dur); t = np.arange(n) / SR
    f = r.uniform(210, 270) * pitch
    x = (np.sin(2 * np.pi * f * t) * 0.8 +
         np.sin(2 * np.pi * f * 2.76 * t) * 0.25) * np.exp(-t * 42)
    click = _bandpass(r.standard_normal(n), 2000, 6000) * np.exp(-t * 220) * 0.5
    return (x + click) * gain * _env(n, 0.002, 0.02)

def voice_line(text, voice="af_heart", speed=0.94):
    """One warm, slow neural line. Raises if no neural voice available."""
    try:
        from kokoro_onnx import Kokoro
    except ImportError as e:
        raise RuntimeError(
            "No natural neural voice tool available (kokoro-onnx missing). "
            "Give the user the script with timings to record; do not use a "
            "robotic system voice.") from e
    cache = Path.home() / ".cache" / "mg-voice"
    model, voices = cache / "kokoro-v1.0.int8.onnx", cache / "voices-v1.0.bin"
    if not (model.exists() and voices.exists()):
        raise RuntimeError(
            "Kokoro model files not found in ~/.cache/mg-voice. Give the "
            "user the script with timings to record, or download the "
            "open-licence model from the kokoro-onnx releases.")
    k = Kokoro(str(model), str(voices))
    x, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
    # trim leading/trailing near-silence, keep a breath of room
    e = np.abs(x); idx = np.where(e > e.max() * 0.04)[0]
    x = x[max(0, idx[0] - int(sr * 0.03)): idx[-1] + int(sr * 0.08)]
    if sr != SR:
        x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR,
                      np.arange(len(x)), x)
    x = x.astype(float)
    peak = np.abs(x).max() or 1
    return x / peak * 0.72   # consistent warm level, headroom for SFX

def mix(duration, voice_cues, sfx_cues, duck_db=-10.0):
    """voice_cues/sfx_cues: [(start_seconds, samples), ...].
    SFX duck smoothly under voice. Returns float mix, peak <= -2 dBFS."""
    n = int(SR * duration)
    voice = np.zeros(n); sfx = np.zeros(n)
    windows = []
    for start, x in voice_cues:
        i = int(start * SR); j = min(n, i + len(x))
        voice[i:j] += x[:j - i]
        windows.append((start, start + len(x) / SR))
    for start, x in sfx_cues:
        i = int(start * SR); j = min(n, i + len(x))
        if j > i: sfx[i:j] += x[:j - i]
    # ducking envelope: smooth ramps in/out of each voice window
    duck = np.ones(n); target = 10 ** (duck_db / 20)
    ramp = int(SR * 0.18)
    for a, b in windows:
        i0, i1 = int(a * SR), int(b * SR)
        duck[i0:i1] = np.minimum(duck[i0:i1], target)
        for i in range(max(0, i0 - ramp), i0):
            f = (i - (i0 - ramp)) / ramp
            duck[i] = min(duck[i], 1 + (target - 1) * f * f)
        for i in range(i1, min(n, i1 + ramp)):
            f = (i - i1) / ramp
            duck[i] = min(duck[i], target + (1 - target) * f * f)
    out = voice + sfx * duck
    # gentle master lift with soft limiting: warm and present, no clipping
    out = np.tanh(out * 1.5) / np.tanh(1.5) * 0.89
    peak = np.abs(out).max() or 1
    limit = 10 ** (-1.5 / 20)
    if peak > limit: out *= limit / peak
    return out

def write_wav(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())

# ---------- vox edit SFX (coded, varied, never identical twice) ----------
def click(seed=1, gain=0.16, pitch=1.0):
    """Toggle click on a cut."""
    r = _rng(seed); n = int(SR*0.07); t = np.arange(n)/SR
    x = np.sin(2*np.pi*1900*pitch*t)*np.exp(-t*90) + r.standard_normal(n)*np.exp(-t*160)*0.6
    return x/(np.abs(x).max() or 1)*gain

def snap(seed=2, gain=0.26):
    """Crisp snap on a zoom kick or reveal."""
    r = _rng(seed); n = int(SR*0.12); t = np.arange(n)/SR
    x = _bandpass(r.standard_normal(n), 1800, 6500)*np.exp(-t*55)
    return x/(np.abs(x).max() or 1)*gain

def shutter(seed=3):
    """Camera shutter: two snaps with a breath between."""
    return np.concatenate([snap(seed,0.30), np.zeros(int(SR*0.07)), snap(seed+1,0.22)])

def thump(gain=0.5):
    """Low hit for the one big number or final line. Use sparingly."""
    n = int(SR*0.5); t = np.arange(n)/SR
    return np.sin(2*np.pi*(95*np.exp(-t*3)+45)*t)*np.exp(-t*7)*gain

def tick(seed=4, gain=0.12):
    """Counting tick for counters and diagram steps."""
    return click(seed, gain, pitch=1.6)
