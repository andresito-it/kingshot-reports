"""Stamp the event date on an EMPTY cover (no date written on it).
Font: DejaVu Serif Bold, gold gradient, dark brown outline, soft shadow.
usage (python):  stamp(src, "November 8, 2026", out, cx, cy, width)   # pixels of the image passed in
usage (shell):   python3 stamp.py cover.png "November 8, 2026" out.png 592 1628 508
cx, cy = centre of the text; width = text width. Leave an empty band on your cover where the date goes,
then try a few values on a test image until it sits right, and save them in kit.json ("cover_stamp").
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
F='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
def stamp(src,text,out,cx,cy,width,stroke=4.2,K=4):
    base=Image.open(src).convert('RGB'); s=width/488.0   # stroke/shadow tuned at width 488
    f=ImageFont.truetype(F,100*K); bb=f.getbbox(text); sc=width*K/(bb[2]-bb[0])
    f=ImageFont.truetype(F,int(100*K*sc)); bb=f.getbbox(text)
    tw,th=bb[2]-bb[0],bb[3]-bb[1]; pad=20*K; W,H=tw+2*pad,th+2*pad
    mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).text((pad-bb[0],pad-bb[1]),text,font=f,fill=255)
    st=Image.new('L',(W,H),0); ImageDraw.Draw(st).text((pad-bb[0],pad-bb[1]),text,font=f,fill=255,stroke_width=int(stroke*s*K),stroke_fill=255)
    ys=np.linspace(0,1,H)[:,None]
    c0=np.array([255,243,140]);c1=np.array([252,214,80]);c2=np.array([238,168,38])
    top=c0*(1-np.clip(ys*2,0,1))[...,None]+c1*np.clip(ys*2,0,1)[...,None]
    bot=c1*(1-np.clip(ys*2-1,0,1))[...,None]+c2*np.clip(ys*2-1,0,1)[...,None]
    g=np.where((ys<0.5)[...,None],top,bot)*np.ones((1,W,1))
    layer=Image.composite(Image.fromarray(g.astype('uint8')),Image.new('RGB',(W,H),(94,48,14)),mask)
    sh=st.filter(ImageFilter.GaussianBlur(3*s*K)).point(lambda v:int(v*0.45))
    d=lambda im: im.resize((W//K,H//K),Image.LANCZOS)
    px,py=int(cx-W//K/2),int(cy-H//K/2)
    base.paste(Image.new('RGB',(W//K,H//K),(90,50,20)),(px+int(2*s),py+int(3*s)),d(sh))
    base.paste(d(layer),(px,py),d(st)); base.save(out); return base
if __name__=='__main__':
    import sys; stamp(sys.argv[1],sys.argv[2],sys.argv[3],*map(float,sys.argv[4:7]))
