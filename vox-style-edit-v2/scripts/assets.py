#!/usr/bin/env python3
"""Asset pipeline v2: research AND generate, so scenes are rich.

v1 researched photos only, so scenes starved. v2 gives every scene an
asset brief with three slots and fills each slot by research first,
generation second, drawing third:

  hero     the subject cutout (person, object, building) — researched
  support  a second real picture or print (place, document, map)
  texture  generated or drawn layer (diagram, pattern, prop, page)

Quota: at least 2 filled slots per scene, at least 1 researched real
picture per scene, every asset logged with source + licence.
Generated assets are for things no archive has (a diagram object, a
prop, a clean cutout) — never a fake photo of a real person or event.

Usage:
  python3 scripts/assets.py brief reel/scenes.json   # print the brief
  python3 scripts/assets.py check reel/              # quota + licence gate
"""
import json, sys
from pathlib import Path

SEARCH_ORDER = [
    'Wikimedia Commons (public domain / CC0 first)',
    'Openverse (filter licence: pdm, cc0, by)',
    'Pexels (optional, extra modern photos)',
    'user-supplied files',
]
GENERATE_PROMPT = (
    "Single subject on a plain solid background, editorial collage style, "
    "flat even light, no text, no watermark, no people unless the subject "
    "is an object or place. Subject: {subject}. The image will be cut out "
    "and placed on a bold colour ground, so keep clean edges and leave "
    "margin on all sides.")
RESEARCH_QUERIES = [
    '{subject} portrait painting wikimedia commons',
    '{subject} engraving wikimedia commons',
    '{place} old map wikimedia commons',
    '{place} 18th century view wikimedia commons',
    '{subject} manuscript title page wikimedia commons',
]

def brief(scenes):
    for i, sc in enumerate(scenes, 1):
        print(f"Scene {i}: {sc.get('idea','')}")
        for slot in ('hero', 'support', 'texture'):
            want = sc.get(slot, '')
            print(f"  {slot:8s} {want or 'MISSING — fill this slot'}")
        subject = sc.get('hero', 'the subject')
        print('  research:', ' | '.join(q.format(subject=subject, place=sc.get('place', subject))
                                        for q in RESEARCH_QUERIES[:3]))
        print('  generate if research fails:', GENERATE_PROMPT.format(subject=subject)[:110], '...')

def check(reel_dir):
    reel = Path(reel_dir)
    scenes = json.loads((reel / 'scenes.json').read_text())
    sources = (reel / 'photo-sources.txt').read_text() if (reel / 'photo-sources.txt').exists() else ''
    problems = []
    for i, sc in enumerate(scenes, 1):
        filled = [s for s in ('hero', 'support', 'texture') if sc.get(s)]
        if len(filled) < 2:
            problems.append(f'scene {i}: only {len(filled)} asset slots filled, need at least 2')
        if not sc.get('hero'):
            problems.append(f'scene {i}: no hero asset')
        for slot in filled:
            name = Path(sc[slot]).name
            # match exact filename, or descriptive drawn/generated assets
            # by significant-word overlap with the sources log
            words = [w for w in name.lower().replace('-', ' ').split()
                     if len(w) > 3 and w not in ('drawn', 'generated', 'strip')]
            logged = name in sources or (
                words and sum(w in sources.lower() for w in words) >= max(1, len(words)//2))
            if not logged:
                problems.append(f'scene {i} {slot}: {name} not in photo-sources.txt (source + licence required)')
    if 'licence' not in sources.lower() and 'license' not in sources.lower() \
       and 'public domain' not in sources.lower() and 'cc0' not in sources.lower() \
       and 'generated' not in sources.lower():
        problems.append('photo-sources.txt names no licence at all')
    for p in problems:
        print('FAIL', p)
    print('assets gate:', 'PASS' if not problems else f'{len(problems)} problems')
    return 0 if not problems else 2

if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'brief':
        brief(json.loads(Path(sys.argv[2]).read_text()))
    elif len(sys.argv) >= 3 and sys.argv[1] == 'check':
        raise SystemExit(check(sys.argv[2]))
    else:
        print(__doc__)
