#!/usr/bin/env python3
"""vox.py — engine for vox-style-edit-v2 (AI in doodles).

Layered cutouts on varied bold grounds, snap zooms, camera shutter,
falling prints, word strips that wipe in, cuts timed to the voice.
Original engine by Cherif Tas / AI in doodles, architecture inspired by
the vox-style-edit skill format (SKILL + style + reference + engine +
scripts + example). No upstream code is included.
"""
import json, math, os, random, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
sys.path.insert(0, str(Path(__file__).parent))
from backgrounds import background, PALETTES, FAMILIES, plan_variety  # noqa

W, H = 1080, 1920
NAVY=(10,23,56); CREAM=(241,230,207); ORANGE=(255,116,38); ORANGE_D=(162,42,18)
YELLOW=(255,196,0); TEAL=(0,105,110); RED=(214,40,40); INK=(19,19,19)
PAPER=(250,246,235); BLUE=(29,63,140); SKY=(126,200,227)

def _find_font(candidates):
    for c in candidates:
        if c and Path(c).exists():
            return c
    return candidates[-1]

# Heavy sans for strips, serif italic for free words/symbols.
# Drop OFL fonts into engine/fonts/ (see setup in SKILL.md) or set env vars.
_HERE = Path(__file__).parent
F_BLACK = _find_font([os.environ.get('VOX_FONT_BLACK'),
    str(_HERE/'fonts/InterDisplay-Black.otf'), str(_HERE/'fonts/Inter-Tight-900.ttf'),
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'])
F_BOLD = _find_font([os.environ.get('VOX_FONT_BOLD'),
    str(_HERE/'fonts/Archivo-800.ttf'),
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'])
F_SERIF_I = _find_font([os.environ.get('VOX_FONT_SERIF'),
    str(_HERE/'fonts/InstrumentSerif-Italic.ttf'),
    '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'])
F_PI = _find_font(['/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf', F_SERIF_I])
_fonts={}
def font(path,size):
    k=(path,int(size))
    if k not in _fonts: _fonts[k]=ImageFont.truetype(path,int(size))
    return _fonts[k]

def cl(x,a=0.0,b=1.0): return max(a,min(b,x))
def lerp(a,b,t): return a+(b-a)*t
def out_cubic(t): t=cl(t); return 1-(1-t)**3
def io(t): t=cl(t); return t*t*(3-2*t)
def pop_scale(t,d=0.7):
    """arrival: overshoot then settle (skill pop)"""
    if t<=0: return 0.0
    p=cl(t/d)
    return out_cubic(p)*(1+0.14*math.sin(p*math.pi)*(1-p))
def seg(t,a,b): return cl((t-a)/max(1e-6,b-a))

# ---------- assets ----------

_sprite_cache={}
def resized(img,w):
    w=max(2,int(w)); k=(id(img),w)
    if k not in _sprite_cache:
        h=max(2,int(img.height*w/img.width))
        _sprite_cache[k]=img.resize((w,h),Image.LANCZOS)
    return _sprite_cache[k]

def shadow_of(sprite,blur=18,alpha=110):
    k=('sh',id(sprite),blur,alpha)
    if k not in _sprite_cache:
        a=sprite.split()[3].point(lambda v:int(v*alpha/255))
        sh=Image.new('RGBA',sprite.size,(0,0,0,0)); sh.putalpha(a)
        _sprite_cache[k]=sh.filter(ImageFilter.GaussianBlur(blur))
    return _sprite_cache[k]

_rot_cache={}
def paste_c(base,sprite,x,y,scale=1.0,rot=0.0,alpha=1.0,shadow=False):
    if scale<=0.01 or alpha<=0.01: return
    s=resized(sprite,round(sprite.width*scale/4)*4) if abs(scale-1)>0.01 else sprite
    rot=round(rot*2)/2
    if rot:
        k=(id(s),rot)
        if k not in _rot_cache:
            if len(_rot_cache)>400: _rot_cache.clear()
            _rot_cache[k]=s.rotate(rot,resample=Image.BICUBIC,expand=True)
        s=_rot_cache[k]
    if alpha<0.999:
        s=s.copy(); s.putalpha(s.split()[3].point(lambda v:int(v*alpha)))
    px,py=int(x-s.width/2),int(y-s.height/2)
    if shadow:
        sh=shadow_of(s)
        base.alpha_composite(sh,(px+14,py+22))
    base.alpha_composite(s,(px,py))

# ---------- shapes ----------
def rays(cx,cy,r,color,n=24,rot=0.0,alpha=70):
    rot=round(rot/0.035)*0.035
    k=(r,color,n,rot,alpha)
    if k in _rays_cache: return _rays_cache[k]
    s=Image.new('RGBA',(int(r*2),int(r*2)),(0,0,0,0)); d=ImageDraw.Draw(s)
    for i in range(n):
        if i%2: continue
        a1=rot+i/n*2*math.pi; a2=rot+(i+1)/n*2*math.pi
        d.polygon([(r,r),(r+r*math.cos(a1),r+r*math.sin(a1)),(r+r*math.cos(a2),r+r*math.sin(a2))],
                  fill=color+(alpha,))
    if len(_rays_cache)>300: _rays_cache.clear()
    _rays_cache[k]=s
    return s

def circle_bg(base,cx,cy,r,color,alpha=255):
    d=ImageDraw.Draw(base,'RGBA')
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=color+(alpha,))

def hand_circle(base,cx,cy,r,color,width=10,prog=1.0,seed=7):
    rng=random.Random(seed); d=ImageDraw.Draw(base,'RGBA')
    pts=[]
    steps=int(90*prog)
    for i in range(steps+1):
        a=-math.pi/2+i/90*2*math.pi*1.04
        rr=r+rng.uniform(-7,7)
        pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)*0.96))
    if len(pts)>1: d.line(pts,fill=color+(255,),width=width,joint='curve')

# ---------- type ----------
_strip_cache={}
def strip_sprite(text,fs,bg,fg,serif=False):
    k=(text,fs,bg,fg,serif)
    if k in _strip_cache: return _strip_cache[k]
    f=font(F_SERIF_I if serif else F_BLACK,fs)
    tmp=ImageDraw.Draw(Image.new('RGBA',(10,10)))
    bb=tmp.textbbox((0,0),text,font=f)
    tw,th=bb[2]-bb[0],bb[3]-bb[1]
    pad_x,pad_y=int(fs*0.34),int(fs*0.20)
    s=Image.new('RGBA',(tw+pad_x*2,th+pad_y*2),(0,0,0,0))
    d=ImageDraw.Draw(s)
    d.rectangle([0,0,s.width-1,s.height-1],fill=bg+(255,))
    d.text((pad_x-bb[0],pad_y-bb[1]),text,font=f,fill=fg+(255,))
    _strip_cache[k]=s; return s

def draw_strip(base,text,x,y,fs,bg,fg,wipe=1.0,serif=False,rot=0.0,align='c'):
    """strip wipes in, then words (skill bar)"""
    while fs>30 and strip_sprite(text,fs,bg,fg,serif).width>900:
        fs=int(fs*0.92)
    s=strip_sprite(text,fs,bg,fg,serif)
    if wipe<=0: return
    # bar first (0-0.45), text fades/slides after
    bar_p=out_cubic(seg(wipe,0,0.45)); txt_p=out_cubic(seg(wipe,0.04,0.55))
    bar=Image.new('RGBA',s.size,(0,0,0,0)); bd=ImageDraw.Draw(bar)
    bd.rectangle([0,0,int(s.width*bar_p),s.height],fill=bg+(255,))
    out=bar
    if txt_p>0:
        t=s.copy()
        # reveal text left-to-right with bar edge
        mask=Image.new('L',s.size,0); md=ImageDraw.Draw(mask)
        md.rectangle([0,0,int(s.width*cl(bar_p*0.55+txt_p*0.45)),s.height],fill=255)
        t.putalpha(mask)
        out.alpha_composite(t,(int((1-txt_p)*-26),0))
    if rot: out=out.rotate(rot,resample=Image.BICUBIC,expand=True)
    px=int(x-out.width/2) if align=='c' else int(x)
    base.alpha_composite(out,(px,int(y-out.height/2)))

def big_text(base,text,x,y,fs,color,serif=False,alpha=1.0,rot=0.0,stroke=0,stroke_fill=None):
    k=('bt',text,fs,color,serif,stroke)
    if k not in _strip_cache:
        f=font(F_PI if 'π' in text else (F_SERIF_I if serif else F_BLACK),fs)
        tmp=ImageDraw.Draw(Image.new('RGBA',(10,10)))
        bb=tmp.textbbox((0,0),text,font=f,stroke_width=stroke)
        s=Image.new('RGBA',(bb[2]-bb[0]+40,bb[3]-bb[1]+40),(0,0,0,0))
        d=ImageDraw.Draw(s)
        d.text((20-bb[0],20-bb[1]),text,font=f,fill=color+(255,),
               stroke_width=stroke,stroke_fill=(stroke_fill or color)+(255,))
        _strip_cache[k]=s
    paste_c(base,_strip_cache[k],x,y,1.0,rot,alpha)

def print_sprite(img,w,border=26):
    k=('print',id(img),w)
    if k in _strip_cache: return _strip_cache[k]
    im=resized(img,w)
    s=Image.new('RGBA',(im.width+border*2,im.height+border*2+44),PAPER+(255,))
    s.alpha_composite(im,(border,border))
    _strip_cache[k]=s; return s

def page_sprite(seed,w=430,h=560):
    k=('page',seed,w)
    if k in _strip_cache: return _strip_cache[k]
    rng=random.Random(seed)
    s=Image.new('RGBA',(w,h),PAPER+(255,)); d=ImageDraw.Draw(s)
    d.rectangle([0,0,w-1,h-1],outline=(180,170,150,255),width=3)
    y=64
    while y<h-50:
        x=44
        while x<w-70:
            segw=rng.randint(38,96)
            pts=[(x+ i*8, y+math.sin(i*1.7+seed)*4) for i in range(max(2,segw//8))]
            d.line(pts,fill=(40,44,80,220),width=4)
            x+=segw+22
        y+=52
    _strip_cache[k]=s; return s



# ---------- camera / transitions / render ----------
def camera(frame_img, t, fz=1.3, k=9.0, px=0, py=0, creep=0.012):
    """Snap zoom: start at fz, settle fast, then slow creep. Never still."""
    zoom = min(1 + (fz-1)*math.exp(-k*t) + creep*t, 3.4)
    cw, ch = int(W/zoom), int(H/zoom)
    cx = int(W/2 + px*math.exp(-2.2*t)); cy = int(H/2 + py*math.exp(-2.2*t))
    x0 = max(0, min(W-cw, cx-cw//2)); y0 = max(0, min(H-ch, cy-ch//2))
    return frame_img.crop((x0,y0,x0+cw,y0+ch)).resize((W,H), Image.BILINEAR).convert('RGB')

def shutter_overlay(frame_rgb, t, dur=0.42):
    """Camera blades open over the first frames of a scene."""
    if t >= dur:
        return frame_rgb
    p = out_cubic(seg(t, 0.05, dur))
    ov = Image.new('RGBA',(W,H),(0,0,0,0)); d = ImageDraw.Draw(ov)
    for j in range(8):
        a = j/8*2*math.pi
        d.polygon([(540,960),
                   (540+1600*math.cos(a),960+1600*math.sin(a)),
                   (540+1600*math.cos(a+0.8),960+1600*math.sin(a+0.8))],
                  fill=(5,5,10,255))
    hole = Image.new('L',(W,H),255); hd = ImageDraw.Draw(hole)
    r = lerp(0,1500,p)
    hd.ellipse([540-r,960-r,540+r,960+r], fill=0)
    ov.putalpha(hole)
    return Image.alpha_composite(frame_rgb.convert('RGBA'), ov).convert('RGB')

def flash(frame_rgb, gt, flash_t, width=0.22):
    if abs(gt-flash_t) < width:
        a = max(0, 1-abs(gt-flash_t)/width)
        return Image.blend(frame_rgb, Image.new('RGB',(W,H),(255,255,255)), a*0.8)
    return frame_rgb

def specks(frame_rgb, gt, n=26):
    rng = random.Random(int(gt*6))
    d = ImageDraw.Draw(frame_rgb)
    for _ in range(n):
        x,y = rng.randrange(W), rng.randrange(H)
        d.point((x,y), fill=(255,255,255) if rng.random()<0.5 else (0,0,0))
    return frame_rgb

def render(render_frame, duration, out_path, mode='draft'):
    """render_frame(gt)->RGB 1080x1920. draft=540x960/15fps, full=1080x1920/60fps."""
    if mode == 'draft':
        scale, fps = 0.5, 15
    elif mode == 'full':
        scale, fps = 1.0, 60
    else:
        raise ValueError(mode)
    ow, oh = int(W*scale), int(H*scale)
    cmd = ['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
           '-r',str(fps),'-i','-','-vf',f'scale={ow}:{oh}',
           '-c:v','libx264','-preset','medium' if mode=='full' else 'veryfast',
           '-crf','18' if mode=='full' else '23','-pix_fmt','yuv420p',str(out_path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    n = int(duration*fps)
    for fi in range(n):
        proc.stdin.write(render_frame(fi/fps).tobytes())
        if fi % 300 == 0:
            print(fi,'/',n,flush=True)
    proc.stdin.close(); proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f'ffmpeg failed {proc.returncode}')
    print('rendered', out_path)
    return out_path

def contact_sheet(render_frame, times, out_path, cols=4):
    rows = math.ceil(len(times)/cols)
    sheet = Image.new('RGB',(cols*360,rows*640),(30,30,30))
    for idx,gt in enumerate(times):
        sheet.paste(render_frame(gt).resize((360,640)), ((idx%cols)*360,(idx//cols)*640))
    sheet.save(out_path, quality=88)
    print('sheet', out_path, sheet.size)
    return out_path
