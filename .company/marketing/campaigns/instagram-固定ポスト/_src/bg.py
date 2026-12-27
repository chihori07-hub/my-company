import numpy as np, math, random
from PIL import Image
B='/tmp/claude-0/s/252114976088/scratchpad/bn/'
W,H=3240,1440; rng=np.random.default_rng(7)
n=np.zeros((H,W))
for c,a in((3,1),(6,.55),(13,.28),(30,.12),(70,.05)):
    g=rng.random((c+1,int(c*W/H)+1))*255
    n+=a*np.asarray(Image.fromarray(g.astype('uint8')).resize((W,H),Image.BICUBIC),float)/255
n=(n-n.min())/(n.max()-n.min())
x=np.linspace(0,1,W)[None,:];y=np.linspace(0,1,H)[:,None]
d=np.clip(np.clip((n-.38)*1.5,0,1)+.12+.22*y,0,1)
glow=np.exp(-(((x-.5)/.17)**2+((y-.38)/.5)**2)); d*=1-.75*glow
lo=np.array([251,253,255.]);hi=np.array([201,224,247.])
im=lo+(hi-lo)*d[...,None]
def veil(f,depth,s):
    global im
    X=np.arange(W);Y=np.arange(H)[:,None];e=f(X)[None,:]
    t=np.where(Y>e,np.exp(-(Y-e)/depth),0)*s; im=im*(1-t[...,None])+np.array([170,205,240.])*t[...,None]
fs=[lambda X:1130+130*np.sin(X/520+2.2)-X*.05,lambda X:1270+90*np.sin(X/430+.4)-X*.03,lambda X:120+110*np.sin(X/600+3.6)+X*.02]
for f,dp,s in zip(fs,(230,170,200),(.32,.36,.22)): veil(f,dp,s)
Image.fromarray(im.clip(0,255).astype('uint8')).save(B+'bg.png')
def line(f,w,o):
    return '<path d="M'+' L'.join(f'{X} {float(f(X)):.1f}' for X in range(-20,3261,20))+f'" stroke="url(#au)" stroke-width="{w}" opacity="{o}" fill="none"/>'
def leaf(px,py,ang,L):
    w=L*.27
    return f'<g transform="translate({px:.1f} {py:.1f}) rotate({ang:.1f})"><path d="M0 0 C{L*.28} {-w*1.25} {L*.72} {-w} {L} 0 C{L*.72} {w} {L*.28} {w*1.25} 0 0Z" fill="#fff8e6" fill-opacity=".55"/><path d="M0 0 L{L*.8} 0" stroke-width="1.8"/></g>'
def sprig(x0,y0,a,bend,L,seed,k=9,sub=True):
    r=random.Random(seed);o='';pts=[(x0,y0)];X,Y,A=x0,y0,a
    for i in range(40):
        A+=bend/40;X+=L/40*math.cos(math.radians(A));Y+=L/40*math.sin(math.radians(A));pts.append((X,Y))
        if i>5 and i%(40//k)==0:
            s=1 if (i//(40//k))%2 else -1; S=L*(.21-.0022*i)
            if sub and i in(12,20): o+=sprig(X,Y,A+s*44,-s*22,L*.42,seed+i,5,False)
            else: o+=leaf(X,Y,A+s*(46+r.uniform(-6,6)),S)
    o+=leaf(X,Y,A,L*.12)
    return '<path fill="none" d="M'+' L'.join(f'{p:.1f} {q:.1f}' for p,q in pts)+'"/>'+o
s='<svg xmlns="http://www.w3.org/2000/svg" width="3240" height="1440"><defs><linearGradient id="au" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="520" y2="260" spreadMethod="reflect"><stop offset="0" stop-color="#b98a2e"/><stop offset=".5" stop-color="#e6c877"/><stop offset="1" stop-color="#c3963a"/></linearGradient></defs>'
s+=''.join(line(f,w,o) for f,w,o in zip(fs,(4,3,3.5),(.8,.55,.7)))
s+='<g stroke="url(#au)" stroke-width="3.6" stroke-linecap="round">'
s+=sprig(1100,-30,74,-46,430,3)+sprig(2130,-40,118,34,420,11)+sprig(-40,60,-12,-20,430,5,9,False)+sprig(3270,1010,205,38,420,8,9,False)
s+='</g></svg>'
open(B+'deco.svg','w').write(s)
