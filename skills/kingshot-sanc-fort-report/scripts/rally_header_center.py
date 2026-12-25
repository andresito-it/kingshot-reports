import numpy as np, sys
from PIL import Image
def fix(path,out):
    A=np.asarray(Image.open(path).convert('RGB')).copy(); Ai=A.astype(int)
    x=1100; white=Ai[400,385]
    col=Ai[200:800,x]; isw=np.abs(col-white).max(1)<8
    runs=[];st=None
    for i,w in enumerate(isw):
        if not w and st is None: st=i
        if w and st is not None: runs.append((st+200,i+199)); st=None
    runs=[r for r in runs if r[1]-r[0]>100]
    (b1t,b1b),(b2t,b2b)=runs[0],runs[1]
    row=Ai[(b1t+b1b)//2]; xs=np.where(np.abs(row[380:1125]-white).max(1)>=8)[0]+380
    x0,x1=xs.min(),xs.max()
    box=A[b1t-3:b1b+4,x0-3:x1+4].copy()
    A[b1t-3:b2b+4,x0-3:x1+4]=white.astype(np.uint8)
    h=box.shape[0]; top=(b1t+b2b)//2-h//2
    A[top:top+h,x0-3:x1+4]=box
    Image.fromarray(A).save(out); print(path,runs[:2],x0,x1,top,white)
for a in sys.argv[1:]: fix(a,a.replace('.png','_h.png'))
