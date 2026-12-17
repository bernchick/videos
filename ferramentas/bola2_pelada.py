"""A bola, se ela falasse - Ep. 2: a pelada de domingo (calibragem, quique no campo de terra, poça, muro, porta-malas).
Uso: python3 bola2_pelada.py stills|render|scene N WORKDIR  (WORKDIR com v0..v6.wav da narração)"""
import cairocffi as cairo, math, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg)
import bola1_curva as b1   # reaproveita a bola-personagem, o rosto, a boca e as durações (lê WORKDIR/v*.wav)
from bola1_curva import ball, arrow, foot, BR, BALLC

CX = W / 2
D = b1.D; mouth_at = b1.mouth_at
GROUND = 1420

def header(cr):
    font(cr, 38)
    txt = "A BOLA, SE ELA FALASSE  •  EP. 2"
    e = cr.text_extents(txt); bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

def stage(cr, n, name, col, t):
    a = ease(t / 0.3); font(cr, 64)
    txt = f"{n}/4  {name}" if n else name
    e = cr.text_extents(txt); bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1590, bw, 100, 50); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1663); cr.show_text(txt)

def dirt(cr, bump_x=None, t=0.0):
    """campo de terra visto de lado"""
    cr.set_source_rgba(*hexc('#3a2a4f', 0.6)); cr.rectangle(0, 700, W, GROUND - 700); cr.fill()
    # traves ao fundo
    cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(8)
    cr.move_to(60, GROUND); cr.line_to(60, 1120); cr.line_to(200, 1120); cr.line_to(200, GROUND); cr.stroke()
    cr.set_source_rgba(*hexc('#a8693c')); cr.rectangle(0, GROUND, W, 160); cr.fill()
    cr.set_source_rgba(*hexc('#8a5330')); cr.rectangle(0, GROUND, W, 14); cr.fill()
    for k in range(14):
        x = (k * 97 + 31) % W
        cr.set_source_rgba(*hexc('#7a4626', 0.7)); cr.arc(x, GROUND + 50 + (k * 37) % 90, 6 + k % 4, 0, 2 * PI); cr.fill()
    if bump_x is not None:   # pedrinha/torrão escondido
        cr.set_source_rgba(*hexc('#8a5330')); cr.save(); cr.translate(bump_x, GROUND); cr.scale(1, 0.55)
        cr.arc(0, 0, 46, PI, 2 * PI); cr.restore(); cr.fill()
        cr.set_source_rgba(*hexc('#c9c3b6')); cr.arc(bump_x + 6, GROUND - 14, 14, 0, 2 * PI); cr.fill()

def pump(cr, x, y, stroke):
    """bomba de encher bola genérica, com mangueira até a válvula"""
    hy = y - 230 + 120 * stroke
    cr.set_source_rgba(*hexc('#6ec6ff')); rrect(cr, x - 40, y - 200, 80, 260, 20); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', 0.4)); cr.rectangle(x - 40, y + 20, 80, 12); cr.fill()
    cr.set_source_rgba(*hexc('#c9c3b6')); cr.rectangle(x - 6, hy, 12, y - 200 - hy + 4); cr.fill()
    cr.set_source_rgba(*hexc('#ff8a3d')); rrect(cr, x - 80, hy - 26, 160, 34, 17); cr.fill()
    cr.set_source_rgba(*hexc('#2b2640')); rrect(cr, x - 90, y + 50, 180, 30, 12); cr.fill()

def gauge(cr, x, y, v, a=1.0):
    """manômetro: v em 0..1 (murcha .. pedra)"""
    cr.set_source_rgba(*hexc('#f4f2fa', a)); cr.arc(x, y, 95, 0, 2 * PI); cr.fill()
    for lo, hi, col in [(0, 0.33, '#ff5d7a'), (0.33, 0.66, '#7CF5C4'), (0.66, 1.0, '#ff8a3d')]:
        cr.set_source_rgba(*hexc(col, a)); cr.set_line_width(16)
        cr.new_sub_path(); cr.arc(x, y, 72, PI + lo * PI, PI + hi * PI); cr.stroke()
    ang = PI + max(0, min(1, v)) * PI
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x, y); cr.line_to(x + 66 * math.cos(ang), y + 66 * math.sin(ang)); cr.stroke()
    cr.arc(x, y, 10, 0, 2 * PI); cr.fill()

def player(cr, x, y, t, col='#6ec6ff', a=1.0):
    """jogador genérico de lado, correndo (sem rosto, sem marca)"""
    sw = math.sin(t * 14)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(*hexc('#2b2640', a)); cr.set_line_width(22)
    for s in (1, -1):
        cr.move_to(x, y - 160); cr.line_to(x + s * sw * 50, y - 80); cr.line_to(x + s * sw * 70 - 10, y); cr.stroke()
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, x - 38, y - 300, 76, 150, 26); cr.fill()
    cr.set_source_rgba(*hexc('#f2c19a', a)); cr.set_line_width(18)
    for s in (1, -1):
        cr.move_to(x, y - 280); cr.line_to(x - s * sw * 60, y - 200); cr.stroke()
    cr.arc(x + 6, y - 345, 40, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.arc(x + 6, y - 355, 40, PI, 2 * PI); cr.fill()

def dog(cr, x, y, t, a=1.0):
    """cachorro genérico sentado, olhando pra bola"""
    c = hexc('#c98a4b', a)
    cr.set_source_rgba(*c)
    cr.save(); cr.translate(x, y - 70); cr.scale(1.3, 1); cr.arc(0, 0, 70, 0, 2 * PI); cr.restore(); cr.fill()
    cr.set_line_width(18); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    wag = math.sin(t * 16) * 0.6
    cr.move_to(x + 80, y - 80); cr.line_to(x + 80 + 70 * math.cos(-0.9 + wag), y - 80 + 70 * math.sin(-0.9 + wag)); cr.stroke()
    for dx in (-50, 20):
        rrect(cr, x + dx, y - 30, 28, 30, 10); cr.fill()
    hx, hy = x - 80, y - 170
    cr.arc(hx, hy, 58, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#8a5330', a))
    cr.save(); cr.translate(hx - 40, hy - 20); cr.rotate(0.4); cr.scale(0.5, 1); cr.arc(0, 0, 34, 0, 2 * PI); cr.restore(); cr.fill()
    cr.save(); cr.translate(hx + 40, hy - 20); cr.rotate(-0.4); cr.scale(0.5, 1); cr.arc(0, 0, 34, 0, 2 * PI); cr.restore(); cr.fill()
    cr.set_source_rgba(*hexc('#e9c9a0', a)); cr.save(); cr.translate(hx - 30, hy + 18); cr.scale(1.3, 0.9); cr.arc(0, 0, 28, 0, 2 * PI); cr.restore(); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.arc(hx - 62, hy + 8, 10, 0, 2 * PI); cr.fill()
    for ex in (-30, 4):
        cr.set_source_rgba(1, 1, 1, a); cr.arc(hx + ex, hy - 14, 11, 0, 2 * PI); cr.fill()
        cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.arc(hx + ex - 4, hy - 13, 6, 0, 2 * PI); cr.fill()

def wall(cr, x, top, a=1.0):
    for r in range(int((GROUND - top) / 50) + 1):
        y = top + r * 50
        for c in range(-1, 4):
            bx = x + c * 90 + (45 if r % 2 else 0)
            if bx < x - 10 or bx > x + 200: continue
            cr.set_source_rgba(*hexc('#b5553c' if (r + c) % 3 else '#a04a35', a)); cr.rectangle(bx, y, min(86, x + 220 - bx), 46); cr.fill()

SCENES = [
    dict(kind='hook'),
    dict(n=1, name='A CALIBRAGEM', col='#6ec6ff', kind='s1',
         txt="Murcha eu quico pouco. Cheia demais eu viro pedra."),
    dict(n=2, name='O CAMPO DE TERRA', col='#ff8a3d', kind='s2',
         txt="Bati num buraquinho e quiquei torto. A culpa é minha?"),
    dict(n=3, name='A POÇA', col='#8fd3ff', kind='s3',
         txt="Choveu? A água me segura e eu paro do nada."),
    dict(n=4, name='O MURO', col='#ff5d7a', kind='s4',
         txt="Quem chutou, busca. E eu lá, com o cachorro me olhando."),
    dict(n=0, name='FIM DE JOGO', col='#ffd166', kind='s5',
         txt="Ninguém me guarda. Porta-malas, sol e ar vazando."),
    dict(kind='end'),
]
for i, sc in enumerate(SCENES): sc['i'] = i; sc['d'] = D[i]

def frame(cr, sc, t):
    k = sc['kind']; i = sc['i']; m = mouth_at(i, t)
    if k == 'hook':
        bg(cr); header(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 420); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "A vida da bola na", 0, -40, 70, (1, 1, 1, 0.92), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "PELADA DE DOMINGO", 0, 60, 82, hexc('#ffd166'))
        cr.restore()
        dirt(cr)
        hit = abs(math.sin(t * 3.0))
        y = GROUND - BR * 1.3 - hit * 260
        sq = 0.14 * max(0, 1 - hit * 6)
        ball(cr, CX, y, t, t * 1.2, 'fala' if t < 4.2 else 'tonto', m, r=BR * 1.3, squash=sq)
        a = ease((t - 4.2) / 0.3)
        cr.set_source_rgba(*hexc('#1d1a2e', 0.85 * a)); rrect(cr, CX - 300, 1480, 600, 90, 45); cr.fill()
        text_center(cr, "spoiler: eu sofro", CX, 1543, 54, hexc('#ff5d7a', a))
        return
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 560); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "O PÊNALTI", 0, 60, 104, hexc('#ffd166'))
        text_center(cr, "(eu, o goleiro e a paradinha)", 0, 150, 48, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        ball(cr, CX, 900, t, t * 0.8, 'marra' if 2.0 < t < 3.6 else 'fala', m, r=110)
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 1100, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 1172, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta quem é o dono", CX, 1350, 56, (1, 1, 1, a2))
        text_center(cr, "da bola na sua pelada", CX, 1420, 56, (1, 1, 1, a2))
        return
    bg(cr, 0.15 if k == 's5' else 0.0); header(cr)
    if k == 's1':
        # enchendo: até 3.4s infla; 3.4-5.4 murcha; depois cheia demais
        bx, by = CX - 150, 1120
        if t < 3.6:
            v = 0.15 + 0.45 * ease(t / 3.4); stroke = abs(math.sin(t * 5)); mood = 'fala'
        elif t < 5.8:
            v = 0.15; stroke = 0; mood = 'tonto'
        else:
            v = 0.95; stroke = abs(math.sin(t * 9)) * (1 - ease((t - 7.2) / 0.3)); mood = 'susto'
        r = BR * (0.85 + 0.45 * v)
        sq = 0.28 * max(0, 0.35 - v) / 0.35 + 0.0
        pump(cr, CX + 300, 1250, stroke)
        cr.set_source_rgba(*hexc('#2b2640')); cr.set_line_width(12)
        cr.move_to(CX + 300, 1330); cr.curve_to(CX + 220, 1450, bx + 40, 1450, bx, by + r * (1 - sq) - 6); cr.stroke()
        ball(cr, bx, by + r * sq, t, 0.2, mood, m, r=r, squash=sq)
        gauge(cr, CX + 300, 860, v)
        if 3.6 <= t < 5.8:
            a = ease((t - 3.8) / 0.3)
            text_center(cr, "MURCHA: quica pouco", CX, 1530, 54, hexc('#ff5d7a', a))
        elif t >= 5.8:
            a = ease((t - 6.0) / 0.3)
            text_center(cr, "CHEIA DEMAIS: vira pedra", CX, 1530, 54, hexc('#ff8a3d', a))
        else:
            text_center(cr, "agulha na válvula", CX, 1530, 50, (1, 1, 1, ease((t - 0.8) / 0.3) * 0.85), cairo.FONT_WEIGHT_NORMAL)
    elif k == 's2':
        bumpx = CX + 40
        dirt(cr, bumpx)
        x0, hitT = 120, 2.4
        r = BR * 0.85
        if t < hitT:
            # rolando e quicando baixinho até o torrão
            x = x0 + (bumpx - 60 - x0) * (t / hitT)
            y = GROUND - r - abs(math.sin(t * 4.5)) * 60
            ball(cr, x, y, t, t * 6, 'fala', m, r=r)
        else:
            u = t - hitT
            x = bumpx - 60 + 260 * u
            y = GROUND - r - (620 * u - 520 * u * u)
            if y > GROUND - r:  # segundo quique
                u2 = u - 620 / 520
                y = GROUND - r - max(0, 260 * u2 - 300 * u2 * u2)
            x = min(x, W - r - 20)
            ball(cr, x, y, t, t * 9, 'tonto' if u > 0.4 else 'susto', m, r=r, tilt=0.4 * math.sin(u * 9))
            a = ease((u - 0.1) / 0.2) * max(0, 1 - (u - 0.6) / 0.4)
            cr.set_source_rgba(*hexc('#ffd166', a)); cr.set_line_width(8)
            for j in range(6):
                ang = -PI / 2 + (j - 2.5) * 0.35
                cr.move_to(bumpx + 60 * math.cos(ang), GROUND - 30 + 60 * math.sin(ang))
                cr.line_to(bumpx + 110 * math.cos(ang), GROUND - 30 + 110 * math.sin(ang)); cr.stroke()
        a = ease((t - 4.9) / 0.3)
        if a > 0:
            cr.set_source_rgba(*hexc('#1d1a2e', 0.85 * a)); rrect(cr, CX - 330, 790, 660, 110, 55); cr.fill()
            text_center(cr, "\u201ca bola tá torta\u201d", CX, 865, 58, hexc('#ffd166', a))
    elif k == 's3':
        dirt(cr)
        px0, px1 = CX - 220, CX + 220
        cr.set_source_rgba(*hexc('#4aa3df', 0.85)); cr.save(); cr.translate(CX, GROUND + 8); cr.scale(1, 0.12)
        cr.arc(0, 0, 260, 0, 2 * PI); cr.restore(); cr.fill()
        cr.set_source_rgba(*hexc('#8fd3ff', 0.6)); cr.set_line_width(4)
        for j in range(3):
            rr = 60 + ((t * 80 + j * 70) % 200)
            cr.save(); cr.translate(CX, GROUND + 8); cr.scale(1, 0.12); cr.arc(0, 0, rr, 0, 2 * PI); cr.restore(); cr.stroke()
        r = BR * 0.85
        tin = 1.3
        if t < tin:
            x = -r + (px0 + r) * (t / tin)
        else:
            u = t - tin
            x = px0 + 260 * (1 - math.exp(-u * 4.0))      # a água freia rápido
        ball(cr, x, GROUND - r + (14 if t > tin else 0), t, x / r, 'fala' if t < tin else ('susto' if t < tin + 1.2 else 'calmo'), m, r=r)
        if t > tin:   # respingos
            u = t - tin
            for j in range(10):
                ang = -PI / 2 + (j - 4.5) * 0.25
                sp = 380 + 60 * (j % 3)
                dx = math.cos(ang) * sp * u; dy = math.sin(ang) * sp * u + 900 * u * u
                a = max(0, 1 - u / 0.9)
                if a > 0 and GROUND - 20 + dy < GROUND:
                    cr.set_source_rgba(*hexc('#8fd3ff', a)); cr.arc(px0 + 40 + dx, GROUND - 20 + dy, 9, 0, 2 * PI); cr.fill()
        # atacante passa direto
        tp = 2.6
        if t > tp:
            u = t - tp
            player(cr, -80 + 520 * u, GROUND, t)
        a = ease((t - 4.0) / 0.3)
        text_center(cr, "a água freia a bola", CX, 1530, 52, hexc('#8fd3ff', a))
        a2 = ease((t - 1.8) / 0.3)
        if a2 > 0:
            arrow(cr, px0 + 470, GROUND - 260, px0 + 330, GROUND - 260, '#ff5d7a', a2 * (0.6 + 0.4 * math.sin(t * 8) ** 2), 14)
    elif k == 's4':
        dirt(cr)
        wx, wtop = CX - 80, 960
        wall(cr, wx, wtop)
        r = BR * 0.8
        kick = 0.9
        if t < kick:
            foot(cr, 150 + 60 * ease(t / kick), GROUND - 40, 1.4)
            ball(cr, 260, GROUND - r, t, 0, 'fala', m, r=r)
            pass
        else:
            u = min(1.0, (t - kick) / 1.6)
            x = 260 + (770 - 260) * u
            y = GROUND - r - 600 * 4 * u * (1 - u)
            y = min(y, GROUND - r)
            ball(cr, x, y, t, t * 6, 'susto' if u < 1 else 'tonto', m, r=r)
            a = ease((t - 2.6) / 0.4)
            dog(cr, 1020, GROUND, t, a)
            if u >= 1:
                pass
        a = ease((t - 3.4) / 0.3)
        if a > 0:
            cr.set_source_rgba(*hexc('#1d1a2e', 0.85 * a)); rrect(cr, 60, 790, 560, 110, 55); cr.fill()
            text_center(cr, "QUEM CHUTOU, BUSCA", 340, 865, 50, hexc('#ffd166', a))
        text_center(cr, "quintal do vizinho", 850, wtop - 30, 40, (1, 1, 1, 0.7 * ease((t - 2.6) / 0.4)), cairo.FONT_WEIGHT_NORMAL)
    elif k == 's5':
        # sol
        sx, sy = W - 190, 780
        cr.set_source_rgba(*hexc('#ffd166')); cr.arc(sx, sy, 70, 0, 2 * PI); cr.fill()
        cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in range(10):
            ang = j * 2 * PI / 10 + t * 0.6
            cr.move_to(sx + 95 * math.cos(ang), sy + 95 * math.sin(ang)); cr.line_to(sx + 130 * math.cos(ang), sy + 130 * math.sin(ang)); cr.stroke()
        # porta-malas aberto (genérico)
        cr.set_source_rgba(*hexc('#3b3560')); rrect(cr, 120, 1050, 840, 400, 40); cr.fill()
        cr.set_source_rgba(*hexc('#1a1530')); rrect(cr, 160, 1090, 760, 320, 26); cr.fill()
        cr.set_source_rgba(*hexc('#4a4378')); cr.move_to(140, 1050); cr.line_to(240, 820); cr.line_to(840, 820); cr.line_to(940, 1050); cr.close_path(); cr.fill()
        cr.set_source_rgba(*hexc('#8fd3ff', 0.35)); cr.move_to(240, 1030); cr.line_to(300, 870); cr.line_to(780, 870); cr.line_to(840, 1030); cr.close_path(); cr.fill()
        cr.set_source_rgba(*hexc('#2b2640')); rrect(cr, 100, 1440, 880, 70, 20); cr.fill()
        # bola murchando devagar
        v = ease(t / (sc['d'] - 0.5))
        r = BR * (1.0 - 0.12 * v)
        sq = 0.32 * v
        bx, by = CX - 120, 1410 - r * (1 - sq)
        # chuteira esquecida ao lado
        cr.set_source_rgba(*hexc('#ff5d7a')); rrect(cr, CX + 160, 1340, 200, 70, 30); cr.fill()
        cr.set_source_rgba(*hexc('#f2f0f8')); cr.rectangle(CX + 150, 1395, 220, 14); cr.fill()
        ball(cr, bx, by, t, 0.3, 'tonto' if v > 0.5 else 'fala', m, r=r, squash=sq)
        # psss do ar saindo pela válvula
        for j in range(3):
            ph = (t * 0.9 + j / 3) % 1
            a = (1 - ph) * 0.8
            cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(5)
            cr.new_sub_path(); cr.arc(bx + r * 0.75 + ph * 90, by - r * 0.6 - ph * 60, 10 + ph * 18, PI, 1.6 * PI); cr.stroke()
        font(cr, 40); cr.set_source_rgba(1, 1, 1, 0.8 * ease((t - 1.0) / 0.4)); cr.move_to(bx + r + 40, by - r - 40); cr.show_text("psss…")
        text_center(cr, "o ar vaza pela válvula", CX, 1560, 46, (1, 1, 1, 0.8 * ease((t - 2.5) / 0.4)), cairo.FONT_WEIGHT_NORMAL)
    if k == 's5':
        a = ease(t / 0.3)
        font(cr, 60); e = cr.text_extents(sc['name']); bw = e[4] + 80
        cr.set_source_rgba(*hexc(sc['col'], a)); rrect(cr, CX - bw / 2, 1610, bw, 96, 48); cr.fill()
        cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1680); cr.show_text(sc['name'])
    else:
        stage(cr, sc['n'], sc['name'], sc['col'], t)
    bubble(cr, "BOLA", sc['txt'], CX, 420, 900, *BALLC, t - 0.5)

def render_scene(sc, out, only_t=None):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    if only_t is not None:
        frame(cr, sc, only_t); surf.write_to_png(out); return
    n = int(round(sc['d'] * FPS))
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                          '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(n):
        frame(cr, sc, f / FPS); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() != 0: sys.exit('ffmpeg failed')

if __name__ == '__main__':
    WORK = b1.WORK
    if sys.argv[1] == 'stills':
        for j, (si, tt) in enumerate([(0, 2.0), (0, 5.0), (1, 2.0), (1, 4.5), (1, 7.5), (2, 1.5), (2, 3.0), (2, 6.0),
                                      (3, 2.0), (3, 3.4), (3, 5.0), (4, 2.0), (4, 5.0), (5, 4.0), (6, 2.5)]):
            render_scene(SCENES[si], f'{WORK}/still{j:02d}.png', only_t=tt)
    elif sys.argv[1] == 'scene':
        sc = SCENES[int(sys.argv[3])]; render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
