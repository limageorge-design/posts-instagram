import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
U='/mnt/user-data/uploads/'
P={'trio':'a3458105','gest':'aef5508a','plat':'34a2c70a','tela':'573134b8','aperto':'40b9a896','conversa':'2015aaa7','leitura':'6fa88266'}
W,H=1080,1350
NAVY=(11,31,58); NAVY2=(30,58,95); GOLD=(201,162,39); WHITE=(255,255,255); PAPER=(247,244,238)
F='/home/claude/fonts/'
def pf(sz,w=600,it=False): return ImageFont.truetype(F+f'playfair-display-latin-{w}-{"italic" if it else "normal"}.ttf',sz)
def inter(sz,w='Medium'): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',sz)

def grade(img):
    a=np.asarray(img.convert('RGB')).astype(np.float32)/255
    # leve contraste (curva S)
    a=a+0.10*(a-0.5)*(1-np.abs(2*a-1))*2
    lum=(0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2])[...,None]
    # dessatura um pouco
    a=lum+(a-lum)*0.88
    # split tone: sombras azul-marinho, luzes levemente quentes
    sh=np.clip(1-lum*1.6,0,1); hi=np.clip((lum-0.55)/0.45,0,1)
    blue=np.array([0.08,0.20,0.42]); warm=np.array([1.0,0.93,0.80])
    a=a*(1-0.30*sh)+blue*0.30*sh
    a=a*(1-0.10*hi)+a*warm*0.10*hi
    # banho azul geral bem sutil
    a=a*0.92+np.array([0.04,0.10,0.20])*0.08*(1-lum)+a*0.08*np.array([0.92,0.98,1.06])*lum
    a=np.clip(a,0,1)
    out=Image.fromarray((a*255).astype(np.uint8))
    out=out.filter(ImageFilter.UnsharpMask(radius=1.4,percent=70,threshold=2))
    return out

def load(k,scale_h=None,scale_w=None):
    im=Image.open(U+P[k]+'-image.jpg').convert('RGB')
    if scale_h: s=scale_h/im.height
    else: s=scale_w/im.width
    im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    return grade(im)

def vgrad(h,top_alpha,bot_alpha,color=NAVY):
    a=np.linspace(top_alpha,bot_alpha,h)
    a=a**1.0
    arr=np.zeros((h,W,4),np.uint8); arr[...,:3]=color; arr[...,3]=(a*255)[:,None]
    return Image.fromarray(arr,'RGBA')

def vignette(im,strength=0.35):
    w,h=im.size; y,x=np.ogrid[:h,:w]
    d=np.sqrt(((x-w/2)/(w/2))**2+((y-h/2)/(h/2))**2)/1.41
    m=np.clip(d,0,1)**2*strength
    a=np.asarray(im).astype(np.float32)
    a=a*(1-m[...,None])+np.array(NAVY)*m[...,None]
    return Image.fromarray(a.astype(np.uint8))

def tracked(d,xy,text,font,fill,track=0.16,anchor='l'):
    x,y=xy; sp=font.size*track
    widths=[d.textlength(c,font=font) for c in text]; total=sum(widths)+sp*(len(text)-1)
    if anchor=='c': x-=total/2
    for c,w in zip(text,widths):
        d.text((x,y),c,font=font,fill=fill); x+=w+sp
    return total

def rich(d,x,y,segs,anchor='l'):
    # segs: list of (text,font,color)
    total=sum(d.textlength(t,font=f) for t,f,c in segs)
    if anchor=='c': x-=total/2
    for t,f,c in segs:
        d.text((x,y),t,font=f,fill=c); x+=d.textlength(t,font=f)

def wrap(d,text,font,maxw):
    words=text.split(); lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines

def para(d,x,y,text,font,fill,maxw,lh=1.45,anchor='l'):
    for ln in wrap(d,text,font,maxw):
        if anchor=='c': d.text((x,y),ln,font=font,fill=fill,anchor='ma')
        else: d.text((x,y),ln,font=font,fill=fill)
        y+=font.size*lh
    return y

def footer(d,n,total=6,arrow=True):
    # filete panorâmico contínuo (atravessa todas as lâminas)
    d.line([(0,1262),(W,1262)],fill=GOLD,width=2)
    f=inter(19,'SemiBold')
    tracked(d,(72,1286),'@GEORGELIMAOFICIAL',f,(255,255,255,200),0.14)
    txt=f'{n:02d} / {total:02d}'+('   ARRASTE →' if arrow else '')
    tw=tracked(ImageDraw.Draw(Image.new('RGB',(10,10))),(0,0),txt,f,GOLD,0.14)
    tracked(d,(W-72-tw,1286),txt,f,GOLD,0.14)

def base():
    return Image.new('RGB',(W,H),NAVY)

def place_photo(canvas,ph,x_off,y=0,fade_from=None,fade_to=None,top_fade=None):
    crop=ph.crop((x_off,0,x_off+W,ph.height))
    canvas.paste(crop,(0,y))
    if fade_from is not None:
        g=vgrad(fade_to-fade_from,0,1); canvas.paste(g,(0,fade_from),g)
        if fade_to<y+ph.height:
            canvas.paste(Image.new('RGB',(W,y+ph.height-fade_to),NAVY),(0,fade_to))
    if top_fade:
        g=vgrad(top_fade,0.85,0); canvas.paste(g,(0,y),g)

out=[]
# ---------- 1 CAPA ----------
c=base(); ph=load('tela',scale_h=960)
place_photo(c,ph,250,0,fade_from=500,fade_to=860,top_fade=160)
c=vignette(c,0.25); d=ImageDraw.Draw(c,'RGBA')
tracked(d,(72,74),'MINISTRAÇÃO  ·  07.12.2026',inter(20,'SemiBold'),(255,255,255,220),0.2)
y=790
tracked(d,(72,y),'POSSE NO CONSELHO DE MINISTROS DE CRISTALINA',inter(21,'SemiBold'),GOLD,0.16)
d.line([(72,y+46),(120,y+46)],fill=GOLD,width=3)
T=pf(86,600); TI=pf(86,600,True)
rich(d,72,y+72,[('Honra a quem',T,WHITE)])
rich(d,72,y+172,[('Deus',TI,GOLD),(' levanta',T,WHITE)])
d.text((72,y+298),'Ministração na posse do Pr. João José',font=inter(27,'Regular'),fill=(255,255,255,225))
d.text((72,y+338),'Comunidade Cristã Graça e Vida',font=inter(27,'Regular'),fill=(255,255,255,170))
footer(d,1); out.append(c)

# ---------- 2 TRIO ----------
c=base(); d=ImageDraw.Draw(c,'RGBA')
tracked(d,(72,92),'LADO A LADO NO REINO',inter(21,'SemiBold'),GOLD,0.18)
d.line([(72,138),(120,138)],fill=GOLD,width=3)
rich(d,72,160,[('Unidade que ',pf(62,600),WHITE),('edifica',pf(62,600,True),GOLD)])
ph=load('trio',scale_w=W); top=290
c.paste(ph,(0,top)); 
g=vgrad(90,0,1); c.paste(g,(0,top+ph.height-90),g)
g=vgrad(60,1,0); c.paste(g,(0,top),g)
d=ImageDraw.Draw(c,'RGBA')
cols=[(190/1280*W,'Bispo George Lima','Presidente da COMEM'),
      (640/1280*W,'Pr. João José','Presidente do Conselho de Ministros de Cristalina'),
      (1040/1280*W,'Pr. Edilson','Igreja Batista Luz do Mundo · Vicente Pires')]
ny=top+ph.height+8
for cx,n,r in cols:
    cx=min(max(cx,175),W-175)
    d.text((cx,ny),n,font=pf(32,600),fill=WHITE,anchor='ma')
    d.line([(cx-16,ny+52),(cx+16,ny+52)],fill=GOLD,width=2)
    para(d,cx,ny+66,r,inter(19,'Medium'),(255,255,255,190),300,1.4,anchor='c')
footer(d,2); out.append(c)

# ---------- 3 VERSÍCULO SOBRE A FOTO PREGANDO ----------
c=base(); ph=load('gest',scale_h=900)
place_photo(c,ph,60,0,fade_from=470,fade_to=820,top_fade=120)
c=vignette(c,0.2); d=ImageDraw.Draw(c,'RGBA')
d.text((W/2,640),'“',font=pf(150,700),fill=GOLD,anchor='ma')
verse='Lembrai-vos dos vossos guias, os quais vos pregaram a palavra de Deus; e, considerando atentamente o fim da sua vida, imitai a fé que tiveram.'
yy=para(d,W/2,800,verse,pf(41,500,True),WHITE,900,1.42,anchor='c')
tracked(d,(W/2,yy+26),'HEBREUS 13.7  ·  ARA',inter(21,'SemiBold'),GOLD,0.2,anchor='c')
footer(d,3); out.append(c)

# ---------- 4 GEORGE E JOÃO JOSÉ ----------
c=base(); ph=load('conversa',scale_h=880)
place_photo(c,ph,180,0,fade_from=560,fade_to=860,top_fade=110)
c=vignette(c,0.2); d=ImageDraw.Draw(c,'RGBA')
y=800
tracked(d,(72,y),'AO PR. JOÃO JOSÉ',inter(21,'SemiBold'),GOLD,0.18)
d.line([(72,y+46),(120,y+46)],fill=GOLD,width=3)
rich(d,72,y+66,[('Sabedoria, unidade',pf(62,600),WHITE)])
rich(d,72,y+142,[('e ',pf(62,600),WHITE),('frutos',pf(62,600,True),GOLD)])
para(d,72,y+250,'Que o Senhor fortaleça suas mãos na condução do Conselho de Ministros de Cristalina.',inter(26,'Regular'),(255,255,255,215),920,1.42)
footer(d,4); out.append(c)

# ---------- 5 IGREJA / PR. EDILSON ----------
c=base(); ph=load('plat',scale_h=880)
place_photo(c,ph,140,0,fade_from=540,fade_to=860,top_fade=110)
c=vignette(c,0.2); d=ImageDraw.Draw(c,'RGBA')
y=780
tracked(d,(72,y),'COMUNIDADE CRISTÃ GRAÇA E VIDA',inter(21,'SemiBold'),GOLD,0.18)
d.line([(72,y+46),(120,y+46)],fill=GOLD,width=3)
rich(d,72,y+66,[('Casa cheia,',pf(62,600),WHITE)])
rich(d,72,y+142,[('coração ',pf(62,600,True),GOLD),('grato',pf(62,600),WHITE)])
para(d,72,y+250,'Obrigado, Bispa Joelma e igreja, pela acolhida. E ao Pr. Edilson, da Igreja Batista Luz do Mundo, em Vicente Pires, pela companhia nesta missão.',inter(25,'Regular'),(255,255,255,215),930,1.42)
footer(d,5); out.append(c)

# ---------- 6 FECHAMENTO ----------
c=base(); ph=load('leitura',scale_h=900)
place_photo(c,ph,110,0,fade_from=520,fade_to=860,top_fade=110)
c=vignette(c,0.22); d=ImageDraw.Draw(c,'RGBA')
y=830
d.text((W/2,y),'Que o Senhor abençoe',font=pf(60,600),fill=WHITE,anchor='ma')
d.text((W/2,y+78),'Cristalina',font=pf(76,600,True),fill=GOLD,anchor='ma')
d.line([(W/2-24,y+190),(W/2+24,y+190)],fill=GOLD,width=3)
d.text((W/2,y+214),'Comente AMÉM e ore pelos pastores da sua cidade.',font=inter(26,'Regular'),fill=(255,255,255,215),anchor='ma')
tracked(d,(W/2,y+262),'BISPO GEORGE LIMA',inter(20,'SemiBold'),GOLD,0.22,anchor='c')
footer(d,6,arrow=False); out.append(c)

import os; os.makedirs('/home/claude/out',exist_ok=True)
for i,im in enumerate(out,1):
    im.save(f'/home/claude/out/{i}_posse-cristalina.jpg',quality=94,subsampling=0)
# contato
sheet=Image.new('RGB',(W*3//3*3//2+40, H*2//2+30),(230,230,230))
