#!/usr/bin/env python3
"""Cut a subject out of a painting/photo with a white paper edge.
GrabCut with sure-background borders; inspect the preview and reject
ragged edges, missing limbs or leftover background — try another
picture rather than shipping a bad cutout.
Usage: python3 scripts/cutout.py in.jpg out.png [preview.jpg]
"""
import sys
import cv2, numpy as np
from PIL import Image

def cutout(in_path, out_path, preview_path=None):
    img = cv2.imread(in_path)
    if img is None:
        raise SystemExit(f'cannot read {in_path}')
    h, w = img.shape[:2]
    mask = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
    mask[:25, :] = cv2.GC_BGD; mask[:, :18] = cv2.GC_BGD; mask[:, -18:] = cv2.GC_BGD
    # sure foreground: centre ellipse (subject should be centred; crop first if not)
    cv2.ellipse(mask, (w//2, h//2), (int(w*0.30), int(h*0.34)), 0, 0, 360, cv2.GC_FGD, -1)
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(img, mask, None, bgd, fgd, 10, cv2.GC_INIT_WITH_MASK)
    m = np.where((mask == 2) | (mask == 0), 0, 1).astype('uint8')
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    m = (lab == 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])).astype('uint8')
    ff = m.copy(); flood = np.zeros((h+2, w+2), np.uint8)
    cv2.floodFill(ff, flood, (0, 0), 2); m[ff == 0] = 1
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    alpha = cv2.GaussianBlur((m*255).astype('uint8'), (0, 0), 1.1)
    rgba = cv2.cvtColor(img, cv2.COLOR_BGR2RGBA); rgba[:, :, 3] = alpha
    out = Image.fromarray(rgba)
    edge = Image.fromarray(cv2.dilate(alpha, np.ones((11, 11), np.uint8)))
    paper = Image.new('RGBA', out.size, (250, 246, 235, 255))
    paper.putalpha(edge); paper.alpha_composite(out)
    paper = paper.crop(paper.getbbox())
    paper.save(out_path)
    print('cutout', out_path, paper.size,
          'coverage', round(float((alpha > 128).mean()), 3))
    if preview_path:
        prev = Image.new('RGB', (700, 900), (255, 116, 38))
        p = paper.copy(); p.thumbnail((640, 840))
        prev.paste(p, ((700-p.width)//2, 30), p)
        prev.save(preview_path, quality=90)
        print('preview', preview_path, '— inspect it before use')

if __name__ == '__main__':
    cutout(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
