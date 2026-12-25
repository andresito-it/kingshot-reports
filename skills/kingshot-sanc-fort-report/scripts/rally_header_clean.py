import numpy as np, sys
from PIL import Image
R=np.asarray(Image.open(sys.argv[1]).convert('RGB')).copy(); Ri=R.astype(int)
top=next(y for y in range(0,300) if Ri[y,600].sum()>150)+1
bend=next(y for y in range(top+5,400) if abs(Ri[y,600]-Ri[top+3,600]).max()>25)
bar=R[top+2:bend-2].astype(int); med=np.median(R[top:bend,560:700],axis=1)
nb=(np.abs(bar-med[2:-2,None,:]).max(axis=2)>18); cols=nb.any(axis=0)
runs=[];st=None
for x,c in enumerate(cols):
    if c:
        if st is None: st=x
        last=x
    elif st is not None and x-last>8: runs.append((st,last)); st=None
if st is not None: runs.append((st,last))
tx0,tx1=runs[1]; rows=np.where(nb[:,tx0:tx1+1].any(axis=1))[0]; ty0,ty1=top+2+rows.min(),top+2+rows.max()
title=R[ty0-4:ty1+5,tx0-4:tx1+5].copy(); R[top:bend]=med[:,None,:].astype(np.uint8)
x0=(1170-title.shape[1])//2; R[ty0-4:ty1+5,x0:x0+title.shape[1]]=title
out=R[top:]; Image.fromarray(out).save(sys.argv[2]); print('bar',top,bend,runs,out.shape)
