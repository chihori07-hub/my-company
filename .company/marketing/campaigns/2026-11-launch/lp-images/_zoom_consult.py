import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
n=sys.argv[1]; out=sys.argv[2]
src=Image.open(f'/tmp/claude-0/-home-user-my-company/1c98998d-01e4-5d55-ae91-879c8f82501a/images/{n}.webp').convert('RGB')
H0=1100; W0=round(H0*1080/868)
cx=1060
img=src.crop((cx-W0//2,105,cx-W0//2+W0,105+H0)).resize((1080,868),Image.LANCZOS).convert('RGBA')
# zoom-style badge
S=210; R=52; X,Y=70,190
sh=Image.new('RGBA',img.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((X+4,Y+12,X+S+4,Y+S+12),R,fill=(20,40,90,110))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
b=Image.new('RGBA',(S,S),(0,0,0,0)); bd=ImageDraw.Draw(b)
bd.rounded_rectangle((0,0,S-1,S-1),R,fill=(11,92,255))
# camera
cw,ch=92,62; x0=(S-cw-34)//2; y0=46
bd.rounded_rectangle((x0,y0,x0+cw,y0+ch),18,fill='white')
bd.polygon([(x0+cw+6,y0+ch/2-4),(x0+cw+36,y0+8),(x0+cw+36,y0+ch-8),(x0+cw+6,y0+ch/2+4)],fill='white')
f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',58) if __import__('os').path.exists('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf') else ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf',58)
bd.text((S/2,y0+ch+46),'zoom',font=f,fill='white',anchor='mm')
img.alpha_composite(b,(X,Y))
img.convert('RGB').save(out,optimize=True); print(out)
