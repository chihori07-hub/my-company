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

# ================= canvas & background
cv = vgrad(W, H, (250, 252, 255), (236, 244, 252)).convert('RGBA')
# soft bokeh
bok = Image.new('RGBA', (W, H), (0, 0, 0, 0))
bd = ImageDraw.Draw(bok)
random.seed(7)
for (x, y, r, c) in [(60, 420, 130, (170, 215, 170, 70)), (1010, 330, 150, (180, 220, 175, 60)),
                     (980, 760, 90, (200, 230, 190, 55)), (70, 900, 110, (190, 225, 240, 70)),
                     (40, 1300, 80, (185, 222, 178, 50)), (1040, 1980, 120, (190, 220, 240, 60)),
                     (40, 2300, 140, (180, 218, 172, 55))]:
    bd.ellipse((x - r, y - r, x + r, y + r), fill=c)
cv.alpha_composite(bok.filter(ImageFilter.GaussianBlur(40)))

# ================= top band
BAND_H = 230
band = hgrad(W, BAND_H, NAVY, (46, 120, 196)).convert('RGBA')
cv.alpha_composite(band, (0, 0))
d = ImageDraw.Draw(cv)
f1 = F(SANS_B, 46)
for i, t in enumerate(['動画を最後までご覧いただくと', '個別相談にお申し込みいただけます']):
    d.text((W / 2, 50 + i * 64), t, font=f1, fill='white', anchor='mt')
d.text((W / 2, 180), '※受付は、動画をご覧になってから3日間です', font=F(SANS_R, 30), fill=(225, 238, 252), anchor='mt')

# ================= handwritten line
y = 285
tw = klee_text(cv, (W / 2, y), '東山ちほりの特別動画', 50, NAVY)
# slashes
for side in (-1, 1):
    x0 = W / 2 + side * (tw / 2 + 30)
    for k in range(3):
        dx = side * k * 16
        if side < 0:
            d.line((x0 + dx - 10, y + 8 + k * 2, x0 + dx + 4, y + 48 - k * 2), fill=NAVY, width=4)
        else:
            d.line((x0 + dx + 10, y + 8 + k * 2, x0 + dx - 4, y + 48 - k * 2), fill=NAVY, width=4)

# ================= pill
pf = F(SANS_B, 44)
ptxt = '「私ばっかり」が終わらない理由がわかる'
pw = pf.getlength(ptxt) + 90
px0, py0, ph = (W - pw) / 2, 375, 92
rrect(cv, (px0, py0, px0 + pw, py0 + ph), ph / 2, SKY + (255,), shadow=8)
d = ImageDraw.Draw(cv)
d.polygon([(W / 2 - 18, py0 + ph - 2), (W / 2 + 18, py0 + ph - 2), (W / 2, py0 + ph + 22)], fill=SKY)
d.text((W / 2, py0 + ph / 2 + 2), ptxt, font=pf, fill='white', anchor='mm')

# ================= title
fancy_text(cv, W / 2, 500, 'もう、夫に振り回されない', F(SERIF_B, 74), lambda w, h: vgrad(w, h, (95, 60, 40), (50, 30, 20)), stroke=8)
fancy_text(cv, W / 2, 600, '自分を幸せにする', F(SERIF_B, 112), lambda w, h: vgrad(w, h, (40, 110, 200), (10, 45, 110)), stroke=10)
fancy_text(cv, W / 2, 740, '生き方', F(SERIF_B, 150), lambda w, h: vgrad(w, h, (225, 180, 90), (140, 95, 30)), stroke=11)
# 完全解説動画
f4 = F(SERIF_B, 56)
d = ImageDraw.Draw(cv)
d.text((W / 2, 952), '完全解説動画', font=f4, fill=NAVY, anchor='mm')
lw = f4.getlength('完全解説動画') / 2 + 30
d.line((W / 2 - lw - 70, 954, W / 2 - lw, 954), fill=NAVY, width=4)
d.line((W / 2 + lw, 954, W / 2 + lw + 70, 954), fill=NAVY, width=4)

# ================= person (right)
S = Image.open(IMG + '41.webp').convert('RGB')
M = cv2.imread(B + 'lp/p41_mask.png', 0)
M = cv2.GaussianBlur(M, (0, 0), 2.2)
M = np.clip((M.astype(np.float32) - 60) * 1.6, 0, 255).astype(np.uint8)
P = S.copy().convert('RGBA'); P.putalpha(Image.fromarray(M))
P = P.crop((540, 105, 1216, 944))  # 676 x 839
sc = 1.0
P = P.resize((int(P.width * sc), int(P.height * sc)), Image.LANCZOS)
PERSON_BOTTOM = 1900
px = W - P.width + 110
py = PERSON_BOTTOM - P.height
# fade the bottom into the next section
alpha = np.array(P.getchannel('A')).astype(np.float32)
fade = np.ones(P.height); fade[-60:] = np.linspace(1, 0.0, 60)
P.putalpha(Image.fromarray((alpha * fade[:, None]).astype(np.uint8)))
cv.alpha_composite(P, (px, py))

# ================= laptop mockup (left)
LX, LY, LW = 30, 1010, 610
LH = int(LW * 9 / 16)
bez = 18
rrect(cv, (LX, LY, LX + LW + bez * 2, LY + LH + bez * 2), 22, (30, 34, 42, 255), shadow=14)
scr = S.resize((LW, LH), Image.LANCZOS).convert('RGBA')
# caption band on the screen
cap = Image.new('RGBA', (LW, 70), (10, 45, 100, 200))
scr.alpha_composite(cap, (0, LH - 70))
sd = ImageDraw.Draw(scr)
sd.text((LW / 2, LH - 35), 'もう、夫に振り回されない 自分を幸せにする生き方', font=F(SANS_B, 26), fill='white', anchor='mm')
# play button
c = (LW // 2, (LH - 70) // 2)
sd.ellipse((c[0] - 52, c[1] - 52, c[0] + 52, c[1] + 52), fill=(255, 255, 255, 215))
sd.polygon([(c[0] - 16, c[1] - 26), (c[0] - 16, c[1] + 26), (c[0] + 28, c[1])], fill=NAVY)
cv.alpha_composite(scr, (LX + bez, LY + bez))
# base of laptop
d = ImageDraw.Draw(cv)
d.rounded_rectangle((LX - 20, LY + LH + bez * 2 - 4, LX + LW + bez * 2 + 20, LY + LH + bez * 2 + 18), 9, fill=(190, 196, 206))

# ================= steps box
SX0, SY0, SX1 = 40, 1430, 640
rows = [('特別動画', 'を視聴して'), ('ハンドブック', 'を読んで'), ('個別相談', 'に申し込む')]
SY1 = SY0 + 92 + len(rows) * 82 + 30
rrect(cv, (SX0, SY0, SX1, SY1), 18, (255, 255, 255, 240), shadow=14)
# header tab
rrect(cv, (SX0, SY0, SX1, SY0 + 92), 18, (232, 242, 252, 255))
d = ImageDraw.Draw(cv)
d.rectangle((SX0, SY0 + 60, SX1, SY0 + 92), fill=(232, 242, 252))
hf = F(SANS_B, 50)
x = (SX0 + SX1) / 2 - (hf.getlength('3ステップで受け取る') + 10) / 2
d.text((x, SY0 + 47), '3', font=F(SANS_B, 66), fill=GOLD, anchor='lm')
x += F(SANS_B, 66).getlength('3') + 4
d.text((x, SY0 + 50), 'ステップで受け取る', font=hf, fill=NAVY, anchor='lm')
rf_b, rf = F(SANS_B, 44), F(SANS_B, 44)
for i, (k, rest) in enumerate(rows):
    yy = SY0 + 92 + 22 + i * 82
    d.ellipse((SX0 + 30, yy + 4, SX0 + 86, yy + 60), fill=SKY)
    d.text((SX0 + 58, yy + 32), str(i + 1), font=F(SANS_B, 36), fill='white', anchor='mm')
    d.text((SX0 + 108, yy + 32), k, font=rf_b, fill=BLUE, anchor='lm')
    d.text((SX0 + 108 + rf_b.getlength(k), yy + 32), rest, font=rf, fill=(40, 40, 50), anchor='lm')

# ================= gifts section
GY = 1900
sec = vgrad(W, H - GY, (240, 244, 252), (230, 238, 250)).convert('RGBA')
cv.alpha_composite(sec, (0, GY))
d = ImageDraw.Draw(cv)

# arrow (gentle curve down to the gifts)
ax, ay = 300, SY1 + 18
cp = [((1-t)**2*ax + 2*(1-t)*t*(ax-30) + t*t*(ax+40), (1-t)**2*ay + 2*(1-t)*t*(ay+90) + t*t*(ay+120)) for t in np.linspace(0,1,40)]
d = ImageDraw.Draw(cv)
d.line(cp, fill=NAVY, width=5, joint='curve')
ex, ey = cp[-1]
d.polygon([(ex + 18, ey + 4), (ex - 6, ey - 14), (ex - 4, ey + 18)], fill=NAVY)

# laurel
def laurel(cx, cy, side, col, R=95):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
    angs = np.linspace(115, 245, 9) if side < 0 else np.linspace(65, -65, 9)
    pts = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in angs]
    ld.line(pts, fill=col, width=4)
    for i, (a, (x, y)) in enumerate(zip(angs, pts)):
        if i == 0: continue
        tang = math.degrees(math.atan2(math.cos(math.radians(a)), -math.sin(math.radians(a))))
        for off in (-1, 1):
            leaf = Image.new('RGBA', (46, 20), (0, 0, 0, 0))
            ImageDraw.Draw(leaf).ellipse((0, 0, 45, 19), fill=col)
            ang = -(tang + off * 40 * (1 if side < 0 else -1)) + (180 if side > 0 else 0)
            lr = leaf.rotate(ang, expand=True, resample=Image.BICUBIC)
            nx, ny = math.cos(math.radians(a)), math.sin(math.radians(a))
            ox, oy = x + off * nx * 14, y + off * ny * 14
            L.alpha_composite(lr, (int(ox - lr.width / 2), int(oy - lr.height / 2)))
    cv.alpha_composite(L)

GOLDC = (200, 156, 72, 255)
title_y = GY + 120
nf = F(SERIF_B, 140)
tf = F(SANS_B, 80)
tw_ = nf.getlength('3') + 14 + tf.getlength('つのプレゼント')
laurel(W / 2 - tw_ / 2 - 40, title_y, -1, GOLDC)
laurel(W / 2 + tw_ / 2 + 40, title_y, 1, GOLDC)
x = W / 2 - tw_ / 2
d = ImageDraw.Draw(cv)
d.text((x, title_y), '3', font=nf, fill=(190, 140, 50), anchor='lm')
d.text((x + nf.getlength('3') + 14, title_y + 8), 'つのプレゼント', font=tf, fill=NAVY, anchor='lm')
d.text((W / 2, title_y + 110), 'をお届けします', font=F(SANS_B, 40), fill=NAVY, anchor='mt')

# chips
cf = F(SANS_B, 34)
chips = [['特別動画（約45分）', '自分の一番の味方になるハンドブック'], ['一人で抱えてきた悩みを一緒に整理する個別相談']]
cy = GY + 300
for row in chips:
    widths = [cf.getlength(t) + 50 for t in row]
    tot = sum(widths) + 20 * (len(row) - 1)
    x = W / 2 - tot / 2
    for t, w_ in zip(row, widths):
        rrect(cv, (x, cy, x + w_, cy + 66), 33, (255, 255, 255, 255), outline=(170, 200, 230), width=2)
        ImageDraw.Draw(cv).text((x + w_ / 2, cy + 34), t, font=cf, fill=NAVY, anchor='mm')
        x += w_ + 20
    cy += 86
d = ImageDraw.Draw(cv)
d.text((W / 2, cy + 8), '（Zoom約60分・無料）', font=F(SANS_R, 30), fill=(70, 90, 120), anchor='mt')

# thumbnails
ty = cy + 80
TW = 300
thumbs = []
vc = Image.open(CARDS + '動画カード_完成v4_666x600.png').convert('RGBA')
cc = Image.open(CARDS + '個別相談カード_完成v7_666x600.png').convert('RGBA')
# handbook placeholder cover
hb = Image.new('RGBA', (666, 600), (255, 255, 255, 255))
hbd = ImageDraw.Draw(hb)
hb.alpha_composite(vgrad(666, 600, (236, 246, 255), (205, 226, 246)).convert('RGBA'))
hbd = ImageDraw.Draw(hb)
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
    ImageDraw.Draw(cv).text((x + TW / 2, ty + t.height + 26), ['特典1 特別動画', '特典2 ハンドブック', '特典3 個別相談'][i], font=F(SANS_B, 30), fill=NAVY, anchor='mt')

final_h = ty + int(TW * 600 / 666) + 100
out = cv.crop((0, 0, W, final_h)).convert('RGB')
os.makedirs(B + 'lp/out', exist_ok=True)
out.save(B + 'lp/out/fv.png')
out.resize((W // 2, final_h // 2), Image.LANCZOS).save(B + 'lp/out/fv_half.png')
print(out.size)
