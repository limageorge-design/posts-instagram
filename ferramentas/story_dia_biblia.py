import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
NAVY=(11,31,58); NAVY2=(30,58,95); GOLD=(201,162,39); WHITE=(255,255,255)
F='/home/claude/fonts/'
REPO='/home/claude/limageorge-design/posts-instagram/'
def pf(sz,w=600,it=False): return ImageFont.truetype(F+f'playfair-display-latin-{w}-{"italic" if it else "normal"}.ttf',sz)
def inter(sz,w='SemiBold'): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',sz)
def tracked(d,xy,text,font,fill,track=0.18,anchor='l'):
    x,y=xy; sp=font.size*track
    ws=[d.textlength(c,font=font) for c in text]; tot=sum(ws)+sp*(len(text)-1)
    if anchor=='r': x-=tot
    if anchor=='c': x-=tot/2
    for c,w in zip(text,ws): d.text((x,y),c,font=font,fill=fill); x+=w+sp
def smooth(t): t=np.clip(t,0,1); return t*t*(3-2*t)

W,H=1080,1920
yy,xx=np.ogrid[:H,:W]
a=np.zeros((H,W,3),np.float32)+NAVY
for cx,cy,r,col,amt in [(560,520,780,NAVY2,0.95),(560,430,340,(60,95,140),0.35)]:
    m=np.clip(1-np.sqrt((xx-cx)**2+(yy-cy)**2)/r,0,1)**2*amt
    a=a*(1-m[...,None])+np.array(col)*m[...,None]
bg=Image.fromarray(a.astype(np.uint8)).convert('RGBA')

# foto do Bispo com a Bíblia
PHOTO=Image.open(REPO+'assets/bispo_recorte_biblia_tratado.png').convert('RGBA')
h=1110; ph=PHOTO.resize((round(PHOTO.width*h/PHOTO.height),h),Image.LANCZOS)
px=(W-ph.width)//2+30; py=70
bg.alpha_composite(ph,(px,py))

# luz dourada saindo da Bíblia (screen)
bx,by=px+int(0.57*ph.width), py+int(0.735*h)
arr=np.asarray(bg).astype(np.float32)
d2=np.sqrt(((xx-bx)/1.25)**2+(yy-by)**2)
glow=(np.clip(1-d2/430,0,1)**2.2*0.55)+(np.clip(1-d2/150,0,1)**2*0.35)
col=np.array([233,196,106],np.float32)
rgb=arr[...,:3]; rgb=255-(255-rgb)*(1-glow[...,None]*col/255)
arr[...,:3]=rgb; bg=Image.fromarray(arr.clip(0,255).astype(np.uint8),'RGBA')

# degradês para o marinho (topo e base)
ys=np.arange(H)[:,None]/H*np.ones((1,W))
al=np.maximum(smooth((ys-0.515)/0.085),smooth((0.09-ys)/0.09)*0.55)
lay=np.zeros((H,W,4),np.uint8); lay[...,:3]=NAVY; lay[...,3]=(al*255).astype(np.uint8)
bg.alpha_composite(Image.fromarray(lay,'RGBA'))

# pequenas partículas de luz acima da Bíblia
rng=np.random.default_rng(7)
sp=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sp)
for _ in range(38):
    x=bx+rng.normal(0,170); y=by-abs(rng.normal(0,230))
    r=rng.uniform(1.2,3.6); o=int(rng.uniform(90,220))
    sd.ellipse([x-r,y-r,x+r,y+r],fill=(240,210,130,o))
sp=sp.filter(ImageFilter.GaussianBlur(1.1)); bg.alpha_composite(sp)

d=ImageDraw.Draw(bg); X=84
# etiqueta + filete
tracked(d,(X,1052),'13 DE DEZEMBRO  ·  DIA DA BÍBLIA',inter(23),GOLD)
d.rectangle([X,1098,X+48,1100],fill=GOLD)
# título
t=pf(76); ti=pf(76,600,True); y=1122
for ln in [[('A Palavra que ',0),('ilumina',1)],[('o meu caminho',0)]]:
    x=X
    for seg,it in ln:
        f=ti if it else t; d.text((x,y),seg,font=f,fill=GOLD if it else WHITE); x+=d.textlength(seg,font=f)
    y+=94
# versículo
y+=34
d.rectangle([X,y+6,X+4,y+6+2*56-14],fill=GOLD)
vf=pf(41,400,True)
for ln in ['“Lâmpada para os meus pés é tua palavra,','e luz para o meu caminho.”']:
    d.text((X+30,y),ln,font=vf,fill=(255,255,255,228)); y+=56
y+=14
tracked(d,(X+30,y),'SALMOS 119.105  ·  ACF',inter(21),GOLD)
# chamada para resposta
y+=64
d.rectangle([X,y,W-X,y+1],fill=(201,162,39,150))
y+=30
d.text((X,y),'Qual versículo sustentou você em 2026?',font=inter(35,'SemiBold'),fill=WHITE)
y+=50
d.text((X,y),'Responda este story. Quero orar com você.',font=inter(30,'Regular'),fill=(255,255,255,205))
# assinatura
d.rectangle([X,1676,W-X,1677],fill=GOLD)
tracked(d,(X,1696),'@GEORGELIMAOFICIAL',inter(19),(255,255,255,200))
tracked(d,(W-X,1696),'BISPO GEORGE LIMA',inter(19),GOLD,anchor='r')
out='/home/claude/out/1_story_dia_da_biblia.jpg'
import os; os.makedirs('/home/claude/out',exist_ok=True)
bg.convert('RGB').save(out,quality=94)
print(out)
