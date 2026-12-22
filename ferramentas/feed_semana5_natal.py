"""Feed da semana 5 (22 a 26/12/2026) - tema Natal. Padrao Editorial Classico.
Gera em /home/claude/posts-instagram/semana5/ :
  s5_ter22_post.jpg            (Is 9.2, post)
  s5_qua23_1..7.jpg            (Is 9.6, carrossel: os 4 nomes do Menino)
  s5_qui24_1..7.jpg            (Lc 2.15-20, carrossel: 5 verbos dos pastores)
  s5_sex25_post.jpg            (Lc 2.14, post Feliz Natal, papel)
  s5_sab26_1..7.jpg            (Sl 103.2 e 90.12, carrossel: balanco do ano)
Requer fontes em /home/claude/fonts (Playfair Display .ttf) e Inter do sistema.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

NAVY = (11, 31, 58); NAVY2 = (30, 58, 95); GOLD = (201, 162, 39); WHITE = (255, 255, 255)
PAPER = (247, 244, 238); INK = (11, 31, 58)
F = '/home/claude/fonts/'
ASSETS = '/home/claude/posts-instagram/assets/'
OUT = '/home/claude/posts-instagram/semana5/'
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
X = 84
TOTAL = {'qua': 7, 'qui': 7, 'sab': 7}


def pf(sz, w=600, it=False):
    return ImageFont.truetype(F + f'playfair-display-latin-{w}-{"italic" if it else "normal"}.ttf', sz)


def inter(sz, w='SemiBold'):
    return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf', sz)


def tracked(d, xy, text, font, fill, track=0.18, anchor='l'):
    x, y = xy
    sp = font.size * track
    ws = [d.textlength(c, font=font) for c in text]
    tot = sum(ws) + sp * (len(text) - 1)
    if anchor == 'r':
        x -= tot
    elif anchor == 'm':
        x -= tot / 2
    for c, w in zip(text, ws):
        d.text((x, y), c, font=font, fill=fill)
        x += w + sp
    return tot


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def base(glows, bg=NAVY, w=W, h=H):
    yy, xx = np.ogrid[:h, :w]
    a = np.zeros((h, w, 3), np.float32) + bg
    for cx, cy, r, col, amt in glows:
        m = np.clip(1 - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r, 0, 1) ** 2 * amt
        a = a * (1 - m[..., None]) + np.array(col) * m[..., None]
    return Image.fromarray(a.astype(np.uint8)).convert('RGBA')


def layer(alpha, col=NAVY, w=W, h=H):
    arr = np.zeros((h, w, 4), np.uint8)
    arr[..., :3] = col
    arr[..., 3] = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(arr, 'RGBA')


def paper_bg():
    yy, xx = np.ogrid[:H, :W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    m = np.clip((r - 0.55) / 0.9, 0, 1) ** 1.6 * 0.55
    a = np.zeros((H, W, 3), np.float32) + PAPER
    a = a * (1 - m[..., None]) + np.array((226, 219, 204)) * m[..., None]
    return Image.fromarray(a.astype(np.uint8)).convert('RGBA')


def to_units(segs):
    """palavras (unidades); pontuacao sem espaco antes fica colada na palavra anterior, mesmo com cor diferente"""
    units, cur = [], None
    for text, acc in segs:
        starts_space = text[:1].isspace()
        parts = text.split()
        for k, w in enumerate(parts):
            if k == 0 and not starts_space and cur is not None:
                cur.append((w, acc))
            else:
                cur = [(w, acc)]
                units.append(cur)
        if text[-1:].isspace():
            cur = None
    return units


def unit_w(d, u, f_n, f_a):
    return sum(d.textlength(w, font=f_a if a else f_n) for w, a in u)


def rich_lines(d, segs, f_n, f_a, maxw):
    lines, cur, curw = [], [], 0
    sp = d.textlength(' ', font=f_n)
    for u in to_units(segs):
        ww = unit_w(d, u, f_n, f_a)
        add = ww if not cur else sp + ww
        if cur and curw + add > maxw:
            lines.append(cur)
            cur, curw = [u], ww
        else:
            cur.append(u)
            curw += add
    if cur:
        lines.append(cur)
    return lines


def draw_rich(d, x, y, segs, f_n, f_a, maxw, lh, c_n, c_a, align='l'):
    """desenha texto com trechos de destaque; devolve o y final"""
    lines = rich_lines(d, segs, f_n, f_a, maxw)
    sp = d.textlength(' ', font=f_n)
    for ln in lines:
        tw = sum(unit_w(d, u, f_n, f_a) for u in ln) + sp * (len(ln) - 1)
        cx = x if align == 'l' else (x + (maxw - tw) / 2 if align == 'c' else x + maxw - tw)
        for u in ln:
            for w, a in u:
                f = f_a if a else f_n
                d.text((cx, y), w, font=f, fill=c_a if a else c_n)
                cx += d.textlength(w, font=f)
            cx += sp
        y += lh
    return y


def fit_rich(d, segs, mk_n, mk_a, maxw, maxh, smax, smin, lh_ratio=1.28, step=2):
    s = smax
    while s >= smin:
        fn, fa = mk_n(s), mk_a(s)
        n = len(rich_lines(d, segs, fn, fa, maxw))
        if n * s * lh_ratio <= maxh:
            return s, fn, fa, s * lh_ratio
        s -= step
    fn, fa = mk_n(smin), mk_a(smin)
    return smin, fn, fa, smin * lh_ratio


def title_lines(d, X, y, lines, t, ti, lh, c_n=WHITE, c_a=GOLD):
    for ln in lines:
        x = X
        for seg, it in ln:
            f = ti if it else t
            d.text((x, y), seg, font=f, fill=c_a if it else c_n)
            x += d.textlength(seg, font=f)
        y += lh
    return y


def footer(d, i, n, paper=False, last=False):
    col_line = GOLD
    col_l = (11, 31, 58, 190) if paper else (255, 255, 255, 200)
    d.rectangle([X, 1262, W - X, 1263], fill=col_line)
    tracked(d, (X, 1284), '@GEORGELIMAOFICIAL', inter(19), col_l)
    if last:
        tracked(d, (W - X, 1284), 'BISPO GEORGE LIMA', inter(19), GOLD, anchor='r')
    else:
        tracked(d, (W - X, 1284), f'{i:02d} / {n:02d}   ARRASTE →', inter(19), GOLD, anchor='r')


def footer_post(d, paper=False):
    col_l = (11, 31, 58, 190) if paper else (255, 255, 255, 200)
    d.rectangle([X, 1262, W - X, 1263], fill=GOLD)
    tracked(d, (X, 1284), '@GEORGELIMAOFICIAL', inter(19), col_l)
    tracked(d, (W - X, 1284), 'BISPO GEORGE LIMA', inter(19), GOLD, anchor='r')


def ornament(w=W, h=H, cx=800, cy=330, R=250, paper=False):
    """circulos finos concentricos + estrela de quatro pontas (traco dourado), antialias por supersampling"""
    S = 3
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for r, a in [(R, 170), (R * 0.78, 110), (R * 0.56, 70)]:
        d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], outline=GOLD + (a,), width=2 * S)
    # estrela de quatro pontas
    L, s = R * 0.44, R * 0.05
    pts = [(cx, cy - L), (cx + s, cy - s), (cx + L, cy), (cx + s, cy + s), (cx, cy + L), (cx - s, cy + s), (cx - L, cy), (cx - s, cy - s)]
    d.polygon([(x * S, y * S) for x, y in pts], fill=GOLD + (235,))
    return im.resize((w, h), Image.LANCZOS)


def glow_layer(cx, cy, r, col=(255, 214, 120), amt=0.55, w=W, h=H):
    yy, xx = np.ogrid[:h, :w]
    m = np.clip(1 - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r, 0, 1) ** 2.2 * amt
    arr = np.zeros((h, w, 4), np.uint8)
    arr[..., :3] = col
    arr[..., 3] = (m * 255).astype(np.uint8)
    return Image.fromarray(arr, 'RGBA')


def save(img, name):
    img.convert('RGB').save(OUT + name, quality=94)
    print('ok', name)


# ---------------------------------------------------------------- fotos
PH_BIB = Image.open(ASSETS + 'bispo_recorte_biblia_tratado.png').convert('RGBA')
PH_PUL = Image.open(ASSETS + 'bispo_pulpito_recorte_tratado.png').convert('RGBA')


# ---------------------------------------------------------------- tipos de lamina
def cover_photo_right(label, lines, sub, n_total, tag_i=1):
    """foto (Biblia) a direita, texto a esquerda; padrao testado em 14/12"""
    bg = base([(760, 330, 640, NAVY2, 0.95), (760, 260, 300, (60, 95, 140), 0.35)])
    h = 1200
    ph = PH_BIB.resize((round(PH_BIB.width * h / PH_BIB.height), h), Image.LANCZOS)
    bg.alpha_composite(ph, (360, 70))
    xs = np.arange(W) / W
    ys = np.arange(H)[:, None] / H
    al = smooth((0.62 - xs) / 0.30)[None, :] * 0.92 * np.ones((H, 1))
    al = np.maximum(al, smooth((ys - 0.80) / 0.12))
    al = np.maximum(al, smooth((0.07 - ys) / 0.07) * 0.5)
    bg.alpha_composite(layer(al))
    d = ImageDraw.Draw(bg)
    tracked(d, (X, 300), label, inter(21), GOLD)
    d.rectangle([X, 344, X + 48, 346], fill=GOLD)
    t, ti = pf(76), pf(76, 600, True)
    y = title_lines(d, X, 372, lines, t, ti, 92)
    y += 30
    f = pf(34, 400, True)
    draw_rich(d, X, y, [(sub, False)], f, f, 560, 48, (255, 255, 255, 225), GOLD)
    footer(d, tag_i, n_total)
    return bg


def cover_photo_bottom(label, lines, sub, n_total):
    """foto no pulpito embaixo, titulo no alto"""
    bg = base([(520, 880, 760, NAVY2, 0.95), (470, 800, 330, (60, 95, 140), 0.38)])
    wph = 1160
    ph = PH_PUL.resize((wph, round(PH_PUL.height * wph / PH_PUL.width)), Image.LANCZOS)
    y0 = 1262 - ph.height + 6
    bg.alpha_composite(ph, (-60, y0))
    ys = np.arange(H)[:, None] / H * np.ones((1, W))
    al = smooth((ys - 0.935) / 0.05)  # sem degrade no alto: apagava a cabeca
    xs = np.arange(W) / W * np.ones((H, 1))
    al = np.maximum(al, smooth((xs - 0.80) / 0.2) * 0.85)
    bg.alpha_composite(layer(al))
    d = ImageDraw.Draw(bg)
    tracked(d, (X, 120), label, inter(21), GOLD)
    d.rectangle([X, 164, X + 48, 166], fill=GOLD)
    t, ti = pf(86), pf(86, 600, True)
    y = title_lines(d, X, 190, lines, t, ti, 102)
    f = pf(36, 400, True)
    draw_rich(d, X, y + 26, [(sub, False)], f, f, 860, 50, (255, 255, 255, 230), GOLD)
    footer(d, 1, n_total)
    return bg


def cover_type(label, lines, sub, n_total):
    """capa tipografica com ornamento dourado"""
    bg = base([(790, 330, 620, NAVY2, 0.9), (790, 330, 260, (60, 95, 140), 0.30)])
    bg.alpha_composite(ornament(cx=790, cy=330, R=255))
    d = ImageDraw.Draw(bg)
    tracked(d, (X, 640), label, inter(21), GOLD)
    d.rectangle([X, 684, X + 48, 686], fill=GOLD)
    t, ti = pf(84), pf(84, 600, True)
    y = title_lines(d, X, 712, lines, t, ti, 100)
    f = pf(38, 400, True)
    draw_rich(d, X, y + 34, [(sub, False)], f, f, 860, 52, (255, 255, 255, 230), GOLD)
    footer(d, 1, n_total)
    return bg


def verse_navy(label, segs, ref, i, n, size_max=60):
    bg = base([(540, 90, 760, (60, 95, 140), 0.55), (540, 120, 330, (140, 115, 50), 0.40)], bg=(8, 22, 42))
    bg.alpha_composite(glow_layer(540, 40, 520, amt=0.26))
    d = ImageDraw.Draw(bg)
    tracked(d, (W / 2, 250), label, inter(21), GOLD, anchor='m')
    d.rectangle([W / 2 - 24, 296, W / 2 + 24, 298], fill=GOLD)
    d.text((W / 2, 330), '“', font=pf(170, 600, True), fill=GOLD, anchor='mt')
    s, fn, fa, lh = fit_rich(d, segs, lambda z: pf(z, 400, True), lambda z: pf(z, 600, True), 840, 560, size_max, 36)
    # centraliza verticalmente entre 500 e 1060
    nlines = len(rich_lines(d, segs, fn, fa, 840))
    y = 500 + (560 - nlines * lh) / 2
    draw_rich(d, (W - 840) / 2, y, segs, fn, fa, 840, lh, WHITE, GOLD, align='c')
    tracked(d, (W / 2, 1110), ref, inter(23), GOLD, anchor='m')
    return bg, d


def name_slide(num, title_segs, body_segs, ref, i, n, body_italic=False):
    """slide interno marinho: numeral dourado grande, titulo, corpo (bloco ocupa o miolo da lamina)"""
    bg = base([(900, 200, 640, NAVY2, 0.85), (900, 160, 260, (60, 95, 140), 0.25)])
    d = ImageDraw.Draw(bg)
    d.text((X - 8, 200), num, font=pf(340, 600), fill=GOLD + (235,))
    d.rectangle([X, 650, X + 48, 652], fill=GOLD)
    s, fn, fa, lh = fit_rich(d, title_segs, lambda z: pf(z, 600), lambda z: pf(z, 600, True), 880, 300, 92, 56, 1.14)
    y = draw_rich(d, X, 682, title_segs, fn, fa, 880, lh, WHITE, GOLD)
    y += 42
    mk_n = (lambda z: pf(z, 400, True)) if body_italic else (lambda z: inter(z, 'Regular'))
    mk_a = (lambda z: pf(z, 600, True)) if body_italic else (lambda z: inter(z, 'SemiBold'))
    sb, fbn, fba, lhb = fit_rich(d, body_segs, mk_n, mk_a, 880, 1180 - y, 46 if body_italic else 40, 28, 1.5)
    draw_rich(d, X, y, body_segs, fbn, fba, 880, lhb, (255, 255, 255, 228), GOLD)
    tracked(d, (X, 1216), ref, inter(18), (201, 162, 39, 230))
    footer(d, i, n)
    return bg


def paper_slide(num, verb, quote, ref, body, i, n):
    bg = paper_bg()
    d = ImageDraw.Draw(bg)
    d.text((X - 8, 150), num, font=pf(340, 600), fill=GOLD + (255,))
    d.rectangle([X, 600, X + 48, 602], fill=GOLD)
    d.text((X, 626), verb, font=pf(104, 600), fill=INK)
    segs = [(quote, False)]
    s, fn, fa, lh = fit_rich(d, segs, lambda z: pf(z, 400, True), lambda z: pf(z, 400, True), 860, 300, 48, 32, 1.36)
    y = draw_rich(d, X, 778, segs, fn, fa, 880, lh, INK, INK)
    tracked(d, (X, y + 14), ref, inter(19), (166, 130, 24))
    y += 80
    sb, fbn, fba, lhb = fit_rich(d, [(body, False)], lambda z: inter(z, 'Regular'), lambda z: inter(z, 'SemiBold'), 840, 1180 - y, 36, 26, 1.5)
    draw_rich(d, X, y, [(body, False)], fbn, fba, 840, lhb, (11, 31, 58, 220), INK)
    footer(d, i, n, paper=True)
    return bg


def closing(label, title_segs, cta_lines, i, n, ornament_on=True):
    bg = base([(540, 520, 700, NAVY2, 0.85), (540, 480, 300, (60, 95, 140), 0.30)])
    if ornament_on:
        bg.alpha_composite(ornament(cx=540, cy=360, R=190))
    d = ImageDraw.Draw(bg)
    tracked(d, (W / 2, 640), label, inter(21), GOLD, anchor='m')
    d.rectangle([W / 2 - 24, 684, W / 2 + 24, 686], fill=GOLD)
    s, fn, fa, lh = fit_rich(d, title_segs, lambda z: pf(z, 600), lambda z: pf(z, 600, True), 860, 300, 76, 50, 1.16)
    y = draw_rich(d, (W - 860) / 2, 714, title_segs, fn, fa, 860, lh, WHITE, GOLD, align='c')
    y += 44
    for t in cta_lines:
        tracked(d, (W / 2, y), t, inter(24), (255, 255, 255, 230), anchor='m')
        y += 54
    footer(d, i, n, last=True)
    return bg


# ================================================================ TER 22 - post (Is 9.2)
def ter22():
    segs = [('O povo que andava em trevas viu ', False), ('grande luz', True),
            (', e aos que viviam na região da sombra da morte, resplandeceu-lhes a luz.', False)]
    bg, d = verse_navy('NATAL  ·  ISAÍAS 9.2', segs, 'ISAÍAS 9.2  ·  ARA', 1, 1, size_max=62)
    footer_post(d)
    save(bg, 's5_ter22_post.jpg')


# ================================================================ QUA 23 - carrossel (Is 9.6)
def qua23():
    n = TOTAL['qua']
    save(cover_photo_right('NATAL  ·  ISAÍAS 9.6', [[('Os quatro', 0)], [('nomes', 1), (' do', 0)], [('Menino', 0)]],
                           'Salve para reler na noite de Natal.', n), 's5_qua23_1.jpg')
    segs = [('Porque um menino nos nasceu, um filho se nos deu; o governo está sobre os seus ombros; e o seu nome será: ', False),
            ('Maravilhoso Conselheiro, Deus Forte, Pai da Eternidade, Príncipe da Paz', True), (';', False)]
    bg, d = verse_navy('O VERSÍCULO', segs, 'ISAÍAS 9.6  ·  ARA', 2, n, size_max=52)
    footer(d, 2, n)
    save(bg, 's5_qua23_2.jpg')
    items = [
        ('01', [('Maravilhoso ', False), ('Conselheiro', True)],
         'Ele não dá palpite. Dá direção. Quando faltar caminho para o ano que vem, comece levando a pergunta a Ele.', 'ISAÍAS 9.6  ·  ARA'),
        ('02', [('Deus ', False), ('Forte', True)],
         'O bebê da manjedoura é Deus. A fragilidade foi escolha, não limite. Nada que pesa sobre você é maior do que a força dele.', 'ISAÍAS 9.6  ·  ARA'),
        ('03', [('Pai da ', False), ('Eternidade', True)],
         'No fim do ano tudo muda: agenda, mesa, pessoas. Ele permanece. Quem nasceu em Belém não tem data de validade.', 'ISAÍAS 9.6  ·  ARA'),
        ('04', [('Príncipe da ', False), ('Paz', True)],
         'Uma paz que não depende da mesa cheia nem do saldo da conta. O profeta diz que ela virá “sem fim”.', 'ISAÍAS 9.6-7  ·  ARA'),
    ]
    for k, (num, t, b, ref) in enumerate(items):
        save(name_slide(num, t, [(b, False)], ref, 3 + k, n), f's5_qua23_{3 + k}.jpg')
    save(closing('PARA GUARDAR', [('De qual ', False), ('nome', True), (' você mais precisa hoje?', False)],
                 ['COMENTE 1, 2, 3 OU 4', 'SALVE PARA RELER NO NATAL', 'ENVIE A QUEM PRECISA'], 7, n), 's5_qua23_7.jpg')


# ================================================================ QUI 24 - carrossel (Lc 2.15-20)
def qui24():
    n = TOTAL['qui']
    save(cover_type('VÉSPERA DE NATAL  ·  LUCAS 2', [[('Cinco verbos', 0)], [('dos ', 0), ('pastores', 1)]],
                    'O que eles fizeram depois de ouvir o anúncio.', n), 's5_qui24_1.jpg')
    items = [
        ('01', 'Decidiram', '“Vamos até Belém e vejamos os acontecimentos que o Senhor nos deu a conhecer.”', 'LUCAS 2.15  ·  ARA',
         'Ouvir o anúncio não bastou. Eles resolveram ir.'),
        ('02', 'Foram', '“Foram apressadamente.”', 'LUCAS 2.16  ·  ARA',
         'Fé é pôr o corpo a caminho. Tem encontro com Deus que só acontece de pé.'),
        ('03', 'Encontraram', '“…acharam Maria e José e a criança deitada na manjedoura.”', 'LUCAS 2.16  ·  ARA',
         'O sinal era simples, e eles o reconheceram. Deus se deixa achar por quem vai procurar.'),
        ('04', 'Contaram', '“E, vendo-o, divulgaram o que lhes tinha sido dito a respeito deste menino.”', 'LUCAS 2.17  ·  ARA',
         'Quem encontra Jesus não guarda o Natal para si.'),
        ('05', 'Louvaram', '“Voltaram, então, os pastores glorificando e louvando a Deus por tudo o que tinham ouvido e visto.”', 'LUCAS 2.20  ·  ARA',
         'Voltaram para o mesmo trabalho, mas com outra boca: cheia de louvor.'),
    ]
    for k, (num, verb, q, ref, b) in enumerate(items):
        save(paper_slide(num, verb, q, ref, b, 2 + k, n), f's5_qui24_{2 + k}.jpg')
    save(closing('FELIZ VÉSPERA DE NATAL', [('Para quem você vai ', False), ('contar', True), (' o Natal hoje?', False)],
                 ['MANDE ESTE POST A ALGUÉM', 'SALVE PARA LER COM A FAMÍLIA'], 7, n), 's5_qui24_7.jpg')


# ================================================================ SEX 25 - post (Lc 2.14), papel
def sex25():
    bg = paper_bg()
    # moldura fina dourada
    d = ImageDraw.Draw(bg)
    d.rectangle([30, 30, W - 31, H - 31], outline=GOLD + (200,), width=2)
    orn = ornament(cx=540, cy=250, R=135)
    bg.alpha_composite(orn)
    d = ImageDraw.Draw(bg)
    tracked(d, (W / 2, 470), 'NATAL  ·  25.12.2026', inter(21), GOLD, anchor='m')
    d.rectangle([W / 2 - 24, 514, W / 2 + 24, 516], fill=GOLD)
    f1, f2 = pf(124), pf(124, 600, True)
    tw = d.textlength('Feliz ', font=f1) + d.textlength('Natal', font=f2)
    x = (W - tw) / 2
    d.text((x, 536), 'Feliz ', font=f1, fill=INK)
    d.text((x + d.textlength('Feliz ', font=f1), 536), 'Natal', font=f2, fill=(166, 130, 24))
    segs = [('“Glória a Deus nas maiores alturas, e paz na terra entre os homens, a quem ele quer bem.”', False)]
    s, fn, fa, lh = fit_rich(d, segs, lambda z: pf(z, 400, True), lambda z: pf(z, 400, True), 880, 240, 42, 30, 1.38)
    y = draw_rich(d, (W - 880) / 2, 760, segs, fn, fa, 880, lh, INK, INK, align='c')
    tracked(d, (W / 2, y + 14), 'LUCAS 2.14  ·  ARA', inter(20), (166, 130, 24), anchor='m')
    f = pf(34, 400, True)
    draw_rich(d, (W - 800) / 2, 1090, [('Que a paz de Cristo guarde a sua casa neste Natal.', False)], f, f, 800, 46, (11, 31, 58, 220), INK, align='c')
    footer_post(d, paper=True)
    save(bg, 's5_sex25_post.jpg')


# ================================================================ SAB 26 - carrossel (balanco do ano)
def sab26():
    n = TOTAL['sab']
    save(cover_photo_bottom('FIM DE ANO  ·  BALANÇO', [[('Antes de 2027,', 0)], [('pare ', 0), ('cinco', 1), (' minutos', 0)]],
                            'Cinco perguntas para responder diante de Deus.', n), 's5_sab26_1.jpg')
    items = [
        ('01', [('Pelo que sou ', False), ('grato', True), ('?', False)],
         [('“Não te esqueças de nem um só de seus benefícios.”', False)], 'SALMOS 103.2  ·  ARA', True),
        ('02', [('Quem preciso ', False), ('perdoar', True), (', ou a quem devo pedir perdão?', False)],
         [('Não comece 2027 carregando o que dá para largar ainda em dezembro.', False)], 'FIM DE ANO  ·  BALANÇO', False),
        ('03', [('Onde Deus me ', False), ('sustentou', True), (' sem eu perceber?', False)],
         [('Olhe para trás: a casa em pé, a porta que abriu, o dia que você achou que não passava.', False)], 'FIM DE ANO  ·  BALANÇO', False),
        ('04', [('O que preciso ', False), ('soltar', True), (' antes de janeiro?', False)],
         [('Hábito, mágoa, desculpa ou medo. Escreva o nome e entregue a Deus.', False)], 'FIM DE ANO  ·  BALANÇO', False),
        ('05', [('Que passo de ', False), ('fé', True), (' vou dar em 2027?', False)],
         [('Um só. Concreto, com data. Fé sem passo vira só desejo.', False)], 'FIM DE ANO  ·  BALANÇO', False),
    ]
    for k, (num, t, b, ref, ital) in enumerate(items):
        save(name_slide(num, t, b, ref, 2 + k, n, body_italic=ital), f's5_sab26_{2 + k}.jpg')
    # final: versiculo + CTA
    bg = base([(540, 520, 700, NAVY2, 0.85), (540, 480, 300, (60, 95, 140), 0.30)])
    d = ImageDraw.Draw(bg)
    tracked(d, (W / 2, 250), 'PARA TERMINAR O ANO', inter(21), GOLD, anchor='m')
    d.rectangle([W / 2 - 24, 296, W / 2 + 24, 298], fill=GOLD)
    d.text((W / 2, 330), '“', font=pf(170, 600, True), fill=GOLD, anchor='mt')
    segs = [('Ensina-nos a contar os nossos dias, para que alcancemos ', False), ('coração sábio', True), ('.', False)]
    s, fn, fa, lh = fit_rich(d, segs, lambda z: pf(z, 400, True), lambda z: pf(z, 600, True), 840, 300, 58, 36)
    y = draw_rich(d, (W - 840) / 2, 520, segs, fn, fa, 840, lh, WHITE, GOLD, align='c')
    tracked(d, (W / 2, y + 16), 'SALMOS 90.12  ·  ARA', inter(22), GOLD, anchor='m')
    y += 120
    for t in ['RESPONDA UMA DELAS NOS COMENTÁRIOS', 'SALVE PARA FAZER COM CALMA', 'ENVIE A ALGUÉM DA SUA CASA']:
        tracked(d, (W / 2, y), t, inter(23), (255, 255, 255, 230), anchor='m')
        y += 54
    footer(d, 7, n, last=True)
    save(bg, 's5_sab26_7.jpg')


if __name__ == '__main__':
    ter22(); qua23(); qui24(); sex25(); sab26()
