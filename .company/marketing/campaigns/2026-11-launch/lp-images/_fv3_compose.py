import glob, os, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from fontTools.ttLib import TTFont

B = '/tmp/claude-0/s/577964972794/scratchpad/'
IMG = '/tmp/claude-0/-home-user-my-company/1c98998d-01e4-5d55-ae91-879c8f82501a/images/'
CARDS = '/home/user/my-company/.company/marketing/campaigns/2026-11-launch/line-card-images/'
NOTO = B + 'fonts/x/usr/share/fonts/opentype/noto/'
SANS_B = NOTO + 'NotoSansCJK-Bold.ttc'
SANS_R = NOTO + 'NotoSansCJK-Regular.ttc'
SERIF_B = NOTO + 'NotoSerifCJK-Bold.ttc'

NAVY = (10, 45, 100)
BLUE = (60, 130, 200)
SKY = (92, 171, 225)
GOLD = (143, 106, 44)
BROWN = (70, 45, 30)

W, H = 1080, 3000

def F(path, size, idx=0):
    return ImageFont.truetype(path, size, index=idx)

# ---- Klee One per-character lookup
KLEE = {}
for f in glob.glob(B + 'fdl/package/files/klee-one-*-600-normal.woff'):
    t = TTFont(f)
    for cp in t.getBestCmap():
        KLEE.setdefault(cp, f)

def klee_text(img, xy, text, size, fill, anchor_center=True):
    d = ImageDraw.Draw(img)
    widths = []
    for ch in text:
        f = KLEE.get(ord(ch))
        font = ImageFont.truetype(f, size) if f else F(SANS_R, size)
        widths.append((ch, font, font.getlength(ch)))
    total = sum(w for _, _, w in widths)
    x, y = xy
    if anchor_center:
        x -= total / 2
    for ch, font, w in widths:
        d.text((x, y), ch, font=font, fill=fill)
        x += w
    return total

# ---- helpers
def vgrad(w, h, c1, c2):
    a = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(c1)[None, None, :] * (1 - a) + np.array(c2)[None, None, :] * a)
    return Image.fromarray(np.repeat(arr, w, axis=1).astype(np.uint8))

def hgrad(w, h, c1, c2):
    a = np.linspace(0, 1, w)[None, :, None]
    arr = (np.array(c1)[None, None, :] * (1 - a) + np.array(c2)[None, None, :] * a)
    return Image.fromarray(np.repeat(arr, h, axis=0).astype(np.uint8))

def text_mask(text, font, pad=20, spacing=0):
    bb = font.getbbox(text)
    w = bb[2] - bb[0] + pad * 2 + spacing * len(text)
    h = bb[3] - bb[1] + pad * 2
    m = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(m)
    if spacing:
        x = pad - bb[0]
        for ch in text:
            d.text((x, pad - bb[1]), ch, font=font, fill=255)
            x += font.getlength(ch) + spacing
        # trim
        box = m.getbbox(); m = m.crop((box[0] - pad, 0, box[2] + pad, h))
    else:
        d.text((pad - bb[0], pad - bb[1]), text, font=font, fill=255)
    return m

def fancy_text(canvas, cx, y, text, font, fillimg_fn, stroke=10, stroke_col=(255, 255, 255), shadow=True, spacing=0):
    m = text_mask(text, font, spacing=spacing)
    w, h = m.size
    x = int(cx - w / 2)
    if shadow:
        sh = m.filter(ImageFilter.MaxFilter(stroke * 2 + 1 if stroke * 2 + 1 <= 31 else 31)).filter(ImageFilter.GaussianBlur(10))
        shc = Image.new('RGBA', (w, h), (20, 50, 90, 0)); shc.putalpha(sh.point(lambda v: int(v * 0.35)))
        canvas.alpha_composite(shc, (x + 3, y + 6))
    if stroke:
        k = stroke * 2 + 1
        st = m
        while k > 1:
            kk = min(k, 9) if min(k, 9) % 2 == 1 else min(k, 9) - 1
            st = st.filter(ImageFilter.MaxFilter(kk)); k -= (kk - 1)
        sc = Image.new('RGBA', (w, h), stroke_col + (0,)); sc.putalpha(st)
        canvas.alpha_composite(sc, (x, y))
    fill = fillimg_fn(w, h).convert('RGBA'); fill.putalpha(m)
    canvas.alpha_composite(fill, (x, y))
    return x, y, w, h

def solid(c):
    return lambda w, h: Image.new('RGB', (w, h), c)

def rrect(canvas, box, r, fill, outline=None, width=0, shadow=0):
    if shadow:
        s = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(s).rounded_rectangle((box[0], box[1] + shadow // 2, box[2], box[3] + shadow // 2), r, fill=(20, 50, 90, 70))
        canvas.alpha_composite(s.filter(ImageFilter.GaussianBlur(shadow)))
    ImageDraw.Draw(canvas).rounded_rectangle(box, r, fill=fill, outline=outline, width=width)

def bg(h):
    c = vgrad(W, h, (250, 252, 255), (238, 245, 252)).convert('RGBA')
    bok = Image.new('RGBA', (W, h), (0, 0, 0, 0)); bd = ImageDraw.Draw(bok)
    for (x, y, r, col) in [(30, 120, 130, (170, 215, 170, 60)), (1050, 90, 140, (180, 220, 175, 55)),
                           (1020, h - 120, 110, (190, 225, 240, 70)), (50, h - 150, 110, (190, 225, 240, 60))]:
        bd.ellipse((x - r, y - r, x + r, y + r), fill=col)
    c.alpha_composite(bok.filter(ImageFilter.GaussianBlur(40)))
    return c

# ===== image 1: headline above the video
H1 = 730
cv = bg(H1); d = ImageDraw.Draw(cv)
y = 60
tw = klee_text(cv, (W / 2, y), '「私ばっかり」の理由がわかる', 56, NAVY)
d = ImageDraw.Draw(cv)
for side in (-1, 1):
    x0 = W / 2 + side * (tw / 2 + 34)
    for k in range(3):
        dx = side * k * 18
        if side < 0:
            d.line((x0 + dx - 12, y + 10 + k * 3, x0 + dx + 4, y + 58 - k * 3), fill=NAVY, width=4)
        else:
            d.line((x0 + dx + 12, y + 10 + k * 3, x0 + dx - 4, y + 58 - k * 3), fill=NAVY, width=4)
fancy_text(cv, W / 2, 165, 'もう、夫に振り回されない', F(SERIF_B, 78), lambda w, h: vgrad(w, h, (95, 60, 40), (50, 30, 20)), stroke=8)
fancy_text(cv, W / 2, 270, '自分を幸せにする', F(SERIF_B, 116), lambda w, h: vgrad(w, h, (40, 110, 200), (10, 45, 110)), stroke=10)
fancy_text(cv, W / 2, 415, '生き方', F(SERIF_B, 156), lambda w, h: vgrad(w, h, (225, 180, 90), (140, 95, 30)), stroke=11)
f4 = F(SERIF_B, 60); d = ImageDraw.Draw(cv)
cy = 645
d.text((W / 2, cy), '完全解説動画', font=f4, fill=NAVY, anchor='mm')
lw = f4.getlength('完全解説動画') / 2 + 30
d.line((W / 2 - lw - 80, cy + 2, W / 2 - lw, cy + 2), fill=NAVY, width=4)
d.line((W / 2 + lw, cy + 2, W / 2 + lw + 80, cy + 2), fill=NAVY, width=4)
cv.convert('RGB').save(B + 'lp/out/fv3_head.png')

# ===== image 2: 3 steps
H2 = 560
cv = bg(H2)
BX0, BY0, BX1 = 70, 110, 1010
rows = [('特別動画', 'を視聴して'), ('ハンドブック', 'を読んで'), ('個別相談', 'に申し込む')]
BY1 = BY0 + 115 + 3 * 92 + 30
rrect(cv, (BX0, BY0, BX1, BY1), 24, (70, 150, 212, 250), shadow=14)
RY = BY0 - 70
RX0, RX1 = BX0 + 130, BX1 - 130
rib = [(RX0 - 40, RY), (RX1 + 40, RY), (RX1 + 10, RY + 62), (RX1 + 40, RY + 124), (RX0 - 40, RY + 124), (RX0 - 10, RY + 62)]
s2 = Image.new('RGBA', cv.size, (0, 0, 0, 0)); ImageDraw.Draw(s2).polygon([(x + 4, y + 8) for x, y in rib], fill=(20, 50, 90, 70))
cv.alpha_composite(s2.filter(ImageFilter.GaussianBlur(8)))
d = ImageDraw.Draw(cv); d.polygon(rib, fill='white')
nf3 = F(SANS_B, 110); hf = F(SANS_B, 58)
tot = nf3.getlength('3') + 8 + hf.getlength('ステップで完結')
x = W / 2 - tot / 2
d.text((x, RY + 64), '3', font=nf3, fill=NAVY, anchor='lm')
d.text((x + nf3.getlength('3') + 8, RY + 68), 'ステップで完結', font=hf, fill=NAVY, anchor='lm')
kb = F(SANS_B, 50); kr = F(SANS_R, 48)
rw = max(kb.getlength(k) + kr.getlength(r) for k, r in rows) + 100
sx = W / 2 - rw / 2
for i, (k, rest) in enumerate(rows):
    yy = BY0 + 115 + i * 92
    d.ellipse((sx, yy, sx + 66, yy + 66), outline='white', width=3)
    d.text((sx + 33, yy + 34), f'0{i+1}', font=F(SANS_B, 30), fill='white', anchor='mm')
    d.text((sx + 92, yy + 33), k, font=kb, fill='white', anchor='lm')
    d.text((sx + 92 + kb.getlength(k), yy + 35), rest, font=kr, fill='white', anchor='lm')
cv.convert('RGB').save(B + 'lp/out/fv3_steps.png')
