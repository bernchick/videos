"""A vara de pesca, se ela falasse - Ep. 1: por que o peixe grande escapa (fisgada, envergada, freio do molinete).
Uso: python3 vara1_freio.py stills|render|scene WORKDIR [i]  (WORKDIR com v0..v6.wav da narração)"""
import cairocffi as cairo, math, subprocess, sys, os
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg)

CX = W / 2
WORK = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/vara'
WATER_Y = 1250
BASE = (150, 1440)
ROD_L = 820
VARAC = (hexc('#ffffff'), hexc('#1d1a2e'), hexc('#ff8a3d'))
INK = hexc('#1d1a2e')

# ---------- narração: duração e envelope para a boca ----------
VOICE, ENV = [], []
for i in range(7):
    s, sr = sf.read(f'{WORK}/v{i}.wav')
    if s.ndim > 1: s = s.mean(axis=1)
    VOICE.append(len(s) / sr)
    hop = sr // FPS
    e = np.array([np.sqrt(np.mean(s[j * hop:(j + 1) * hop] ** 2) + 1e-12) for j in range(len(s) // hop + 1)])
    ENV.append(np.clip(e / (np.percentile(e, 95) + 1e-9), 0, 1))
D = [round(v + 0.8, 2) for v in VOICE]

def mouth_at(i, t):
    f = int((t - 0.3) * FPS)
    if f < 0 or f >= len(ENV[i]): return 0.0
    return float(ENV[i][f])

def header(cr):
    font(cr, 38)
    txt = "A VARA DE PESCA, SE ELA FALASSE  •  EP. 1"
    e = cr.text_extents(txt)
    bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*INK); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

# ---------- cenário: margem + água ----------
def scenery(cr, t):
    g = cairo.LinearGradient(0, WATER_Y, 0, 1580)
    g.add_color_stop_rgba(0, *hexc('#2b6fa8')); g.add_color_stop_rgba(1, *hexc('#123459'))
    cr.set_source(g)
    cr.move_to(0, WATER_Y)
    for x in range(0, W + 20, 20):
        cr.line_to(x, WATER_Y + 7 * math.sin(x / 55 + t * 2.4))
    cr.line_to(W, 1580); cr.line_to(0, 1580); cr.close_path(); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(4)
    for k in range(5):
        x0 = (k * 230 + t * 30) % (W + 200) - 100
        y0 = WATER_Y + 60 + (k % 3) * 70
        cr.move_to(x0, y0); cr.line_to(x0 + 70, y0); cr.stroke()
    # margem (barranco com grama)
    cr.set_source_rgba(*hexc('#5b3b24'))
    cr.move_to(0, 1290); cr.line_to(260, 1300); cr.curve_to(330, 1340, 340, 1500, 360, 1580); cr.line_to(0, 1580); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc('#3f9a55'))
    cr.move_to(0, 1280); cr.line_to(270, 1292); cr.line_to(280, 1310); cr.line_to(0, 1306); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc('#2f7d43')); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(9):
        x = 20 + k * 28
        cr.move_to(x, 1292); cr.line_to(x - 6 + 4 * math.sin(t * 2 + k), 1262); cr.stroke()

# ---------- a vara (personagem) ----------
def rod_points(base, ang0, bend, L=ROD_L, n=44):
    pts = [base]; x, y = base
    for k in range(1, n + 1):
        s = k / n
        a = ang0 + bend * s ** 2.2
        x += math.cos(a) * L / n; y += math.sin(a) * L / n
        pts.append((x, y))
    return pts

def reel(cr, x, y, spin, a=1.0):
    cr.set_source_rgba(*hexc('#8a84a6', a)); cr.set_line_width(12)
    cr.move_to(x, y - 44); cr.line_to(x, y - 6); cr.stroke()
    cr.set_source_rgba(*hexc('#4a4466', a)); cr.arc(x, y + 22, 40, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#6ec6ff', a)); cr.arc(x, y + 22, 26, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.set_line_width(4)
    for k in range(3):
        b = spin + k * 2 * PI / 3
        cr.move_to(x, y + 22); cr.line_to(x + 26 * math.cos(b), y + 22 + 26 * math.sin(b)); cr.stroke()
    # manivela
    hx, hy = x + 48 * math.cos(spin * 0.5), y + 22 + 48 * math.sin(spin * 0.5)
    cr.set_source_rgba(*hexc('#c9c4dc', a)); cr.set_line_width(8)
    cr.move_to(x, y + 22); cr.line_to(hx, hy); cr.stroke()
    cr.set_source_rgba(*hexc('#ffd166', a)); cr.arc(hx, hy, 11, 0, 2 * PI); cr.fill()

def rod(cr, t, ang0=-1.0, bend=0.0, mood='calmo', mouth=0.0, spin=0.0, base=BASE, L=ROD_L, snap=False):
    pts = rod_points(base, ang0, bend, L)
    n = len(pts) - 1
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    # sombra
    cr.set_source_rgba(0, 0, 0, 0.25)
    for k in range(n):
        s = k / n; cr.set_line_width(36 - 28 * s)
        cr.move_to(pts[k][0] + 8, pts[k][1] + 10); cr.line_to(pts[k + 1][0] + 8, pts[k + 1][1] + 10); cr.stroke()
    for k in range(n):
        s = k / n
        col = '#c9a06b' if s < 0.16 else ('#ff8a3d' if s < 0.97 else '#f4f2fa')
        cr.set_source_rgba(*hexc(col)); cr.set_line_width(34 - 28 * s)
        cr.move_to(*pts[k]); cr.line_to(*pts[k + 1]); cr.stroke()
    # passadores
    for s in (0.42, 0.6, 0.76, 0.9):
        x, y = pts[int(s * n)]
        cr.set_source_rgba(*hexc('#e6e2f2')); cr.set_line_width(4)
        cr.arc(x, y + 10, 8, 0, 2 * PI); cr.stroke()
    # molinete (pendurado embaixo)
    rx, ry = pts[int(0.11 * n)]
    reel(cr, rx + 10, ry + 46, spin)
    # rosto num "medalhão" no blank
    fx, fy = pts[int(0.3 * n)]
    cr.set_source_rgba(0, 0, 0, 0.3); cr.arc(fx + 6, fy + 10, 74, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#ffb36b')); cr.arc(fx, fy, 74, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*INK); cr.set_line_width(6); cr.arc(fx, fy, 74, 0, 2 * PI); cr.stroke()
    cr.set_source_rgba(*hexc('#fff3e6')); cr.arc(fx, fy + 4, 58, 0, 2 * PI); cr.fill()
    face(cr, fx, fy, mood, t, mouth, 0.66)
    return pts[-1]

def face(cr, cx, cy, mood, t, mouth, s=1.0):
    cr.save(); cr.translate(cx, cy); cr.scale(s, s)
    cr.set_source_rgba(*INK); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    blink = (t % 3.1) < 0.1
    ex, ey = 34, -18
    if mood in ('calmo', 'fala', 'feliz'):
        for sg in (-1, 1):
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(sg * ex, ey, 17, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*INK)
            if blink: cr.move_to(sg * ex - 12, ey); cr.line_to(sg * ex + 12, ey); cr.stroke()
            else: cr.arc(sg * ex + 3, ey + 2, 9, 0, 2 * PI); cr.fill()
    elif mood == 'esforco':       # olhos >  <
        for sg in (-1, 1):
            cr.move_to(sg * ex - sg * 14, ey - 12); cr.line_to(sg * ex + sg * 8, ey); cr.line_to(sg * ex - sg * 14, ey + 12); cr.stroke()
        cr.set_source_rgba(*hexc('#6ec6ff'))
        cr.move_to(62, -50); cr.curve_to(72, -30, 76, -18, 64, -12); cr.curve_to(52, -18, 56, -30, 62, -50); cr.fill()
        cr.set_source_rgba(*INK)
    elif mood == 'susto':
        for sg in (-1, 1):
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(sg * ex, ey, 21, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*INK); cr.arc(sg * ex, ey, 5, 0, 2 * PI); cr.fill()
    elif mood == 'marra':
        for sg in (-1, 1):
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(sg * ex, ey, 17, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*INK); cr.arc(sg * ex + 6, ey + 3, 9, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*hexc('#fff3e6')); cr.rectangle(sg * ex - 20, ey - 22, 40, 16); cr.fill()
            cr.set_source_rgba(*INK); cr.move_to(sg * ex - 18, ey - 6); cr.line_to(sg * ex + 18, ey - 6); cr.stroke()
    m = max(0.0, min(1.0, mouth)); my = 30
    if m > 0.08:
        cr.set_source_rgba(*hexc('#5a1630'))
        cr.save(); cr.translate(0, my); cr.scale(1, 0.25 + 0.75 * m); cr.arc(0, 0, 22, 0, 2 * PI); cr.restore(); cr.fill()
        cr.set_source_rgba(*hexc('#ff7a90')); cr.save(); cr.translate(0, my + 8 * m); cr.scale(1, 0.4); cr.arc(0, 0, 11, 0, PI); cr.restore(); cr.fill()
    elif mood == 'susto':
        cr.arc(0, my, 10, 0, 2 * PI); cr.fill()
    elif mood == 'esforco':
        cr.move_to(-20, my); cr.line_to(20, my); cr.stroke()
    else:
        cr.new_sub_path(); cr.arc(0, my - 14, 22, 0.2 * PI, 0.8 * PI); cr.stroke()
    cr.restore()

# ---------- linha, boia, peixe ----------
def line(cr, a, b, sag=0.0, alpha=0.85):
    cr.set_source_rgba(1, 1, 1, alpha); cr.set_line_width(3)
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag
    cr.move_to(*a); cr.curve_to(mx, my, mx, my, *b); cr.stroke()

def bobber(cr, x, y, dip=0.0):
    y = y + dip
    cr.set_source_rgba(*hexc('#ff5d7a')); cr.arc(x, y - 4, 18, PI, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#f4f2fa')); cr.arc(x, y - 4, 18, 0, PI); cr.fill()
    cr.set_source_rgba(*INK); cr.set_line_width(4); cr.move_to(x, y - 22); cr.line_to(x, y - 38); cr.stroke()

def hook_bait(cr, x, y):
    cr.set_source_rgba(*hexc('#c9c4dc')); cr.set_line_width(4)
    cr.new_sub_path(); cr.arc(x, y, 12, 0, PI); cr.stroke()
    cr.set_source_rgba(*hexc('#ff9aa8')); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - 12, y + 2); cr.curve_to(x - 18, y + 22, x + 6, y + 26, x + 2, y + 40); cr.stroke()

def fish(cr, x, y, size, ang=0.0, t=0.0, col='#7CF5C4', mood='calmo', flip=False):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    if flip: cr.scale(-1, 1)
    cr.scale(size, size)
    wag = 0.35 * math.sin(t * 14)
    cr.set_source_rgba(*hexc(col))
    cr.save(); cr.translate(58, 0); cr.rotate(wag)
    cr.move_to(0, 0); cr.line_to(46, -34); cr.line_to(40, 0); cr.line_to(46, 34); cr.close_path(); cr.fill()
    cr.restore()
    cr.save(); cr.scale(1, 0.55); cr.arc(0, 0, 72, 0, 2 * PI); cr.restore(); cr.fill()
    cr.set_source_rgba(*hexc('#000000', 0.15)); cr.move_to(-10, -38); cr.curve_to(10, -64, 40, -58, 44, -30); cr.close_path(); cr.fill()
    cr.set_source_rgba(1, 1, 1, 1); cr.arc(-38, -8, 13, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*INK)
    if mood == 'tonto':
        cr.set_line_width(3)
        for k in range(2): cr.new_sub_path(); cr.arc(-38, -8, 3 + k * 5, t * 9, t * 9 + 4.5); cr.stroke()
    else:
        cr.arc(-41, -8, 6, 0, 2 * PI); cr.fill()
    cr.set_line_width(4); cr.move_to(-70, 10); cr.line_to(-56, 14); cr.stroke()
    cr.restore()

def gauge(cr, v, t, a=1.0, label="TENSÃO DA LINHA"):
    """barra de tensão: v em 0..1.2 (1.0 = limite da linha)"""
    x0, y0, w, h = CX - 330, 690, 660, 44
    cr.set_source_rgba(*hexc('#1d1a2e', 0.85 * a)); rrect(cr, x0 - 20, y0 - 70, w + 40, h + 100, 26); cr.fill()
    text_center(cr, label, CX, y0 - 22, 36, (1, 1, 1, 0.9 * a))
    cr.set_source_rgba(1, 1, 1, 0.15 * a); rrect(cr, x0, y0, w, h, 22); cr.fill()
    vv = max(0.0, min(1.0, v / 1.2))
    col = '#7CF5C4' if v < 0.75 else ('#ffd166' if v < 0.95 else '#ff5d7a')
    if vv > 0.03:
        cr.set_source_rgba(*hexc(col, a)); rrect(cr, x0, y0, w * vv, h, 22); cr.fill()
    lx = x0 + w / 1.2
    cr.set_source_rgba(*hexc('#ff5d7a', a)); cr.set_line_width(6)
    cr.move_to(lx, y0 - 10); cr.line_to(lx, y0 + h + 10); cr.stroke()
    font(cr, 26); cr.move_to(lx - 34, y0 + h + 34); cr.show_text("limite")

def stage(cr, n, name, col, t):
    a = ease(t / 0.3)
    font(cr, 64)
    txt = f"{n}/4  {name}"
    e = cr.text_extents(txt)
    bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1600, bw, 100, 50); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1673); cr.show_text(txt)

def tag(cr, txt, x, y, col, a, size=48):
    if a <= 0: return
    font(cr, size); e = cr.text_extents(txt)
    cr.set_source_rgba(*hexc('#1d1a2e', 0.85 * a)); rrect(cr, x - e[4] / 2 - 26, y - size - 8, e[4] + 52, size + 36, 24); cr.fill()
    text_center(cr, txt, x, y, size, hexc(col, a))

SCENES = [
    dict(kind='hook'),
    dict(n=1, name='A FISGADA', col='#6ec6ff', kind='s1',
         txt="Peixe mordeu? Puxão curto e firme pra cima. O anzol crava."),
    dict(n=2, name='A ENVERGADA', col='#ff8a3d', kind='s2',
         txt="Eu envergo pra amortecer os trancos. Não é drama!"),
    dict(n=3, name='O FREIO', col='#ff5d7a', kind='s3',
         txt="Puxou forte? O freio do molinete solta linha."),
    dict(n=4, name='O PEIXE', col='#7CF5C4', kind='s4',
         txt="Linha esticada, recolhe sem pressa. Peixe na mão!"),
    dict(kind='talo'),
    dict(kind='end'),
]
for i, sc in enumerate(SCENES): sc['i'] = i; sc['d'] = D[i]

FISH_X = 860

def frame(cr, sc, t):
    k = sc['kind']; i = sc['i']; m = mouth_at(i, t)
    if k == 'hook':
        bg(cr); header(cr); scenery(cr, t)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 400); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Por que o peixe", 0, -50, 76, (1, 1, 1, 0.92), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "GRANDE ESCAPA?", 0, 60, 100, hexc('#ffd166'))
        cr.restore()
        # peixe pulando no fundo
        jt = (t - 2.2) / 1.1
        if 0 <= jt <= 1:
            fish(cr, 700 + 200 * jt, WATER_Y - 260 * math.sin(PI * jt), 1.3, -0.9 + 1.8 * jt, t, '#7CF5C4', flip=True)
        if 1 < jt < 1.6:
            a = 1 - (jt - 1) / 0.6
            cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(6)
            for q in range(5):
                b = -PI * (0.15 + 0.7 * q / 4)
                cr.move_to(900 + 30 * math.cos(b), WATER_Y + 30 * math.sin(b))
                cr.line_to(900 + 90 * math.cos(b), WATER_Y + 90 * math.sin(b)); cr.stroke()
        tip = rod(cr, t, -1.0 + 0.05 * math.sin(t * 2), 0.1, 'susto' if 2.4 < t < 3.6 else ('marra' if t > 4.6 else 'fala'), m)
        line(cr, tip, (FISH_X - 140, WATER_Y), sag=60)
        bobber(cr, FISH_X - 140, WATER_Y, 4 * math.sin(t * 3))
        tag(cr, "a culpa não é minha", CX, 1530, '#7CF5C4', ease((t - 4.6) / 0.3), 50)
        return
    if k == 'talo':
        bg(cr, 0.25); header(cr); scenery(cr, t)
        brk = 2.6
        if t < brk:
            u = ease(t / brk)
            v = 0.4 + 0.85 * u
            tip = rod(cr, t, -1.0 + 0.25 * u, 0.25 + 0.55 * u, 'esforco', m)
            fx = FISH_X + 15 * math.sin(t * 9)
            line(cr, tip, (fx - 70, WATER_Y + 150), 0)
            fish(cr, fx, WATER_Y + 160, 1.15, 0.15 * math.sin(t * 9), t, '#ffd166')
            tag(cr, "FREIO NO TALO", CX + 170, 1010, '#ff5d7a', ease((t - 0.3) / 0.3), 50)
        else:
            u = t - brk
            v = max(0, 1.25 - u * 3)
            bounce = 0.5 * math.exp(-u * 4) * math.cos(u * 18)
            tip = rod(cr, t, -1.12 + bounce * 0.3, bounce, 'susto', m)
            cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(3)
            cr.move_to(*tip); cr.curve_to(tip[0] + 40, tip[1] + 120, tip[0] - 30, tip[1] + 200, tip[0] + 20, tip[1] + 260); cr.stroke()
            fish(cr, FISH_X + 260 * ease(u / 1.2), WATER_Y + 160 + 40 * u, 1.15, 0, t, '#ffd166', 'calmo')
            if u < 0.5:
                s = ease_out_back(u / 0.3)
                cr.save(); cr.translate(CX + 120, 980); cr.scale(max(s, .001), max(s, .001))
                text_center(cr, "PLEC!", 0, 0, 110, hexc('#ff5d7a'))
                cr.restore()
        gauge(cr, v, t, ease(t / 0.3))
        # "era desse tamanho"
        a = ease((t - 4.2) / 0.3)
        if a > 0:
            cr.set_source_rgba(*hexc('#1d1a2e', 0.9 * a)); rrect(cr, CX - 440, 830, 880, 330, 40); cr.fill()
            text_center(cr, "\"ERA DESSE TAMANHO\"", CX, 905, 54, hexc('#ffd166', a))
            sp = 300 + 60 * ease((t - 4.4) / 0.8)
            for sg in (-1, 1):
                hx = CX + sg * sp
                cr.set_source_rgba(*hexc('#f2c19a', a)); rrect(cr, hx - 30, 950, 60, 120, 28); cr.fill()
            cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(8)
            cr.move_to(CX - sp + 50, 1010); cr.line_to(CX + sp - 50, 1010); cr.stroke()
            for sg in (-1, 1):
                ex = CX + sg * (sp - 50)
                cr.move_to(ex, 1010); cr.line_to(ex - sg * 30, 990); cr.line_to(ex - sg * 30, 1030); cr.close_path(); cr.fill()
            text_center(cr, "2 metros (confia)", CX, 1118, 44, (1, 1, 1, a), cairo.FONT_WEIGHT_NORMAL)
        bubble(cr, "VARA", "Freio no talo + puxão no braço = linha estourada.", CX, 420, 900, *VARAC, t - 0.4)
        a = ease((t - 0.2) / 0.3)
        cr.set_source_rgba(*hexc('#ffd166', a)); rrect(cr, CX - 360, 1600, 720, 100, 50); cr.fill()
        text_center(cr, "VIROU HISTÓRIA", CX, 1673, 60, hexc('#1d1a2e', a))
        return
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 470); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "DOMINGO NO PESQUEIRO", 0, 60, 86, hexc('#ffd166'))
        text_center(cr, "(spoiler: só dá lambari)", 0, 150, 50, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        rod(cr, t, -1.35 + 0.06 * math.sin(t * 2.2), 0.25, 'marra' if 3.2 < t < 4.4 else 'fala', m,
            base=(CX - 200, 1240), L=560)
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 1310, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 1382, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta o maior peixe", CX, 1530, 56, (1, 1, 1, a2))
        text_center(cr, "que você já pegou (de verdade)", CX, 1600, 48, (1, 1, 1, a2), cairo.FONT_WEIGHT_NORMAL)
        return
    bg(cr); header(cr); scenery(cr, t)
    if k == 's1':
        bx = FISH_X - 140
        bite = 1.4; jerk = 2.3
        if t < jerk:
            dip = 0 if t < bite else 26 * abs(math.sin((t - bite) * 14))
            tip = rod(cr, t, -1.0, 0.08, 'calmo' if t < bite else 'susto', m)
            line(cr, tip, (bx, WATER_Y + dip), sag=50)
            bobber(cr, bx, WATER_Y, dip)
            cr.set_source_rgba(1, 1, 1, 0.6); cr.set_line_width(2)
            cr.move_to(bx, WATER_Y + dip); cr.line_to(bx, WATER_Y + 150 + dip); cr.stroke()
            hook_bait(cr, bx, WATER_Y + 150 + dip)
            fx = bx + 200 - 150 * ease(t / bite)
            fish(cr, fx, WATER_Y + 175, 0.9, 0, t, '#7CF5C4')
        else:
            u = t - jerk
            up = ease(u / 0.25)
            tip = rod(cr, t, -1.0 - 0.35 * up, 0.08 + 0.45 * up * min(1, max(0, 1 - (u - 0.3))) + 0.3 * up, 'esforco' if u < 1.2 else 'fala', m)
            fx = bx + 50 + 12 * math.sin(t * 12)
            line(cr, tip, (bx + 10, WATER_Y), sag=0)
            bobber(cr, bx + 10, WATER_Y, 10 * math.sin(t * 10))
            cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(3)
            cr.move_to(bx + 10, WATER_Y); cr.line_to(fx - 60, WATER_Y + 170); cr.stroke()
            fish(cr, fx, WATER_Y + 175, 0.9, 0.2 * math.sin(t * 12), t, '#7CF5C4', 'susto')
            a = ease((u - 0.15) / 0.2)
            s = ease_out_back((u - 0.15) / 0.35)
            if a > 0:
                cr.save(); cr.translate(CX + 180, 1000); cr.scale(max(s, .001), max(s, .001))
                text_center(cr, "FISGOU!", 0, 0, 96, hexc('#ffd166', a))
                cr.restore()
            arr = ease(u / 0.2) * max(0, 1 - (u - 0.8) / 0.4)
            if arr > 0:
                cr.set_source_rgba(*hexc('#6ec6ff', arr)); cr.set_line_width(10)
                cr.move_to(560, 900); cr.line_to(500, 780); cr.stroke()
                cr.move_to(480, 760); cr.line_to(530, 790); cr.line_to(490, 815); cr.close_path(); cr.fill()
    elif k == 's2':
        tug = 0.5 + 0.5 * math.sin(t * 3.1) * math.sin(t * 1.3 + 0.6)
        bend = 0.35 + 0.75 * tug
        tip = rod(cr, t, -0.85, bend, 'esforco' if tug > 0.55 else 'fala', m)
        fx = FISH_X - 40 + 90 * tug; fy = WATER_Y + 190 + 30 * math.sin(t * 2)
        line(cr, tip, (fx - 70, fy), 0)
        fish(cr, fx, fy, 1.0, 0.25 * math.sin(t * 7), t, '#7CF5C4')
        v = 0.3 + 0.35 * tug
        gauge(cr, v, t, ease((t - 0.6) / 0.3))
        tag(cr, "vara envergada = amortecedor", CX + 60, 1530, '#ff8a3d', ease((t - 2.2) / 0.3), 44)
    elif k == 's3':
        run = ease((t - 0.8) / 3.5)
        fx = FISH_X - 80 + 110 * run; fy = WATER_Y + 200 + 20 * math.sin(t * 3)
        slip = 0.8 < t < 4.6
        spin = -t * 18 if slip else 0
        tip = rod(cr, t, -0.85, 1.0 if slip else 0.5, 'esforco' if slip else 'marra', m, spin=spin)
        line(cr, tip, (fx - 70, fy), 0)
        fish(cr, fx, fy, 1.0, 0.2 * math.sin(t * 9), t, '#7CF5C4', 'tonto' if t > 4.6 else 'calmo', flip=False)
        v = 0.35 if t < 0.8 else (0.35 + 0.5 * ease((t - 0.8) / 0.4) if slip else 0.4)
        v += 0.04 * math.sin(t * 20) if slip else 0
        gauge(cr, v, t, ease(t / 0.3))
        if slip:
            a = 0.6 + 0.4 * math.sin(t * 25) ** 2
            text_center(cr, "zzzzzz", 470, 1400, 54, hexc('#ffd166', a))
        tag(cr, "o freio solta linha antes do limite", CX, 1530, '#ff5d7a', ease((t - 1.8) / 0.3), 42)
        if t > 4.6:
            tag(cr, "peixe cansou", FISH_X - 20, WATER_Y - 30, '#7CF5C4', ease((t - 4.6) / 0.3), 44)
    elif k == 's4':
        pull = ease((t - 0.5) / 3.2)
        out_ = ease((t - 3.7) / 0.6)
        fx = FISH_X + 100 - 420 * pull
        fy = WATER_Y + 160 - 80 * pull - 380 * out_
        tip = rod(cr, t, -0.95 - 0.25 * out_, 0.5 - 0.25 * out_, 'feliz' if t < 4.3 else 'marra', m, spin=t * 10 if t < 3.8 else 3.8 * 10)
        size = 0.9 - 0.55 * out_
        line(cr, tip, (fx - 60 * size, fy), 0)
        fish(cr, fx, fy, size, -1.2 * out_, t, '#7CF5C4', 'tonto' if out_ > 0.5 else 'calmo')
        gauge(cr, 0.45 + 0.05 * math.sin(t * 6), t, ease(t / 0.3) * (1 - out_))
        if out_ > 0.5:
            tag(cr, "15 cm", fx + 120, fy + 20, '#ffd166', ease((t - 4.1) / 0.3), 50)
            tag(cr, "pequeno, mas é peixe", CX + 60, 1530, '#7CF5C4', ease((t - 4.6) / 0.3), 44)
    stage(cr, sc['n'], sc['name'], sc['col'], t)
    bubble(cr, "VARA", sc['txt'], CX, 420, 900, *VARAC, t - 0.5)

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
        frame(cr, sc, f / FPS)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() != 0: sys.exit('ffmpeg failed')

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for j, (si, tt) in enumerate([(0, 2.6), (0, 5.0), (1, 1.8), (1, 3.0), (2, 3.0), (3, 3.0), (3, 5.5), (4, 4.8), (5, 1.8), (5, 2.8), (5, 5.5), (6, 2.0)]):
            render_scene(SCENES[si], f'{WORK}/still{j}.png', only_t=tt)
    elif sys.argv[1] == 'scene':
        sc = SCENES[int(sys.argv[3])]; render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
    else:
        import json; json.dump(D, open(f'{WORK}/D.json', 'w'))
        with open(f'{WORK}/list.txt', 'w') as f:
            for sc in SCENES:
                render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
                f.write(f"file 'scene{sc['i']}.mp4'\n")
