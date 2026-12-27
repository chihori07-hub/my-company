import numpy as np
from PIL import Image
B='/tmp/claude-0/s/252114976088/scratchpad/bn/'
W,H=3240,1440
x=np.linspace(0,1,W)[None,:];y=np.linspace(0,1,H)[:,None]
g=lambda cx,cy,sx,sy:np.exp(-(((x-cx)/sx)**2+((y-cy)/sy)**2))
d=.20+.42*y**1.6+.38*g(0,1,.32,.6)+.42*g(1,.95,.36,.7)+.22*g(1,0,.25,.5)+.12*g(.02,0,.2,.4)
d*=1-.8*g(.5,.36,.2,.55); d=np.clip(d,0,1)
im=np.array([252,254,255.])+(np.array([188,216,244.])-np.array([252,254,255.]))*d[...,None]
im+=np.random.default_rng(1).normal(0,.8,(H,W,1))
Image.fromarray(im.clip(0,255).astype('uint8')).save(B+'bg.png')
