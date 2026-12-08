import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1350
NAVY=(11,31,58); NAVY2=(30,58,95); GOLD=(201,162,39); WHITE=(255,255,255)
F='/home/claude/fonts/'
def pf(sz,w=600,it=False): return ImageFont.truetype(F+f'playfair-display-latin-{w}-{"italic" if it else "normal"}.ttf',sz)
def inter(sz,w='SemiBold'): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',sz)
def tracked(d,xy,text,font,fill,track=0.16,anchor='l'):
    x,y=xy; sp=font.size*track
    ws=[d.textlength(c,font=font) for c in text]; tot=sum(ws)+sp*(len(text)-1)
    if anchor=='r': x-=tot
    for c,w in zip(text,ws): d.text((x,y),c,font=font,fill=fill); x+=w+sp

bg=Image.new('RGB',(W,H),NAVY)
# brilho azul-médio atrás da cabeça
y,x=np.ogrid[:H,:W]
def glow(cx,cy,r,col,amt):
    global bg
    d=np.sqrt((x-cx)**2+(y-cy)**2)/r; m=np.clip(1-d,0,1)**2*amt
    a=np.asarray(bg).astype(np.float32); a=a*(1-m[...,None])+np.array(col)*m[...,None]
    bg=Image.fromarray(a.astype(np.uint8))
glow(640,260,620,NAVY2,0.95)
glow(660,200,300,(60,95,140),0.35)
bg=bg.convert('RGBA')

ph=Image.open('/home/claude/posts-instagram/assets/bispo_pulpito_recorte_tratado.png').convert('RGBA')
s=980/ph.height; ph=ph.resize((round(ph.width*s),980),Image.LANCZOS)
ox,oy=-20,30
bg.alpha_composite(ph,(ox,oy))

# degradês: topo e para o marinho embaixo
def vgrad(y0,y1,a0,a1):
    h=y1-y0; a=np.linspace(a0,a1,h)
    a=a*a*(3-2*a) if a1>a0 else a
    arr=np.zeros((h,W,4),np.uint8); arr[...,:3]=NAVY; arr[...,3]=(np.clip(a,0,1)*255)[:,None]
    return Image.fromarray(arr,'RGBA')
bg.alpha_composite(vgrad(0,140,0.55,0.0),(0,0))
bg.alpha_composite(vgrad(560,900,0.0,1.0),(0,560))
bg.alpha_composite(Image.new('RGBA',(W,H-900),NAVY+(255,)),(0,900))
# vinheta lateral
v=np.zeros((H,W,4),np.uint8); v[...,:3]=NAVY
dx=np.abs(np.arange(W)-W/2)/(W/2); v[...,3]=(np.clip(dx-0.55,0,1)/0.45*170).astype(np.uint8)[None,:]
bg.alpha_composite(Image.fromarray(v,'RGBA'))

d=ImageDraw.Draw(bg)
X=84
tracked(d,(X,742),'REFLEXÃO  ◆  JONAS 1.3',inter(21),GOLD,0.18)
d.rectangle([X,786,X+48,788],fill=GOLD)
t=pf(66,600); ti=pf(66,600,True)
yy=816; lh=84
d.text((X,yy),'Pede direção a Deus,',font=t,fill=WHITE); yy+=lh
d.text((X,yy),'mas já comprou a passagem',font=t,fill=WHITE); yy+=lh
d.text((X,yy),'pra ',font=t,fill=WHITE)
xw=X+d.textlength('pra ',font=t)
d.text((xw,yy),'Társis',font=ti,fill=GOLD)
d.text((xw+d.textlength('Társis',font=ti),yy),'.',font=t,fill=WHITE); yy+=lh+30
sub=pf(40,400,True)
d.text((X,yy),'E ainda quer que Ele abençoe a viagem.',font=sub,fill=(255,255,255,215))

# rodapé
d.rectangle([X,1262,W-X,1263],fill=GOLD)
tracked(d,(X,1284),'@GEORGELIMAOFICIAL',inter(19),(255,255,255,200),0.18)
tracked(d,(W-X,1284),'BISPO GEORGE LIMA',inter(19),GOLD,0.18,anchor='r')

bg.convert('RGB').save('/home/claude/posts-instagram/posts/post_tarsis_1.jpg',quality=94)
