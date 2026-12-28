#!/usr/bin/env python3
"""Background variety system for vox-style-edit-v2.

Twelve background families, not one gradient reused forever.
Rule: never repeat a family in adjacent scenes, never repeat the same
family+palette pair in one film, and match the family to the idea
(blueprint for proof, rays for reveal, torn paper for history, ...).
See ../backgrounds.md for the full grammar.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

# name: (ground, edge, accent, strip_bg, strip_fg)
PALETTES = {
    'orange':  ((255,116,38),(162,42,18),(255,196,0),(10,23,56),(241,230,207)),
    'navy':    ((10,23,56),(4,10,34),(255,116,38),(255,196,0),(10,23,56)),
    'cream':   ((241,230,207),(214,196,160),(214,40,40),(10,23,56),(241,230,207)),
    'teal':    ((0,105,110),(0,54,66),(255,196,0),(241,230,207),(10,23,56)),
    'yellow':  ((255,196,0),(214,140,0),(214,40,40),(10,23,56),(241,230,207)),
    'sky':     ((126,200,227),(52,120,170),(255,116,38),(10,23,56),(241,230,207)),
    'red':     ((214,40,40),(120,16,24),(255,196,0),(241,230,207),(10,23,56)),
    'green':   ((88,160,90),(38,96,52),(255,196,0),(10,23,56),(241,230,207)),
    'violet':  ((86,58,160),(40,24,92),(255,140,180),(241,230,207),(40,24,92)),
    'ink':     ((38,38,48),(8,8,14),(255,116,38),(241,230,207),(10,23,56)),
}
FAMILIES = ['beam','rays','halftone','grid','stripes','rings',
            'blueprint','torn','waves','checker','confetti','stage']
# which families suit which beat
FAMILY_FOR = {
    'hook':'rays','person':'beam','place':'torn','proof':'blueprint',
    'number':'rings','list':'grid','reveal':'rays','danger':'stripes',
    'calm':'waves','history':'torn','data':'halftone','end':'stage',
    'play':'confetti','floor':'checker',
}

_cache = {}

def _gradient(W,H,c1,c2):
    yy,xx = np.mgrid[0:H,0:W].astype(np.float32)
    f = np.clip(xx/W*0.55 + yy/H*0.45, 0, 1)
    arr = np.zeros((H,W,3), np.uint8)
    for i in range(3):
        arr[:,:,i] = (c1[i]*(1-f) + c2[i]*f).astype(np.uint8)
    return Image.fromarray(arr).convert('RGBA')

def _vignette(img, strength=0.55):
    W,H = img.size
    vig = Image.new('L',(W,H),0); vd = ImageDraw.Draw(vig)
    vd.ellipse([-W*0.35,-H*0.22,W*1.35,H*1.22], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(180))
    dark = Image.new('RGBA',(W,H),(0,0,0,120))
    dark.putalpha(ImageOps.invert(vig).point(lambda v:int(v*strength)))
    img.alpha_composite(dark)
    return img

def _overlay(W,H):
    ov = Image.new('RGBA',(W,H),(0,0,0,0))
    return ov, ImageDraw.Draw(ov)

def background(family, palette, W=1080, H=1920, t=0.0, seed=7):
    """Return an RGBA ground. Animated families use t (quantized, cached)."""
    if family not in FAMILIES:
        raise ValueError(f'unknown background family {family!r}; choose from {FAMILIES}')
    ground, edge, accent, _, _ = PALETTES[palette]
    tq = round(t*8)/8 if family in ('rays','waves','confetti') else 0.0
    key = (family, palette, W, H, tq, seed)
    if key in _cache:
        return _cache[key].copy()
    img = _gradient(W,H,ground,edge)
    ov, d = _overlay(W,H)
    cx, cy = W//2, int(H*0.52)

    if family == 'beam':
        d.polygon([(W*0.55,-50),(W*1.05,-50),(W*0.45,H+50),(W*0.02,H+50)],
                  fill=(255,236,190,30))
        for gy in range(60,H,72):
            for gx in range(60,W,72):
                d.ellipse([gx-4,gy-4,gx+4,gy+4], fill=(255,255,255,24))
    elif family == 'rays':
        r = int(math.hypot(W,H)*0.62); rot = tq*0.05
        for i in range(24):
            if i % 2: continue
            a1 = rot + i/24*2*math.pi; a2 = rot + (i+1)/24*2*math.pi
            d.polygon([(cx,cy),(cx+r*math.cos(a1),cy+r*math.sin(a1)),
                       (cx+r*math.cos(a2),cy+r*math.sin(a2))], fill=accent+(56,))
        d.ellipse([cx-430,cy-430,cx+430,cy+430], fill=(241,230,207,235))
    elif family == 'halftone':
        for gy in range(50,H,64):
            for gx in range(50,W,64):
                dist = math.hypot(gx-W*0.85, gy-H*0.15) / math.hypot(W,H)
                r = 3 + 17*(1-dist)
                d.ellipse([gx-r,gy-r,gx+r,gy+r], fill=(255,255,255,44))
    elif family == 'grid':
        for gx in range(0,W,90):
            d.line([(gx,0),(gx,H)], fill=(255,255,255,52), width=3)
        for gy in range(0,H,90):
            d.line([(0,gy),(W,gy)], fill=(255,255,255,52), width=3)
        d.line([(0,cy),(W,cy)], fill=accent+(170,), width=6)
    elif family == 'stripes':
        for i in range(-8,26):
            x = i*120
            if i % 2 == 0:
                d.polygon([(x,H),(x+520,0),(x+640,0),(x+120,H)], fill=(0,0,0,42))
    elif family == 'rings':
        for r in range(180,1500,150):
            d.ellipse([cx-r,cy-r,cx+r,cy+r], outline=accent+(92,), width=26)
        d.ellipse([cx-430,cy-430,cx+430,cy+430], fill=(241,230,207,228))
    elif family == 'blueprint':
        for gx in range(0,W,60):
            d.line([(gx,0),(gx,H)], fill=(255,255,255,34), width=2)
        for gy in range(0,H,60):
            d.line([(0,gy),(W,gy)], fill=(255,255,255,34), width=2)
        for (x,y,r) in [(cx,cy,470),(cx,cy,300),(180,300,120),(900,1620,150)]:
            d.ellipse([x-r,y-r,x+r,y+r], outline=(255,255,255,110), width=4)
        for (x,y) in [(140,140),(940,140),(140,1780),(940,1780)]:
            d.line([(x-34,y),(x+34,y)], fill=accent+(220,), width=7)
            d.line([(x,y-34),(x,y+34)], fill=accent+(220,), width=7)
    elif family == 'torn':
        rng = random.Random(seed)
        bands = [(0,0.34,ground),(0.34,0.62,edge),(0.62,1.0,ground)]
        for y0f,y1f,col in bands:
            y0,y1 = int(H*y0f), int(H*y1f)
            pts = [(0,y0)] + [(x, y0+rng.randint(-16,16)) for x in range(0,W+90,90)] + \
                  [(W,y1),(0,y1)]
            d.polygon(pts, fill=col+(255,))
            edge_pts = [(x, y0+rng.randint(-16,16)) for x in range(0,W+90,90)]
            d.line(edge_pts, fill=(250,246,235,255), width=10)
        for gy in range(60,H,72):
            for gx in range(60,W,72):
                d.ellipse([gx-3,gy-3,gx+3,gy+3], fill=(0,0,0,26))
    elif family == 'waves':
        for layer in range(5):
            base_y = H*0.58 + layer*150
            pts = [(x, base_y + math.sin(x/210 + tq*1.4 + layer*1.1)*44)
                   for x in range(-40,W+60,40)]
            d.polygon(pts+[(W+40,H),(-40,H)], fill=accent+(36+layer*26,))
    elif family == 'checker':
        horizon = int(H*0.62); rows = 9
        for row in range(rows):
            y0 = horizon + int((H-horizon)*(row/rows)**1.7)
            y1 = horizon + int((H-horizon)*((row+1)/rows)**1.7)
            cols = 8
            for col in range(cols):
                if (row+col) % 2: continue
                # widen toward viewer
                spread = 1 + row*0.16
                x0 = cx + (col/cols-0.5)*W*spread
                x1 = cx + ((col+1)/cols-0.5)*W*spread
                d.polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)], fill=(0,0,0,58))
        d.line([(0,horizon),(W,horizon)], fill=accent+(200,), width=8)
    elif family == 'confetti':
        rng = random.Random(seed)
        for _ in range(90):
            x,y = rng.randrange(W), rng.randrange(H)
            s = rng.randint(12,44); kind = rng.randrange(3)
            col = [accent,(241,230,207),(255,255,255)][rng.randrange(3)] + (110,)
            if kind == 0:
                d.ellipse([x-s,y-s,x+s,y+s], fill=col)
            elif kind == 1:
                d.rectangle([x-s,y-8,x+s,y+8], fill=col)
            else:
                d.polygon([(x,y-s),(x+s,y+s),(x-s,y+s)], fill=col)
    elif family == 'stage':
        r = 620
        d.ellipse([cx-r,cy-r-160,cx+r,cy+r-160], fill=(255,236,190,52))
        d.ellipse([cx-430,cy-590,cx+430,cy+270], fill=(241,230,207,225))
        d.rectangle([0,int(H*0.80),W,H], fill=(0,0,0,90))
        d.line([(0,int(H*0.80)),(W,int(H*0.80))], fill=accent+(220,), width=8)

    img.alpha_composite(ov)
    img = _vignette(img, 0.5 if family != 'stage' else 0.75)
    if len(_cache) > 240:
        _cache.clear()
    _cache[key] = img
    return img.copy()

def plan_variety(scenes):
    """scenes: list of (family, palette). Return list of variety violations."""
    problems = []
    seen = set()
    for i,(fam,pal) in enumerate(scenes):
        if fam not in FAMILIES:
            problems.append(f'scene {i+1}: unknown family {fam}')
        if pal not in PALETTES:
            problems.append(f'scene {i+1}: unknown palette {pal}')
        if i and scenes[i-1][0] == fam:
            problems.append(f'scene {i+1}: family {fam} repeats previous scene')
        if (fam,pal) in seen:
            problems.append(f'scene {i+1}: {fam}+{pal} already used in this film')
        seen.add((fam,pal))
    fams = {f for f,_ in scenes}
    if len(scenes) >= 8 and len(fams) < 5:
        problems.append(f'only {len(fams)} background families in {len(scenes)} scenes; use at least 5')
    return problems
