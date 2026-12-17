import numpy as np
from PIL import Image, ImageDraw, ImageFont
NAVY=(11,31,58); NAVY2=(30,58,95); GOLD=(201,162,39); WHITE=(255,255,255)
F='/home/claude/fonts/'
def pf(sz,w=600,it=False): return ImageFont.truetype(F+f'playfair-display-latin-{w}-{"italic" if it else "normal"}.ttf',sz)
def inter(sz,w='SemiBold'): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',sz)
def tracked(d,xy,text,font,fill,track=0.18,anchor='l'):
    x,y=xy; sp=font.size*track
    ws=[d.textlength(c,font=font) for c in text]; tot=sum(ws)+sp*(len(text)-1)
    if anchor=='r': x-=tot
    for c,w in zip(text,ws): d.text((x,y),c,font=font,fill=fill); x+=w+sp
def smooth(t): t=np.clip(t,0,1); return t*t*(3-2*t)
W,H=1080,1350
yy,xx=np.ogrid[:H,:W]; a=np.zeros((H,W,3),np.float32)+NAVY
for cx,cy,r,col,amt in [(800,300,640,NAVY2,0.95),(800,240,300,(60,95,140),0.35)]:
    m=np.clip(1-np.sqrt((xx-cx)**2+(yy-cy)**2)/r,0,1)**2*amt; a=a*(1-m[...,None])+np.array(col)*m[...,None]
bg=Image.fromarray(a.astype(np.uint8)).convert('RGBA')
ph=Image.open('assets/bispo_pulpito_recorte_tratado.png').convert('RGBA')
h=1150; ph=ph.resize((round(ph.width*h/ph.height),h),Image.LANCZOS)
bg.alpha_composite(ph,(60,110))
xs=np.arange(W)/W; ys=np.arange(H)[:,None]/H
al=smooth((0.58-xs)/0.26)[None,:]*0.93*np.ones((H,1))
al=np.maximum(al,smooth((ys-0.78)/0.13)); al=np.maximum(al,smooth((0.08-ys)/0.08)*0.5)
arr=np.zeros((H,W,4),np.uint8); arr[...,:3]=NAVY; arr[...,3]=(np.clip(al,0,1)*255).astype(np.uint8)
bg.alpha_composite(Image.fromarray(arr,'RGBA'))
d=ImageDraw.Draw(bg); X=84
tracked(d,(X,262),'REFLEXÃO  ◆  MARCOS 8.36',inter(21),GOLD)
d.rectangle([X,306,X+48,308],fill=GOLD)
t=pf(62); ti=pf(62,600,True); y=334
for ln in [[('O maior',0)],[('fracasso',1),(' é ter',0)],[('sucesso em coisas',0)],[('que nos afastam',0)],[('de Deus.',0)]]:
    x=X
    for s,it in ln:
        f=ti if it else t; d.text((x,y),s,font=f,fill=GOLD if it else WHITE); x+=d.textlength(s,font=f)
    y+=78
y+=30; sub=pf(31,400,True)
for ln in ['“Que aproveita ao homem','ganhar o mundo inteiro e','perder a sua alma?”']:
    d.text((X,y),ln,font=sub,fill=(255,255,255,215)); y+=44
tracked(d,(X,y+14),'MARCOS 8.36 · ARA',inter(18),GOLD)
d.rectangle([X,1262,W-X,1263],fill=GOLD)
tracked(d,(X,1284),'@GEORGELIMAOFICIAL',inter(19),(255,255,255,200))
tracked(d,(W-X,1284),'BISPO GEORGE LIMA',inter(19),GOLD,anchor='r')
bg.convert('RGB').save('posts/post_maior_fracasso.jpg',quality=94)
