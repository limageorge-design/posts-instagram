"""Feed da semana 6 (29/12/2026 a 02/01/2027) - virada de ano. Padrao Editorial Classico.
Gera em /home/claude/posts-instagram/semana6/ :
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
OUT = '/home/claude/posts-instagram/semana6/'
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


# ================================================================ TER 29 - post (Is 43.18-19)
def ter29():
    segs = [('Não vos lembreis das coisas passadas, nem considereis as antigas. Eis que faço ', False), ('coisa nova', True),
            (', que está saindo à luz; porventura, não o percebeis? Eis que porei um caminho no deserto e rios, no ermo.', False)]
    bg, d = verse_navy('VIRADA DE ANO  ·  ISAÍAS 43', segs, 'ISAÍAS 43.18-19  ·  ARA', 1, 1, size_max=50)
    footer_post(d)
    save(bg, 's6_ter29_post.jpg')


# ================================================================ QUA 30 - carrossel (1Sm 7.12)
def qua30():
    n = TOTAL['qua']
    save(cover_photo_right('FIM DE ANO  ·  1 SAMUEL 7', [[('Antes de 2027,', 0)], [('levante o seu', 0)], [('Ebenézer', 1)]],
                           'Até aqui nos ajudou o Senhor.', n), 's6_qua30_1.jpg')
    segs = [('Tomou, então, Samuel uma pedra, e a pôs entre Mispa e Sem, e lhe chamou ', False), ('Ebenézer', True),
            (', e disse: Até aqui nos ajudou o Senhor.', False)]
    bg, d = verse_navy('O VERSÍCULO', segs, '1 SAMUEL 7.12  ·  ARA', 2, n, size_max=52)
    footer(d, 2, n)
    save(bg, 's6_qua30_2.jpg')
    items = [
        ('01', [('Pare e ', False), ('olhe', True), (' para trás', False)],
         'Samuel não seguiu em frente com pressa. Parou e marcou o lugar. Antes de planejar 2027, olhe para o que Deus fez em 2026.', '1 SAMUEL 7.12  ·  ARA'),
        ('02', [('Dê ', False), ('nome', True), (' ao que Deus fez', False)],
         'Ele chamou a pedra de Ebenézer, que significa “Pedra de Ajuda”. Escreva o que Deus fez neste ano, com nome e data, para não esquecer.', '1 SAMUEL 7.12  ·  ARA'),
        ('03', [('Diga: ', False), ('“até aqui”', True)],
         'Quando a lista parecer pequena, lembre: você chegou até aqui. Cada dia que passou teve a ajuda do Senhor, mesmo os que você não percebeu.', '1 SAMUEL 7.12  ·  ARA'),
        ('04', [('Leve a ', False), ('pedra', True), (' para 2027', False)],
         'A pedra marcou o lugar onde Deus ajudou. Você leva a memória dela: quem ajudou até aqui continua com você em 2027.', '1 SAMUEL 7.12  ·  ARA'),
    ]
    for k, (num, t, b, ref) in enumerate(items):
        save(name_slide(num, t, [(b, False)], ref, 3 + k, n), f's6_qua30_{3 + k}.jpg')
    save(closing('PARA GUARDAR', [('Qual é o seu ', False), ('“até aqui”', True), (' de 2026?', False)],
                 ['ESCREVA UM NOS COMENTÁRIOS', 'SALVE PARA RELER NA VIRADA', 'ENVIE A ALGUÉM QUE ORA POR VOCÊ'], 7, n), 's6_qua30_7.jpg')


# ================================================================ QUI 31 - carrossel (Sl 121.7-8)
def qui31():
    n = TOTAL['qui']
    save(cover_type('31 DE DEZEMBRO  ·  SALMOS 121', [[('Quem guarda', 0)], [('a sua ', 0), ('virada', 1), ('?', 0)]],
                    'A saída de 2026 e a entrada de 2027.', n), 's6_qui31_1.jpg')
    segs = [('O Senhor te guardará de todo mal; guardará a tua alma. O Senhor guardará a tua ', False),
            ('saída e a tua entrada', True), (', desde agora e para sempre.', False)]
    bg, d = verse_navy('O VERSÍCULO', segs, 'SALMOS 121.7-8  ·  ARA', 2, n, size_max=52)
    footer(d, 2, n)
    save(bg, 's6_qui31_2.jpg')
    items = [
        ('01', [('De todo ', False), ('mal', True)],
         'A promessa não é de uma vida sem luta. É de um Guarda que não se afasta de você enquanto a luta acontece.', 'SALMOS 121.7  ·  ARA'),
        ('02', [('A sua ', False), ('alma', True)],
         'O que mais precisa de guarda não é a agenda nem a conta: é a sua alma. Entre em 2027 inteiro por dentro.', 'SALMOS 121.7  ·  ARA'),
        ('03', [('A sua ', False), ('saída', True)],
         'Hoje você sai de 2026. O que ficou para trás, mágoa, dívida ou cansaço, não precisa ser levado: entregue a quem guarda.', 'SALMOS 121.8  ·  ARA'),
        ('04', [('A sua ', False), ('entrada', True)],
         'Amanhã você entra em 2027. A entrada também está sob a guarda do Senhor, desde agora e para sempre.', 'SALMOS 121.8  ·  ARA'),
    ]
    for k, (num, t, b, ref) in enumerate(items):
        save(name_slide(num, t, [(b, False)], ref, 3 + k, n), f's6_qui31_{3 + k}.jpg')
    save(closing('FELIZ ANO NOVO', [('Entre em 2027 ', False), ('guardado', True)],
                 ['COMENTE AMÉM SE VOCÊ CREU', 'SALVE PARA A NOITE DE VIRADA', 'ENVIE A QUEM VOCÊ AMA'], 7, n), 's6_qui31_7.jpg')


# ================================================================ SEX 01 - post (Nm 6.24-26), papel
def sex01():
    bg = paper_bg()
    d = ImageDraw.Draw(bg)
    d.rectangle([30, 30, W - 31, H - 31], outline=GOLD + (200,), width=2)
    bg.alpha_composite(ornament(cx=540, cy=240, R=135))
    d = ImageDraw.Draw(bg)
    tracked(d, (W / 2, 450), 'ANO NOVO  ·  01.01.2027', inter(21), GOLD, anchor='m')
    d.rectangle([W / 2 - 24, 494, W / 2 + 24, 496], fill=GOLD)
    f1, f2 = pf(116), pf(116, 600, True)
    a, b = 'Feliz ', 'Ano Novo'
    tw = d.textlength(a, font=f1) + d.textlength(b, font=f2)
    x = (W - tw) / 2
    d.text((x, 516), a, font=f1, fill=INK)
    d.text((x + d.textlength(a, font=f1), 516), b, font=f2, fill=(166, 130, 24))
    segs = [('“O Senhor te abençoe e te guarde; o Senhor faça resplandecer o rosto sobre ti e tenha misericórdia de ti; o Senhor sobre ti levante o rosto e te dê a paz.”', False)]
    s, fn, fa, lh = fit_rich(d, segs, lambda z: pf(z, 400, True), lambda z: pf(z, 400, True), 860, 330, 42, 30, 1.38)
    y = draw_rich(d, (W - 860) / 2, 730, segs, fn, fa, 860, lh, INK, INK, align='c')
    tracked(d, (W / 2, y + 28), 'NÚMEROS 6.24-26  ·  ARA', inter(20), (166, 130, 24), anchor='m')
    f = pf(34, 400, True)
    draw_rich(d, (W - 800) / 2, 1120, [('Que 2027 comece sob esta bênção.', False)], f, f, 800, 46, (11, 31, 58, 220), INK, align='c')
    footer_post(d, paper=True)
    save(bg, 's6_sex01_post.jpg')


# ================================================================ SAB 02 - carrossel (5 alicerces)
def sab02():
    n = TOTAL['sab']
    save(cover_photo_right('2027  ·  PARA O ANO NOVO', [[('Cinco', 0)], [('alicerces', 1)], [('para 2027', 0)]],
                           'Decisões simples, com versículo, que cabem na sua semana.', n), 's6_sab02_1.jpg')
    items = [
        ('01', 'Palavra', '“Não cesses de falar deste Livro da Lei; antes, medita nele dia e noite…”', 'JOSUÉ 1.8  ·  ARA',
         'Escolha um horário fixo e uma passagem por dia. Pouco, todo dia, sustenta mais que muito, de vez em quando.'),
        ('02', 'Comunhão', '“Não deixemos de congregar-nos, como é costume de alguns…”', 'HEBREUS 10.25  ·  ARA',
         'Fé não se sustenta sozinha. Decida em qual comunidade você vai estar toda semana, e vá.'),
        ('03', 'Serviço', '“…sede, antes, servos uns dos outros, pelo amor.”', 'GÁLATAS 5.13  ·  ARA',
         'Escolha uma pessoa ou uma tarefa para servir em 2027. Amor que só sente e não serve ainda é desejo.'),
        ('04', 'Entrega', '“Confia ao Senhor as tuas obras, e os teus desígnios serão estabelecidos.”', 'PROVÉRBIOS 16.3  ·  ARA',
         'Escreva seus planos de 2027 e entregue a Deus um por um. Comece pelo que mais te preocupa.'),
        ('05', 'Descanso', '“Vinde repousar um pouco, à parte, num lugar deserto…”', 'MARCOS 6.31  ·  ARA',
         'Até os discípulos precisaram parar. Marque no calendário o seu descanso antes de marcar o resto.'),
    ]
    for k, (num, verb, q, ref, b) in enumerate(items):
        save(paper_slide(num, verb, q, ref, b, 2 + k, n), f's6_sab02_{2 + k}.jpg')
    save(closing('PARA GUARDAR', [('Qual alicerce você vai ', False), ('começar', True), (' primeiro?', False)],
                 ['COMENTE O NÚMERO', 'SALVE PARA O COMEÇO DO ANO', 'ENVIE A ALGUÉM DA SUA CASA'], 7, n), 's6_sab02_7.jpg')


if __name__ == '__main__':
    ter29(); qua30(); qui31(); sex01(); sab02()
