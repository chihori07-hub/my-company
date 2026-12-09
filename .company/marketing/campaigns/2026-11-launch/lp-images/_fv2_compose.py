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

import sys
LEAD = os.environ.get('LEAD', '「このまま続けるか、離れるか」で|迷い続けてきた方へ').split('|')
STEPH = os.environ.get('STEPH', 'つそろって、完結します')
H = 2900
cv = vgrad(W, H, (250, 252, 255), (234, 243, 252)).convert('RGBA')
bok = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(bok)
for (x, y, r, c) in [(40, 260, 130, (170, 215, 170, 60)), (1030, 200, 150, (180, 220, 175, 55)),
                     (1000, 820, 100, (200, 230, 190, 50)), (60, 760, 110, (190, 225, 240, 70)),
                     (1040, 2100, 120, (190, 220, 240, 60))]:
    bd.ellipse((x - r, y - r, x + r, y + r), fill=c)
cv.alpha_composite(bok.filter(ImageFilter.GaussianBlur(40)))
d = ImageDraw.Draw(cv)

# ---- handwritten lead + swoosh
y = 60
for i, t in enumerate(LEAD):
    tw = klee_text(cv, (W / 2, y + i * 66), t, 46, NAVY)
sw = [(W / 2 - 330 + k * 12, y + len(LEAD) * 66 + 8 + 10 * math.sin(k / 55 * math.pi) * (-1)) for k in range(56)]
d = ImageDraw.Draw(cv)
d.line(sw, fill=NAVY, width=3, joint='curve')

# ---- pill
pf = F(SANS_B, 44)
ptxt = '「私ばっかり」が終わらない理由がわかる'
pw = pf.getlength(ptxt) + 90
px0, py0, ph = (W - pw) / 2, 230, 92
rrect(cv, (px0, py0, px0 + pw, py0 + ph), ph / 2, SKY + (255,), shadow=8)
d = ImageDraw.Draw(cv)
d.polygon([(W / 2 - 18, py0 + ph - 2), (W / 2 + 18, py0 + ph - 2), (W / 2, py0 + ph + 22)], fill=SKY)
d.text((W / 2, py0 + ph / 2 + 2), ptxt, font=pf, fill='white', anchor='mm')

# ---- title
fancy_text(cv, W / 2, 355, 'もう、夫に振り回されない', F(SERIF_B, 74), lambda w, h: vgrad(w, h, (95, 60, 40), (50, 30, 20)), stroke=8)
fancy_text(cv, W / 2, 455, '自分を幸せにする', F(SERIF_B, 112), lambda w, h: vgrad(w, h, (40, 110, 200), (10, 45, 110)), stroke=10)
fancy_text(cv, W / 2, 595, '生き方', F(SERIF_B, 150), lambda w, h: vgrad(w, h, (225, 180, 90), (140, 95, 30)), stroke=11)
f4 = F(SERIF_B, 56); d = ImageDraw.Draw(cv)
d.text((W / 2, 807), '完全解説動画', font=f4, fill=NAVY, anchor='mm')
lw = f4.getlength('完全解説動画') / 2 + 30
d.line((W / 2 - lw - 70, 809, W / 2 - lw, 809), fill=NAVY, width=4)
d.line((W / 2 + lw, 809, W / 2 + lw + 70, 809), fill=NAVY, width=4)

# ---- person (left)
S = Image.open(IMG + '41.webp').convert('RGB')
M = cv2.imread(B + 'lp/p41_mask.png', 0)
M = cv2.GaussianBlur(M, (0, 0), 2.2)
M = np.clip((M.astype(np.float32) - 60) * 1.6, 0, 255).astype(np.uint8)
P = S.convert('RGBA'); P.putalpha(Image.fromarray(M))
P = P.crop((540, 105, 1216, 944))
sc = 1.08
P = P.resize((int(P.width * sc), int(P.height * sc)), Image.LANCZOS)
BOT = 1790
a = np.array(P.getchannel('A')).astype(np.float32); fd = np.ones(P.height); fd[-50:] = np.linspace(1, 0, 50)
P.putalpha(Image.fromarray((a * fd[:, None]).astype(np.uint8)))
cv.alpha_composite(P, (-150, BOT - P.height))

# ---- video thumbnail (right)
TX, TY, TWD = 560, 900, 480
THT = int(TWD * 9 / 16)
rrect(cv, (TX - 8, TY - 8, TX + TWD + 8, TY + THT + 8), 18, (255, 255, 255, 255), shadow=14)
th = vgrad(TWD, THT, (24, 70, 140), (10, 40, 92)).convert('RGBA')
tdd = ImageDraw.Draw(th)
tdd.text((TWD / 2, 46), 'もう、夫に振り回されない', font=F(SERIF_B, 30), fill=(235, 242, 252), anchor='mm')
tdd.text((TWD / 2, 92), '自分を幸せにする', font=F(SERIF_B, 38), fill='white', anchor='mm')
tdd.text((TWD / 2, 142), '生き方', font=F(SERIF_B, 44), fill=(232, 196, 120), anchor='mm')
c = (TWD // 2, 212)
tdd.ellipse((c[0] - 34, c[1] - 34, c[0] + 34, c[1] + 34), fill=(255, 255, 255, 230))
tdd.polygon([(c[0] - 10, c[1] - 17), (c[0] - 10, c[1] + 17), (c[0] + 19, c[1])], fill=NAVY)
tdd.rounded_rectangle((TWD - 118, THT - 46, TWD - 12, THT - 12), 8, fill=(0, 0, 0, 150))
tdd.text((TWD - 65, THT - 29), '約45分', font=F(SANS_B, 22), fill='white', anchor='mm')
cv.alpha_composite(th, (TX, TY))

# ---- steps box (right, overlapping)
BX0, BY0, BX1 = 470, 1290, 1050
rows = [('特別動画', 'を視聴して'), ('ハンドブック', 'を読んで'), ('個別相談', 'に申し込む')]
BY1 = BY0 + 120 + 3 * 84 + 40
rrect(cv, (BX0, BY0, BX1, BY1), 22, (70, 150, 212, 245), shadow=14)
# ribbon
RY = BY0 - 40
rib = [(BX0 - 30, RY), (BX1 + 10, RY), (BX1 - 20, RY + 60), (BX1 + 10, RY + 120), (BX0 - 30, RY + 120)]
s2 = Image.new('RGBA', cv.size, (0, 0, 0, 0)); ImageDraw.Draw(s2).polygon([(x + 4, y + 8) for x, y in rib], fill=(20, 50, 90, 70))
cv.alpha_composite(s2.filter(ImageFilter.GaussianBlur(8)))
d = ImageDraw.Draw(cv)
d.polygon(rib, fill='white')
nf3 = F(SANS_B, 100); hf = F(SANS_B, 42)
x = BX0 + 10
d.text((x, RY + 62), '3', font=nf3, fill=NAVY, anchor='lm')
d.text((x + nf3.getlength('3') + 6, RY + 66), STEPH, font=hf, fill=NAVY, anchor='lm')
for i, (k, rest) in enumerate(rows):
    yy = BY0 + 120 + i * 84
    d.ellipse((BX0 + 30, yy, BX0 + 90, yy + 60), outline='white', width=3)
    d.text((BX0 + 60, yy + 31), f'0{i+1}', font=F(SANS_B, 28), fill='white', anchor='mm')
    kb = F(SANS_B, 44); kr = F(SANS_R, 42)
    d.text((BX0 + 110, yy + 30), k, font=kb, fill='white', anchor='lm')
    d.text((BX0 + 110 + kb.getlength(k), yy + 32), rest, font=kr, fill='white', anchor='lm')

# ---- gifts section
GY = BOT
cv.alpha_composite(vgrad(W, H - GY, (240, 245, 252), (230, 238, 250)).convert('RGBA'), (0, GY))
d = ImageDraw.Draw(cv)
for k in range(2):
    yy = GY + 40 + k * 30
    d.polygon([(W / 2 - 60, yy), (W / 2 + 60, yy), (W / 2, yy + 26)], fill=SKY)
title_y = GY + 190
nf = F(SANS_B, 140); tf = F(SANS_B, 80)
tw_ = nf.getlength('3') + 10 + tf.getlength('つのプレゼント')
x = W / 2 - tw_ / 2
d.text((x, title_y), '3', font=nf, fill=NAVY, anchor='lm')
d.text((x + nf.getlength('3') + 10, title_y + 14), 'つのプレゼント', font=tf, fill=NAVY, anchor='lm')
cf = F(SANS_B, 34)
chips = [['特別動画（約45分）', '自分の一番の味方になるハンドブック'], ['一人で抱えてきた悩みを一緒に整理する個別相談']]
cy = GY + 300
for row in chips:
    widths = [cf.getlength(t) + 50 for t in row]
    tot = sum(widths) + 20 * (len(row) - 1); x = W / 2 - tot / 2
    for t, w_ in zip(row, widths):
        rrect(cv, (x, cy, x + w_, cy + 66), 10, (255, 255, 255, 255))
        ImageDraw.Draw(cv).text((x + w_ / 2, cy + 34), t, font=cf, fill=NAVY, anchor='mm')
        x += w_ + 20
    cy += 86
d = ImageDraw.Draw(cv)
d.text((W / 2, cy + 4), '（Zoom約60分・無料）', font=F(SANS_R, 30), fill=(70, 90, 120), anchor='mt')
ty = cy + 80; TW = 300
vc = Image.open(CARDS + '動画カード_完成v4_666x600.png').convert('RGBA')
cc = Image.open(CARDS + '個別相談カード_完成v7_666x600.png').convert('RGBA')
hb = vgrad(666, 600, (236, 246, 255), (205, 226, 246)).convert('RGBA'); hbd = ImageDraw.Draw(hb)
hbd.rectangle((0, 0, 40, 600), fill=NAVY)
hbd.text((353, 170), '自分の一番の', font=F(SERIF_B, 64), fill=NAVY, anchor='mm')
hbd.text((353, 260), '味方になる', font=F(SERIF_B, 64), fill=NAVY, anchor='mm')
hbd.text((353, 380), 'ハンドブック', font=F(SERIF_B, 84), fill=GOLD, anchor='mm')
hbd.text((353, 510), '東山ちほり', font=F(SANS_R, 36), fill=(80, 90, 110), anchor='mm')
for i, im in enumerate([vc, hb, cc]):
    t = im.resize((TW, int(TW * im.height / im.width)), Image.LANCZOS)
    x = 45 + i * (TW + 30)
    rrect(cv, (x - 6, ty - 6, x + TW + 6, ty + t.height + 6), 14, (255, 255, 255, 255), shadow=10)
    cv.alpha_composite(t, (x, ty))
final_h = ty + int(TW * 600 / 666) + 60
out = cv.crop((0, 0, W, final_h)).convert('RGB')
name = os.environ.get('OUT', 'fv2')
out.save(B + f'lp/out/{name}.png')
out.resize((W // 2, final_h // 2), Image.LANCZOS).save(B + f'lp/out/{name}_half.png')
print(out.size)
