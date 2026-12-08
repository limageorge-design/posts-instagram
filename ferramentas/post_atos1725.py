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
def wrap(d,text,font,maxw):
    out=[];cur=''
    for w in text.split():
        t=(cur+' '+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: out.append(cur); cur=w
    return out+[cur]
PHOTO=Image.open('/home/claude/posts-instagram/assets/bispo_recorte_biblia_tratado.png').convert('RGBA')

def base(W,H,glows):
    yy,xx=np.ogrid[:H,:W]; a=np.zeros((H,W,3),np.float32)+NAVY
    for cx,cy,r,col,amt in glows:
        m=np.clip(1-np.sqrt((xx-cx)**2+(yy-cy)**2)/r,0,1)**2*amt
        a=a*(1-m[...,None])+np.array(col)*m[...,None]
    return Image.fromarray(a.astype(np.uint8)).convert('RGBA')
def layer(W,H,alpha):  # alpha: HxW array 0..1
    arr=np.zeros((H,W,4),np.uint8); arr[...,:3]=NAVY; arr[...,3]=(np.clip(alpha,0,1)*255).astype(np.uint8)
    return Image.fromarray(arr,'RGBA')
def smooth(t): t=np.clip(t,0,1); return t*t*(3-2*t)

def title_block(d,X,y,lines,t,ti,lh):
    for ln in lines:
        x=X
        for seg,it in ln:
            f=ti if it else t; d.text((x,y),seg,font=f,fill=GOLD if it else WHITE); x+=d.textlength(seg,font=f)
        y+=lh
    return y

def footer(d,W,X,y):
    d.rectangle([X,y,W-X,y+1],fill=GOLD)
    tracked(d,(X,y+22),'@GEORGELIMAOFICIAL',inter(19),(255,255,255,200))
    tracked(d,(W-X,y+22),'BISPO GEORGE LIMA',inter(19),GOLD,anchor='r')

SUB='Se até o fôlego que sustenta minha vida é presente teu.'

# ---------- FEED 1080x1350: foto à direita, texto à esquerda ----------
W,H=1080,1350
bg=base(W,H,[(760,330,640,NAVY2,0.95),(760,260,300,(60,95,140),0.35)])
h=1200; ph=PHOTO.resize((round(PHOTO.width*h/PHOTO.height),h),Image.LANCZOS)
bg.alpha_composite(ph,(360,70))
xs=np.arange(W)/W; ys=np.arange(H)[:,None]/H
al=smooth((0.62-xs)/0.30)[None,:]*0.92*np.ones((H,1))          # degradê lateral esquerdo
al=np.maximum(al,smooth((ys-0.80)/0.12))                          # degradê para o rodapé
al=np.maximum(al,smooth((0.07-ys)/0.07)*0.5)
bg.alpha_composite(layer(W,H,al))
d=ImageDraw.Draw(bg); X=84
tracked(d,(X,300),'ATOS 17.25',inter(21),GOLD)
d.rectangle([X,344,X+48,346],fill=GOLD)
t=pf(60); ti=pf(60,600,True)
y=title_block(d,X,372,[[('Quem sou eu',0)],[('para duvidar',0)],[('dos teus ',0),('planos',1),(',',0)],[('Senhor...',0)]],t,ti,76)
sub=pf(34,400,True); y+=26
for ln in wrap(d,SUB,sub,430): d.text((X,y),ln,font=sub,fill=(255,255,255,220)); y+=48
footer(d,W,X,1262)
bg.convert('RGB').save('/home/claude/posts-instagram/posts/post_atos1725_feed.jpg',quality=94)

# ---------- STORY 1080x1920: foto em cima, texto embaixo ----------
W,H=1080,1920
bg=base(W,H,[(560,520,760,NAVY2,0.95),(560,420,340,(60,95,140),0.35)])
h=1330; ph=PHOTO.resize((round(PHOTO.width*h/PHOTO.height),h),Image.LANCZOS)
bg.alpha_composite(ph,((W-ph.width)//2+40,150))
ys=np.arange(H)[:,None]/H*np.ones((1,W))
al=np.maximum(smooth((ys-0.50)/0.20),smooth((0.10-ys)/0.10)*0.55)
bg.alpha_composite(layer(W,H,al))
d=ImageDraw.Draw(bg); X=84
tracked(d,(X,1150),'ATOS 17.25',inter(23),GOLD)
d.rectangle([X,1196,X+48,1198],fill=GOLD)
t=pf(68); ti=pf(68,600,True)
y=title_block(d,X,1224,[[('Quem sou eu para duvidar',0)],[('dos teus ',0),('planos',1),(', Senhor...',0)]],t,ti,88)
sub=pf(42,400,True); y+=30
for ln in ["Se até o fôlego que sustenta","minha vida é presente teu."]: d.text((X,y),ln,font=sub,fill=(255,255,255,220)); y+=58
footer(d,W,X,1610)
bg.convert('RGB').save('/home/claude/posts-instagram/posts/post_atos1725_story.jpg',quality=94)
