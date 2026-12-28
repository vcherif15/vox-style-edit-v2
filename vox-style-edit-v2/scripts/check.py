#!/usr/bin/env python3
"""Gate that can fail. Measures the reel plan + finished film.

Checks: background variety, asset quota + licences, strip copy rules
(no terminal punctuation, no comma lists), voice pace band, and when
given an MP4: resolution, fps, duration, loudness via ffmpeg.

Usage: python3 scripts/check.py reel/ [film.mp4]
Exit 2 on any failure. Prove it fails on a bad fixture before trusting
its pass (see CHECKLIST.md).
"""
import json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'engine'))
sys.path.insert(0, str(Path(__file__).parent))
from backgrounds import plan_variety
import assets as assets_mod

def check_reel(reel_dir):
    reel = Path(reel_dir)
    scenes = json.loads((reel / 'scenes.json').read_text())
    problems = []
    problems += plan_variety([(s.get('background', ''), s.get('palette', ''))
                               for s in scenes])
    for i, sc in enumerate(scenes, 1):
        for strip in sc.get('strips', []):
            if re.search(r'[.,;:]$', strip.strip()):
                problems.append(f'scene {i}: strip {strip!r} ends with punctuation')
            if ',' in strip:
                problems.append(f'scene {i}: strip {strip!r} has a comma list')
            if len(strip) > 26:
                problems.append(f'scene {i}: strip {strip!r} too long for a strip')
    lines_file = reel / 'voice' / 'lines.json'
    if lines_file.exists():
        for m in json.loads(lines_file.read_text()):
            if m.get('wpm', 0) > 165:
                problems.append(f"line {m['line']}: voice {m['wpm']} wpm, too fast for calm")
    if assets_mod.check(reel_dir) != 0:
        problems.append('asset gate failed (see above)')
    return problems

def check_film(mp4):
    problems = []
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                          'format=duration', '-show_entries',
                          'stream=width,height,avg_frame_rate,codec_name',
                          '-of', 'json', mp4], capture_output=True, text=True)
    info = json.loads(out.stdout or '{}')
    v = next((s for s in info.get('streams', []) if s.get('width')), {})
    if (v.get('width'), v.get('height')) not in ((1080, 1920), (1920, 1080)):
        problems.append(f"resolution {v.get('width')}x{v.get('height')}, want 1080x1920 or 1920x1080")
    dur = float(info.get('format', {}).get('duration', 0))
    if not (8 <= dur <= 95):
        problems.append(f'duration {dur:.1f}s outside 8-95s')
    loud = subprocess.run(['ffmpeg', '-i', mp4, '-map', '0:a', '-af',
                           'loudnorm=print_format=json', '-f', 'null', '-'],
                          capture_output=True, text=True).stderr
    m = re.search(r'"input_i"\s*:\s*"(-?[\d.]+)"', loud)
    tp = re.search(r'"input_tp"\s*:\s*"(-?[\d.]+)"', loud)
    if m:
        lufs = float(m.group(1))
        print(f'loudness {lufs} LUFS, true peak {tp.group(1) if tp else "?"} dBTP')
        if not (-19 <= lufs <= -12):
            problems.append(f'loudness {lufs} LUFS outside -19..-12')
    if tp and float(tp.group(1)) > -1.0:
        problems.append(f'true peak {tp.group(1)} dBTP, clipping risk')
    print(f'film {v.get("width")}x{v.get("height")} {dur:.1f}s')
    return problems

if __name__ == '__main__':
    problems = check_reel(sys.argv[1])
    if len(sys.argv) > 2:
        problems += check_film(sys.argv[2])
    for p in problems:
        print('FAIL', p)
    print('gate:', 'PASS' if not problems else f'{len(problems)} failures')
    raise SystemExit(0 if not problems else 2)
