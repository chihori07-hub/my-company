import numpy as np
from PIL import Image, ImageDraw, ImageFilter
SRC='/tmp/claude-0/-home-user-my-company/1c98998d-01e4-5d55-ae91-879c8f82501a/images/91.webp'
OUT='/home/user/my-company/.company/marketing/campaigns/2026-11-launch/lp-images/LP_特別動画_タブレット_1080.png'
W,H=1080,868
a=np.linspace(0,1,H)[:,None,None]
bg=np.repeat((np.array((248,251,255))*(1-a)+np.array((236,243,251))*a),W,axis=1).astype(np.uint8)
cv=Image.fromarray(bg).convert('RGBA')
scr=Image.open(SRC).convert('RGB').crop((38,32,1965,1115))
SW=880; SH=round(SW*scr.height/scr.width)
scr=scr.resize((SW,SH),Image.LANCZOS)
B=26  # bezel
TW,TH=SW+2*B,SH+2*B
tx=(W-TW)//2; ty=(H-TH)//2+20
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((tx+6,ty+22,tx+TW+6,ty+TH+22),44,fill=(25,45,85,95))
cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
d=ImageDraw.Draw(cv)
d.rounded_rectangle((tx-3,ty-3,tx+TW+3,ty+TH+3),46,fill=(120,124,132))   # metal edge
d.rounded_rectangle((tx,ty,tx+TW,ty+TH),42,fill=(22,22,26))             # bezel
d.ellipse((tx+TW//2-5,ty+B//2-5,tx+TW//2+5,ty+B//2+5),fill=(55,58,66))  # camera
m=Image.new('L',(SW,SH),0); ImageDraw.Draw(m).rounded_rectangle((0,0,SW-1,SH-1),10,fill=255)
cv.paste(scr,(tx+B,ty+B),m)
gl=Image.new('RGBA',(SW,SH),(0,0,0,0)); gd=ImageDraw.Draw(gl)
gd.polygon([(0,0),(SW*0.45,0),(SW*0.25,SH),(0,SH)],fill=(255,255,255,14))
cv.alpha_composite(gl,(tx+B,ty+B))
cv.convert('RGB').save(OUT,optimize=True); print(OUT)
