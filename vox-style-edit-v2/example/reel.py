#!/usr/bin/env python3
"""Example reel: seven bridges in 12 seconds. No external assets,
so it renders anywhere. Real films replace the drawn hero with a
researched cutout (see ../assets.md).
Run: python3 example/reel.py stills | draft | full
"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'engine'))
import vox
from vox import (background, draw_strip, big_text, paste_c, page_sprite,
                 hand_circle, camera, shutter_overlay, specks,
                 NAVY, CREAM, ORANGE, YELLOW, RED, SKY)
from PIL import ImageDraw

END = 12.0
# (start, family, palette) — variety: no adjacent repeat, no pair repeat
SCENES = [(0.0,'rays','orange'), (3.0,'torn','cream'),
          (6.0,'blueprint','navy'), (9.0,'stage','ink')]

def bridges(img, prog):
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle([-60,880,1140,1400], radius=140, fill=SKY+(255,))
    for (cx,cy,rx,ry) in [(315,1140,205,165),(765,1140,195,155)]:
        d.ellipse([cx-rx,cy-ry,cx+rx,cy+ry], fill=(88,160,90,255), outline=NAVY+(255,), width=8)
    d.rectangle([-60,760,1140,925], fill=(88,160,90,255))
    d.rectangle([-60,1355,1140,1520], fill=(88,160,90,255))
    spans = [(235,880,265,1035),(405,880,390,1035),(765,880,765,1030),
             (510,1135,578,1155),(235,1245,265,1420),(405,1245,390,1420),(765,1250,765,1420)]
    for i,(x1,y1,x2,y2) in enumerate(spans):
        p = vox.cl(prog*7-i)
        if p <= 0: continue
        ex,ey = vox.lerp(x1,x2,p), vox.lerp(y1,y2,p)
        d.line([(x1,y1),(ex,ey)], fill=(120,72,40,255), width=36)
        d.line([(x1,y1),(ex,ey)], fill=CREAM+(255,), width=7)

def render_frame(gt):
    i = max(j for j,(s,_,_) in enumerate(SCENES) if s <= gt)
    start, fam, pal = SCENES[i]
    t = gt - start
    img = background(fam, pal, t=gt)
    if i == 0:
        big_text(img, '7', 540, 900, 520, NAVY, serif=True)
        draw_strip(img, 'SEVEN BRIDGES', 540, 380, 120, NAVY, CREAM,
                   wipe=vox.seg(t,0.2,0.8), rot=-2)
        draw_strip(img, 'ONE WALK', 540, 1480, 120, CREAM, NAVY,
                   wipe=vox.seg(t,1.4,2.0), rot=1.5)
    elif i == 1:
        bridges(img, vox.seg(t,0.1,2.4))
        draw_strip(img, 'KÖNIGSBERG', 540, 440, 110, NAVY, CREAM,
                   wipe=vox.seg(t,0.3,0.9), rot=-2)
    elif i == 2:
        # graph: four dots, seven lines, degrees all odd
        nodes = [(300,760),(780,760),(540,1080),(540,1420)]
        edges = [(0,2),(0,2),(1,2),(1,2),(2,3),(0,3),(1,3)]
        d = ImageDraw.Draw(img, 'RGBA')
        for j,(a,b) in enumerate(edges):
            p = vox.cl(vox.seg(t,0.1,1.4)*7-j)
            if p <= 0: continue
            (x1,y1),(x2,y2) = nodes[a], nodes[b]
            off = [-70,70,-70,70,0,-130,130][j]
            mx,my = (x1+x2)/2+off, (y1+y2)/2
            pts = [((1-tt)**2*x1+2*(1-tt)*tt*mx+tt**2*x2,
                    (1-tt)**2*y1+2*(1-tt)*tt*my+tt**2*y2)
                   for tt in [k/30*p for k in range(31)]]
            d.line(pts, fill=CREAM+(255,), width=10, joint='curve')
        for (x,y),deg in zip(nodes,[3,3,5,3]):
            d.ellipse([x-58,y-58,x+58,y+58], fill=ORANGE+(255,), outline=CREAM+(255,), width=8)
            big_text(img, str(deg), x, y+4, 64, NAVY)
        draw_strip(img, 'ALL ODD', 540, 400, 130, YELLOW, NAVY,
                   wipe=vox.seg(t,1.5,2.1), rot=-2)
    else:
        paste_c(img, page_sprite(7), 540, 980+math.sin(gt*1.3)*8, 1.15, rot=-3, shadow=True)
        hand_circle(img, 540, 980, 470, RED, 13, prog=vox.seg(t,0.6,1.6), seed=5)
        draw_strip(img, 'NO WALK WORKS', 540, 380, 112, CREAM, NAVY,
                   wipe=vox.seg(t,0.2,0.8), rot=-2)
        draw_strip(img, 'GRAPH THEORY', 540, 1560, 112, ORANGE, CREAM,
                   wipe=vox.seg(t,1.6,2.2), rot=1.5)
    frame = camera(img, t, fz=1.32 if i else 2.4, k=8 if i else 4.2)
    if i == 2:
        frame = shutter_overlay(frame, t)
    return specks(frame, gt)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'stills'
    here = Path(__file__).parent
    if mode == 'stills':
        vox.contact_sheet(render_frame, [1.5,4.5,7.5,10.5], here/'sheet.jpg', cols=4)
    else:
        vox.render(render_frame, END, here/f'example-{mode}.mp4', mode)
