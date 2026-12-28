"""Combatants page: who signed up, in two blocks: "Combatants: n/30" (Join) and "Substitutes: n/10".

Each block goes R5 -> R1 and by power; every rank header counts only the cards of its block.
"No engagements" players are left out. The cards and rank headers are cut from your own screenshots.

usage:  python3 combatants.py combatants.json

combatants.json:
  {"title": "Tri-Alliance", "dir": "/path/", "out_prefix": "Tri-Alliance_Clash", "suffix": "Nov28", "outdir": "out",
   "rank_totals": [1, 8, 60, 5, 10],        members per rank R5..R1 = the y of every x/y header
   "max": [30, 10],                          combatants, substitutes
   "legions": {"1": {"files": ["a.png", ...], "join": 23, "sub": 2}, "2": {...}}}
files = "Legion N Combatants" screenshots from TOP TO BOTTOM, with the five rank headers visible (also the 0/x ones);
join / sub = the numbers the game shows: the script stops if the cards found do not match.
Optional per legion: "to_rank": {"exact power": 3} shows that card in another rank.
Writes L<N>_page.png (last page of the battle PDF), L<N>_preview.png and a PDF per legion. iPhone 1170 x 2532.
"""
import json, os, re, sys
import numpy as np, pytesseract
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas

CREDIT = 'kingshot-reports by andresito-it'
ABOUT = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'
Y0, Y1, X0, X1 = 1093, 1890, 62, 1108; H = Y1 - Y0; W = X1 - X0; BG = (235, 232, 223)
FONT = next((f for f in ('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(f)))


def text(im, xy, t, size, anchor='mm', fill=(255, 255, 255), stroke=(94, 62, 38), sw=3):
    ImageDraw.Draw(im).text(xy, t, font=ImageFont.truetype(FONT, size), fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke)


def bar(label):                             # block title, drawn here (no game art)
    S = 4; im = Image.new('RGB', (W * S, 96 * S), BG)
    ImageDraw.Draw(im).rounded_rectangle((20 * S, 2 * S, (W - 20) * S, 94 * S), 28 * S, fill=(216, 176, 122))
    im = im.resize((W, 96), Image.LANCZOS); text(im, (W // 2, 48), label, 40); return np.array(im)


def header(crop, label):                    # the rank header of the screenshot with the count of this block
    c = crop.copy()
    if ((c[..., 1].astype(int) - c[..., 0] > 80)[:, 712:768]).any(): c[:, 712:768] = c[:, 700:701]      # green "you are here" pin
    white = (c[:, 820:900].min(2) > 225).any(1); y = int(np.nonzero(white)[0].mean()) if white.any() else len(c) // 2
    c[:, 815:946] = c[:, 947:948]; im = Image.fromarray(c); text(im, (824, y), label, 38, 'lm'); return np.array(im)


def read(files, folder):
    ims=[np.array(Image.open(os.path.join(folder, f)).convert('RGB')) for f in files]
    for f,im in zip(files,ims):
        if im.shape[:2]!=(2532,1170): raise SystemExit(f'{f}: {im.shape[1]} x {im.shape[0]}. run fit_screen.py on it first (SKILL.md, "Other phones")')
    ss=[im[Y0:Y1,X0:X1] for im in ims]; pos=[0]
    for f,a,b in zip(files[1:],ss,ss[1:]):
        a16,b16=a[:,200:].astype(np.int16),b[:,200:].astype(np.int16)      # avatars are animated: compare from x=200
        c=sorted((float(np.abs(a16[d:]-b16[:H-d]).mean()),d) for d in range(40,H-20)); pos.append(pos[-1]+c[0][1])
        print('  ',f,'offset',c[0][1],'diff',round(c[0][0],2),'overlap',H-c[0][1],'' if c[0][0]<2.5 else '  <-- CHECK THIS JOIN')
    T=pos[-1]+H; out=np.zeros((T,W,3),np.uint8)
    for p,s in list(zip(pos,ss))[::-1]: out[p:p+H]=s
    o=out.astype(np.int16); bg=np.median(o[:,5:12].reshape(-1,3),axis=0); plain=(np.abs(o[:,300:988]-bg).max(2)<=8).all(1)
    segs=[];s=None
    for y in range(T+1):
        q=y==T or plain[y]
        if not q and s is None: s=y
        if q and s is not None:
            if y-s>20: segs.append((s,y))
            s=None
    items=[]
    for i,(a,b) in enumerate(segs):
        up=max(0,min(9,a-(segs[i-1][1] if i else 0)-2)) if a else 0
        k=next((k for k,p in enumerate(pos) if p<=a-up and b+4<=p+H),None)   # prefer one screenshot that holds the whole card
        crop=(ss[k][a-up-pos[k]:b+4-pos[k]] if k is not None else out[a-up:b+4]).copy()
        kind='H' if 80<b-a<120 else 'C' if 185<b-a<205 else '?'
        if kind=='?': print('   !! odd block',a,b,'height',b-a,'(row cut by an edge?)')
        items.append(dict(crop=crop,up=up,h=b-a,kind=kind))
    return items
def power(it):
    c=Image.fromarray(it['crop'][it['up']+100:it['up']+160,246:560]).convert('L'); c=c.resize((c.width*3,c.height*3),Image.LANCZOS)
    return int(re.sub(r'\D','',pytesseract.image_to_string(c,config='--psm 7 -c tessedit_char_whitelist=0123456789,')) or 0)
def is_join(it):
    z=it['crop'][it['up']+60:it['up']+140,880:1000].astype(int); return ((z[...,1]-z[...,0]>60)&(z[...,1]-z[...,2]>30)).sum()>60
def legion(n,L,cfg):
    print('Legion',n); items=read(L['files'], cfg.get('dir', '')); heads=[];rk=-1;cards=[]
    for it in items:
        if it['kind']=='H': rk+=1;heads.append(it)
        elif it['kind']=='C': cards.append(dict(it,rank=rk,pw=power(it),join=is_join(it)))
    if len(heads)!=5: print('   !! rank headers seen:',len(heads),'(must be 5)')
    for c in cards:
        for p, r in L.get('to_rank', {}).items():
            if re.sub(r'\D', '', p) == str(c['pw']): c['rank'] = 5 - r
    nj=sum(c['join'] for c in cards);ns=len(cards)-nj
    print(f'   join {nj} (game {L["join"]})  substitutes {ns} (game {L["sub"]})')
    assert (nj,ns)==(L['join'],L['sub']),'counts do not match the game: missing screenshot or wrong status'
    seq=[]
    for kind,flag,num,mx in(('combatants',True,nj,cfg['max'][0]),('substitutes',False,ns,cfg['max'][1])):
        if not num: continue
        seq.append((bar(f'{kind.capitalize()}: {num}/{mx}'),0,96,'S'))
        for r in range(5):
            g=sorted([c for c in cards if c['rank']==r and c['join']==flag],key=lambda c:-c['pw'])
            if not g: continue
            h=heads[r]; t=f'{len(g)}/{cfg["rank_totals"][r]}'; seq.append((header(h['crop'],t),h['up'],h['h'],'H'))
            print('  ',kind,f'R{5-r}',t,[f'{c["pw"]:,}' for c in g]); seq+= [(c['crop'],c['up'],c['h'],'C') for c in g]
    y=105;at=[];p=None
    for s in seq:
        y+=0 if p is None else 34 if s[3]=='S' else 14 if p=='S' else 8 if p=='H' else 14; at.append(y); y+=s[2]; p=s[3]
    pg=Image.new('RGB',(W,y+40),BG)
    for s,yy in zip(seq,at): pg.paste(Image.fromarray(s[0]),(0,yy-s[1]))
    title=f'Legion {n} ({cfg["title"]}) - Active Combatants (Join/Substitute only)'; dr=ImageDraw.Draw(pg);z=34
    while dr.textlength(title,font=ImageFont.truetype(FONT,z))>W-70: z-=1
    f=ImageFont.truetype(FONT,z); dr.text(((W-dr.textlength(title,font=f))/2,(105-z*1.3)/2-4),title,font=f,fill=(98,64,38))
    pg.save(f'L{n}_page.png'); pg.save('_t.jpg',quality=93,subsampling=0); os.makedirs(cfg['outdir'],exist_ok=True)
    out=f'{cfg["outdir"]}/{cfg["out_prefix"]}_Legion{n}_Active_Combatants_{cfg["suffix"]}.pdf'
    c=canvas.Canvas(out,pagesize=(W/2,pg.height/2));c.setTitle(title);c.setAuthor(CREDIT);c.setCreator(CREDIT);c.setProducer(CREDIT);c.setSubject(ABOUT);c.drawImage('_t.jpg',0,0,W/2,pg.height/2);c.save();os.remove('_t.jpg')
    k=-(-pg.height//3);sh=Image.new('RGB',(W*3,k))
    for i in range(3): sh.paste(pg.crop((0,i*k,W,min(pg.height,i*k+k))),(i*W,0))
    sh.resize((sh.width*2//3,k*2//3)).save(f'L{n}_preview.png'); print('  ',out,pg.size)
if __name__=='__main__':
    cfg=json.load(open(sys.argv[1]))
    for n,L in cfg['legions'].items(): legion(n,L,cfg)
