# Artes do Culto de Missões (20/12/2026): foto como fundo, padrão Editorial Clássico
import sys,os,re,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from missoes_dados import D
U='/mnt/user-data/uploads/'; F='/home/claude/fonts/'; O='/home/claude/out/'
NAVY=(11,31,58); GOLD=(201,162,39); WHITE=(255,255,255); PAPER=(247,244,238)
W=1080
def pf(s,w=600,it=False): return ImageFont.truetype(F+f'playfair-display-latin-{w}-{"italic" if it else "normal"}.ttf',s)
def inter(s,w='SemiBold'): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
def grade(img):
    a=np.asarray(img).astype(np.float32)/255
    p=np.percentile(a.mean(2),85); a=np.clip(a*np.clip(.84/p,.9,1.25),0,1)
    a=a**.92  # abre meios-tons (pele)
    a=a+0.10*(a-0.5)*(1-np.abs(2*a-1))*2
    l=(a@np.array([.299,.587,.114],np.float32))[...,None]
    a=l+(a-l)*0.86
    sh=np.clip(1-l*1.6,0,1); hi=np.clip((l-.55)/.45,0,1)
    a=a*(1-.30*sh)+np.array([.08,.20,.42],np.float32)*.30*sh
    a=a*(1-.16*hi)+a*np.array([.80,.88,1.0],np.float32)*.16*hi
    a=a*(1-.06*hi)   # segura o branco da parede
    return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.4,70,2))
def tl(d,t,f,tr): return sum(d.textlength(c,font=f) for c in t)+f.size*tr*(len(t)-1)
def tracked(d,x,y,t,f,fill,tr=.18,an='l'):
    w=tl(d,t,f,tr); x={'l':x,'c':x-w/2,'r':x-w}[an]
    for c in t: d.text((x,y),c,font=f,fill=fill); x+=d.textlength(c,font=f)+f.size*tr
def wrap(d,t,f,m):
    L=[];c=''
    for w in t.split():
        n=(c+' '+w).strip()
        if d.textlength(n,font=f)<=m: c=n
        else: L.append(c);c=w
    L.append(c); return L
def balanced(d,t,f,m):
    n=len(wrap(d,t,f,m)); w=m
    while w>300 and len(wrap(d,t,f,w-15))==n: w-=15
    return wrap(d,t,f,w)
def segs(line,s,col):
    r=[]
    for i,p in enumerate(line.split('*')):
        if p: r.append((p,pf(s,600,i%2==1),GOLD if i%2 else col))
    return r
def mk(item,story):
    n,ph,(cx,cy,s),lay,tag,title,verse,ref,_,_=item
    H=1920 if story else 1350
    im=Image.open(U+ph+'-image.jpg').convert('RGB')
    fy=700 if story else 430
    if ph=='eb758499': fy=760 if story else 440
    if ph=='c4e8bb5c': fy=620 if story else 470
    if ph=='0b0906af': fy=760 if story else 520
    if story and ph not in('eb758499',): s*=1.12
    s=max(s,W/im.width,fy/cy)
    pw,phh=round(im.width*s),round(im.height*s)
    ox=min(0,max(W-pw,round(W/2-cx*s))); oy=min(0,round(fy-cy*s))
    im=grade(im.resize((pw,phh),Image.LANCZOS).crop((-ox,-oy,-ox+W,min(phh,-oy+H))))
    c=Image.new('RGB',(W,H),NAVY); c.paste(im,(0,0))
    d0=ImageDraw.Draw(c)
    bottom=1590 if story else 1212
    # medidas
    card=lay=='P'; cen=lay=='C'
    mw=W-(260 if card else 144)
    ts=90
    while max(sum(d0.textlength(p,font=f) for p,f,_ in segs(l,ts,WHITE)) for l in title)>mw: ts-=2
    vf=pf(42 if story else 40,500,True); vl=balanced(d0,'“'+verse+'”',vf,mw if not cen else 920)
    th=ts*1.16
    hb=47+16+th*len(title)+30+vf.size*1.42*len(vl)+14+24
    top=bottom-hb-(10 if card else 0)
    base=NAVY
    # degradês
    g=np.zeros((H,W,4),np.uint8); g[...,:3]=NAVY
    y=np.arange(H,dtype=np.float32)
    t0,t1=(top-230,top+20) if not card else (top-60,H-60)
    k=np.clip((y-t0)/(t1-t0),0,1); a=k*k*(3-2*k)*(.95 if not card else .85)
    a=np.maximum(a,np.clip(1-y/(260 if story else 170),0,1)*.6)
    pb=oy+phh  # fim da foto
    if pb<H: a=np.maximum(a,np.clip((y-(pb-260))/260,0,1))
    g[...,3]=(np.clip(a,0,1)*255).astype(np.uint8)[:,None]
    c.paste(Image.fromarray(g,'RGBA'),(0,0),Image.fromarray(g[...,3]))
    col,vc=WHITE,(226,232,240)
    if card:
        x0,y0,x1,y1=72,int(top-44),W-72,int(top+hb+44)
        shd=Image.new('L',(W,H),0); ImageDraw.Draw(shd).rounded_rectangle((x0,y0+18,x1,y1+18),18,fill=150)
        shd=shd.resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(8)).resize((W,H))
        c.paste((4,12,26),(0,0),shd)
        d=ImageDraw.Draw(c); d.rounded_rectangle((x0,y0,x1,y1),18,fill=PAPER)
        d.rounded_rectangle((x0+12,y0+12,x1-12,y1-12),10,outline=GOLD,width=2)
        col,vc=NAVY,(52,68,92)
    d=ImageDraw.Draw(c)
    X=W/2 if cen else (130 if card else 72); an='c' if cen else 'l'
    gold=(158,122,20) if card else GOLD
    y=top; tracked(d,X,y,tag,inter(21),gold,.2,an); y+=47
    d.line([(X-24,y),(X+24,y)] if cen else [(X,y),(X+48,y)],fill=GOLD,width=3); y+=16
    for l in title:
        S=segs(l,ts,col); w=sum(d.textlength(p,font=f) for p,f,_ in S); x=X-w/2 if cen else X
        for p,f,cc in S:
            d.text((x,y),p,font=f,fill=gold if cc==GOLD else cc); x+=d.textlength(p,font=f)
        y+=th
    y+=30
    for l in vl: d.text((X,y),l,font=vf,fill=vc,anchor='ma' if cen else 'la'); y+=vf.size*1.42
    y+=14; tracked(d,X,y,ref+'  ·  ARA',inter(20),gold,.18,an)
    fl=1680 if story else 1272
    if not card or story: d.line([(0,fl),(W,fl)],fill=GOLD,width=2)
    tracked(d,72,fl+22,'@GEORGELIMAOFICIAL',inter(19),WHITE,.14)
    tracked(d,W-72,fl+22,'BISPO GEORGE LIMA',inter(19),GOLD,.14,'r')
    os.makedirs(O,exist_ok=True)
    c.save(f'{O}{n:02d}_missoes_{"story" if story else "feed"}.jpg',quality=93,subsampling=0)
ns=[int(x) for x in sys.argv[1:]] or [i[0] for i in D]
for it in D:
    if it[0] in ns: mk(it,False); mk(it,True)
for k,(w,h) in {'feed':(432,540),'story':(324,576)}.items():
    for b in range(2):
        s=Image.new('RGB',(w*5,h*2))
        for j in range(10):
            p=f'{O}{b*10+j+1:02d}_missoes_{k}.jpg'
            if os.path.exists(p): s.paste(Image.open(p).resize((w,h),Image.LANCZOS),(j%5*w,j//5*h))
        s.save(f'/home/claude/m/{k}{b}.jpg',quality=88)
