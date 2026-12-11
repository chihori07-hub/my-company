import numpy as np
from PIL import Image, ImageDraw, ImageFilter
SRC='/tmp/claude-0/-home-user-my-company/1c98998d-01e4-5d55-ae91-879c8f82501a/images/85.webp'
OUT='/home/user/my-company/.company/marketing/campaigns/2026-11-launch/lp-images/LP_ハンドブック_本_1080.png'
W,H=1080,868
# background: soft light gradient
a=np.linspace(0,1,H)[:,None,None]
bg=(np.array((248,251,255))*(1-a)+np.array((236,243,251))*a)
bg=np.repeat(bg,W,axis=1).astype(np.uint8)
cv=Image.fromarray(bg).convert('RGBA')
glow=Image.new('RGBA',(W,H),(0,0,0,0)); g=ImageDraw.Draw(glow)
g.ellipse((W/2-420,H/2-330,W/2+420,H/2+330),fill=(255,255,255,120))
#cv.alpha_composite(glow.filter(ImageFilter.GaussianBlur(80)))
# cover crop (portrait)
src=Image.open(SRC).convert('RGB')
crop=src.crop((205,0,1118,1189))
PW,PH=crop.width,round(crop.width/0.707)
base=crop.resize((PW,PH),Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
off=(PH-crop.height)//2
mask=Image.new('L',crop.size,255); md=ImageDraw.Draw(mask)
F=60
for i in range(F):
    v=int(255*i/F); md.line((0,i,crop.width,i),fill=v); md.line((0,crop.height-1-i,crop.width,crop.height-1-i),fill=v)
base.paste(crop,(0,off),mask)
cover=base
CH=730; CW=round(cover.width*CH/cover.height)
cover=cover.resize((CW,CH),Image.LANCZOS).convert('RGBA')
x0=(W-CW)//2-10; y0=(H-CH)//2-6; x1=x0+CW; y1=y0+CH
T=22  # page thickness
# shadow
sh=Image.new('RGBA',(W,H),(0,0,0,0)); s=ImageDraw.Draw(sh)
s.rounded_rectangle((x0+16,y0+26,x1+T+18,y1+22),12,fill=(30,55,95,80))
cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
sh2=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh2).rectangle((x0+4,y1-6,x1+T+4,y1+8),fill=(30,55,95,90))
cv.alpha_composite(sh2.filter(ImageFilter.GaussianBlur(6)))
d=ImageDraw.Draw(cv)
# back cover edge + page block (right & bottom)
d.polygon([(x1-4,y0+2),(x1+T,y0+10),(x1+T,y1+6),(x1-4,y1)],fill=(214,226,240))
d.polygon([(x0+6,y1-2),(x1,y1-2),(x1+T,y1+6),(x0+24,y1+8)],fill=(206,219,236))
pg=Image.new('RGBA',(W,H),(0,0,0,0)); p=ImageDraw.Draw(pg)
p.polygon([(x1-2,y0+5),(x1+T-5,y0+12),(x1+T-5,y1+1),(x1-2,y1-4)],fill=(252,252,250))
for i in range(1,9):
    xx=x1-2+i*(T-3)/9
    p.line((xx,y0+5+i*0.8,xx,y1-3+i*0.6),fill=(222,222,218),width=1)
p.polygon([(x0+10,y1-4),(x1-2,y1-4),(x1+T-5,y1+1),(x0+22,y1+3)],fill=(246,246,243))
cv.alpha_composite(pg)
# cover
cv.alpha_composite(cover,(x0,y0))
# spine/hinge shading
sp=np.zeros((CH,CW,4),np.uint8)
for i in range(34):
    t=i/34
    sp[:,i,:3]=(20,40,80); sp[:,i,3]=int(70*(1-t)**1.6)
sp[:,14:16,:3]=255; sp[:,14:16,3]=70
sp[:,17:20,:3]=(20,40,80); sp[:,17:20,3]=45
# soft gloss
yy,xx=np.mgrid[0:CH,0:CW]
gl=np.clip(1-np.abs((xx/CW*0.9+yy/CH*0.45)-0.55)/0.18,0,1)
glo=np.zeros((CH,CW,4),np.uint8); glo[...,:3]=255; glo[...,3]=(gl*38).astype(np.uint8)
cv.alpha_composite(Image.fromarray(sp),(x0,y0)); cv.alpha_composite(Image.fromarray(glo),(x0,y0))
d=ImageDraw.Draw(cv); d.rectangle((x0,y0,x1-1,y1-1),outline=(190,205,225),width=1)
cv.convert('RGB').save(OUT,optimize=True)
print(OUT)
