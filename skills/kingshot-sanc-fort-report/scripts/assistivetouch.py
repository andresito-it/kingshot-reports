"""Remove the iPhone AssistiveTouch button (translucent circle) from Kingshot screen recordings.
locate(frames) finds the circle centre without a clean reference; fix(frame,cy,cx) inverts the overlay.
TAB = per-radius linear overlay (radius, gain, offset): shown = gain*real + offset, fitted on a real recording."""
import numpy as np, cv2
TAB=[(0,0.5252,73.12),
 (2,0.5249,73.57),
 (4,0.5216,74.97),
 (6,0.5258,74.17),
 (8,0.5362,70.41),
 (10,0.5305,74.27),
 (12,0.5070,75.40),
 (14,0.5381,70.78),
 (16,0.5335,71.74),
 (18,0.5325,71.34),
 (20,0.5209,73.84),
 (22,0.5078,75.42),
 (24,0.4909,78.60),
 (26,0.4925,78.71),
 (28,0.4936,77.66),
 (30,0.4829,79.69),
 (32,0.4816,79.80),
 (34,0.4866,78.45),
 (36,0.4888,77.30),
 (38,0.4881,76.89),
 (40,0.4830,78.15),
 (42,0.4736,71.25),
 (44,0.5934,38.59),
 (46,0.5749,45.35),
 (48,0.5773,44.78),
 (50,0.5682,46.52),
 (52,0.5599,48.45),
 (54,0.5091,55.93),
 (56,0.6287,25.61),
 (58,0.6085,32.92),
 (60,0.5916,36.47),
 (62,0.5649,40.99),
 (64,0.5939,33.63),
 (66,0.6143,23.66),
 (68,0.6238,20.26),
 (70,0.6313,18.52),
 (72,0.6371,17.36),
 (74,0.6336,18.24),
 (76,0.6435,16.05),
 (78,0.6494,15.88),
 (80,0.6561,15.62),
 (82,0.6562,15.90),
 (84,0.6561,16.33),
 (86,0.6536,18.90),
 (88,0.7196,12.64),
 (90,0.8763,-0.21),
 (92,0.9073,12.04),
 (94,0.9072,11.85),
 (96,0.9047,13.46)]
R=100
def _inv(F,cy,cx):
    F=np.pad(F.astype(np.float32),((R,R),(R,R),(0,0)),mode='edge'); cy+=R; cx+=R
    yy,xx=np.mgrid[cy-R:cy+R,cx-R:cx+R]; rr=np.hypot(yy-cy,xx-cx); sub=F[cy-R:cy+R,cx-R:cx+R].copy()
    for r0,a,b in TAB:
        if r0>=90: continue
        m=(rr>=r0)&(rr<r0+2); sub[m]=(sub[m]-b)/a
    return F,sub,rr,cy,cx
def score(F,cy,cx):
    """Lower = more circle-like: after inverting the overlay the three ring edges disappear."""
    _,sub,rr,_,_=_inv(F,cy,cx); g=sub.mean(2); s=0
    for b0 in (43,55,89):
        i=(rr>b0-4)&(rr<b0-1.5); o=(rr>b0+1.5)&(rr<b0+4); s+=abs(g[i].mean()-g[o].mean())
    return s
def raw_edge(F,cy,cx):
    """Ring contrast before inversion (high when a circle is really there)."""
    F=np.pad(F.astype(np.float32),((R,R),(R,R),(0,0)),mode='edge'); cy+=R; cx+=R
    yy,xx=np.mgrid[cy-R:cy+R,cx-R:cx+R]; rr=np.hypot(yy-cy,xx-cx); g=F[cy-R:cy+R,cx-R:cx+R].mean(2); s=0
    for b0 in (43,55,89):
        i=(rr>b0-4)&(rr<b0-1.5); o=(rr>b0+1.5)&(rr<b0+4); s+=abs(g[i].mean()-g[o].mean())
    return s
def locate(frames,W=1170,H=2532):
    """frames: list of RGB arrays of the same recording (different scroll positions help).
    Returns (cy,cx) or None when no button is found. The button always snaps to the left or right edge."""
    best=None
    for cx in (116,W-116):
        for cy in range(150,H-150,8):
            gain=np.mean([raw_edge(f,cy,cx)-score(f,cy,cx) for f in frames])
            if best is None or gain>best[0]: best=(gain,cy,cx)
    g0,cy0,cx0=best
    if g0<20: return None
    best=None
    for cy in range(cy0-10,cy0+11,2):
        for cx in range(cx0-14,cx0+15,2):
            s=np.mean([score(f,cy,cx) for f in frames])
            if best is None or s<best[0]: best=(s,cy,cx)
    return best[1],best[2]
def fix_default(F,cy,cx):
    G,sub,rr,cy2,cx2=_inv(F,cy,cx)
    sub=np.clip(sub,0,255).astype(np.uint8)
    mk=np.zeros(rr.shape,np.uint8)
    for b0,w in ((43,2.5),(55,2.5),(90,3.5)): mk[np.abs(rr-b0)<w]=1
    sub=cv2.inpaint(sub,mk,4,cv2.INPAINT_TELEA)
    G[cy2-R:cy2+R,cx2-R:cx2+R]=sub
    return G[R:-R,R:-R].astype(np.uint8)

# ---- model fitted on the recording itself -------------------------------------------------------------
# The button is  shown = a(r)*real + b(r)  (r = distance to its centre). Its opacity changes (it dims when
# idle), so the table above is only a starting point: fit() measures a(r), b(r) on pixels of this recording
# whose real colour is known (the same rows seen clean in another frame, or a flat background).
RM=98
EDGE=12
def _rr(cy,cx,y0,y1,x0,x1):
    yy,xx=np.mgrid[y0:y1,x0:x1]; return np.hypot(yy-cy,xx-cx)
def default_model():
    a=np.ones(RM+1); b=np.zeros(RM+1)
    for r0,aa,bb in TAB:
        if r0<90: a[r0:r0+2]=aa; b[r0:r0+2]=bb
    a[:2]=a[2]; b[:2]=b[2]
    return dict(a=a,b=b,res=None)
def fit(samples,cy,cx):
    """samples: list of (shown, truth, ok, y0, x0): float patches HxWx3, ok = HxW mask of pixels whose truth
    is reliable, y0/x0 = position of the patch in the frame. Returns dict(a,b,res) with 1-px rings."""
    R_=[];S_=[];T_=[]
    for sh,tr,ok,y0,x0 in samples:
        rr=_rr(cy,cx,y0,y0+sh.shape[0],x0,x0+sh.shape[1]); m=ok&(rr<RM)
        ri=np.floor(rr[m]+0.5).astype(int)
        R_.append(np.repeat(ri,3)); S_.append(sh[m].ravel()); T_.append(tr[m].ravel())
    if not R_: return None
    r=np.concatenate(R_); s=np.concatenate(S_).astype(np.float64); t=np.concatenate(T_).astype(np.float64)
    d=default_model(); a=d['a'].copy(); b=d['b'].copy(); got=np.zeros(RM+1,bool); res=[]; n=0
    for q in range(RM+1):
        m=r==q
        if m.sum()<30 or t[m].std()<12: continue
        tt,ss=t[m],s[m]
        for it in range(3):
            A=np.stack([tt,np.ones_like(tt)],1); co=np.linalg.lstsq(A,ss,rcond=None)[0]; e=ss-A@co
            k=np.abs(e)<=max(2.5*np.median(np.abs(e))*1.48,4)
            if k.sum()<20: break
            tt,ss=tt[k],ss[k]
        if not (0.2<co[0]<1.3): continue
        a[q],b[q]=co; got[q]=True; res.append(np.abs(e).sum()); n+=len(e)
    if got.sum()<40: return None
    idx=np.arange(RM+1)
    for q in idx[~got]:                                   # rings without data: nearest fitted ring
        j=idx[got][np.argmin(np.abs(idx[got]-q))]; a[q],b[q]=a[j],b[j]
    a[:5]=a[5]; b[:5]=b[5]                                # too few pixels near the centre
    return dict(a=a,b=b,res=float(sum(res)/max(n,1)),rings=int(got.sum()))
def fit_centre(samples,cy,cx,search=3):
    """Try centres around (cy,cx); returns (cy,cx,model) with the lowest residual."""
    best=None
    for dy in np.arange(-search,search+0.1,1.0):
        for dx in np.arange(-search,search+0.1,1.0):
            m=fit(samples,cy+dy,cx+dx)
            if m and (best is None or m['res']<best[2]['res']): best=(cy+dy,cx+dx,m)
    if best is None: return None
    cy,cx,_=best
    for dy in (-0.5,0,0.5):
        for dx in (-0.5,0,0.5):
            m=fit(samples,cy+dy,cx+dx)
            if m and m['res']<best[2]['res']: best=(cy+dy,cx+dx,m)
    return best
def invert(F,cy,cx,model):
    """Frame with the button removed using a fitted model (float centre allowed)."""
    H_,W_=F.shape[:2]; y0=max(int(cy)-RM-1,0); y1=min(int(cy)+RM+2,H_); x0=max(int(cx)-RM-1,0); x1=min(int(cx)+RM+2,W_)
    rr=_rr(cy,cx,y0,y1,x0,x1); q=np.clip(np.floor(rr+0.5).astype(int),0,RM); m=rr<RM-0.5
    P=F[y0:y1,x0:x1].astype(np.float32); a=model['a'][q][...,None]; b=model['b'][q][...,None]
    Pf=np.where(m[...,None],(P-b)/a,P)
    # what is left of each ring on this frame (a thin line 1-2 levels off) is measured on the flat areas and removed
    U=np.clip(Pf,0,255).astype(np.uint8); M=cv2.medianBlur(U,21).astype(np.float32); D=Pf-M
    gx=cv2.Sobel(M.mean(2),cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(M.mean(2),cv2.CV_32F,0,1,ksize=3)
    flat=(np.abs(D).max(2)<30)&(np.hypot(gx,gy)<24)&m
    for j in range(RM):
        r_=flat&(q==j)
        if r_.sum()>=15: Pf[m&(q==j)]-=np.median(D[r_],axis=0)
    calm=flat&(np.abs(Pf-M).max(2)<14)&(cv2.erode(flat.astype(np.uint8),np.ones((5,5),np.uint8))>0)
    Pf[calm]=M[calm]                                      # plain areas: no trace at all
    P2=np.clip(Pf,0,255).astype(np.uint8)
    v=np.stack([model['a']*g+model['b'] for g in (60.,128.,220.)]); dv=np.abs(np.diff(v,axis=1)).max(0); edge=np.zeros(RM+2,bool)
    for j in np.where(dv>EDGE)[0]: edge[j:j+2]=True
    mk=(edge[np.clip(q,0,RM+1)]&(rr<RM+1.5)).astype(np.uint8)
    P2=cv2.inpaint(P2,mk,3,cv2.INPAINT_TELEA)
    G=F.copy(); G[y0:y1,x0:x1]=P2; return G
def fix(F,cy,cx,model=None):
    if model is None: return fix_default(F,int(round(cy)),int(round(cx)))
    return invert(F,cy,cx,model)
