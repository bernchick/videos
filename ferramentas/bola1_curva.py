"""A bola, se ela falasse - Ep. 1: por que a bola faz curva (efeito Magnus).
Uso: python3 bola1_curva.py stills|render WORKDIR  (WORKDIR com v0..v6.wav da narração)"""
import cairocffi as cairo, math, subprocess, sys, os
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg)

CX = W / 2
WORK = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/bola'
BR = 105                         # raio da bola
PX, PY, PW, PH = 70, 690, 940, 860   # campo (visto de cima)
GOAL_Y = PY + 40
BALLC = (hexc('#ffffff'), hexc('#1d1a2e'), hexc('#2f9d62'))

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
    txt = "A BOLA, SE ELA FALASSE  •  EP. 1"
    e = cr.text_extents(txt)
    bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

# ---------- campo visto de cima ----------
def pitch(cr, goal=True, shake=0.0, t=0.0):
    cr.set_source_rgba(0, 0, 0, 0.3); rrect(cr, PX + 8, PY + 14, PW, PH, 30); cr.fill()
    for k in range(6):
        cr.set_source_rgba(*hexc('#2f8f4e' if k % 2 == 0 else '#2a8046'))
        cr.rectangle(PX, PY + k * PH / 6, PW, PH / 6 + 1); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.55); cr.set_line_width(5)
    rrect(cr, PX + 20, PY + 20, PW - 40, PH - 40, 14); cr.stroke()
    # grande área
    cr.rectangle(CX - 300, PY + 20, 600, 220); cr.stroke()
    cr.rectangle(CX - 140, PY + 20, 280, 90); cr.stroke()
    cr.new_sub_path(); cr.arc(CX, PY + 240, 90, 0, PI); cr.stroke()
    if goal:
        sx = math.sin(t * 50) * shake * 8
        cr.save(); cr.translate(sx, 0)
        cr.set_source_rgba(1, 1, 1, 0.25); cr.rectangle(CX - 120, PY - 30, 240, 50); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(2)
        for j in range(1, 12):
            cr.move_to(CX - 120 + j * 20, PY - 30); cr.line_to(CX - 120 + j * 20, PY + 20); cr.stroke()
        for j in range(1, 3):
            cr.move_to(CX - 120, PY - 30 + j * 16); cr.line_to(CX + 120, PY - 30 + j * 16); cr.stroke()
        cr.set_source_rgba(1, 1, 1, 0.95); cr.set_line_width(10)
        cr.move_to(CX - 120, PY + 20); cr.line_to(CX - 120, PY - 30); cr.line_to(CX + 120, PY - 30); cr.line_to(CX + 120, PY + 20); cr.stroke()
        cr.restore()

def keeper(cr, x, y, t, dive=0.0):
    # goleiro genérico visto de cima: corpo + braços
    cr.save(); cr.translate(x, y); cr.rotate(-dive * 0.9)
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, -55, -22, 110, 44, 22); cr.fill()
    cr.set_source_rgba(*hexc('#f2c19a')); cr.arc(0, 0, 20, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#ffd166'))
    cr.set_line_width(16); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for s in (-1, 1):
        cr.move_to(s * 50, 0); cr.line_to(s * 85, -20 - 10 * math.sin(t * 6)); cr.stroke()
    cr.restore()

def wall(cr, x, y, t, look=0.0):
    for k in range(3):
        bx = x + (k - 1) * 62
        cr.set_source_rgba(*hexc('#6ec6ff')); rrect(cr, bx - 28, y - 18, 56, 36, 18); cr.fill()
        cr.set_source_rgba(*hexc('#f2c19a')); cr.arc(bx, y, 16, 0, 2 * PI); cr.fill()
    font(cr, 26); cr.set_source_rgba(1, 1, 1, 0.8); cr.move_to(x - 55, y + 52); cr.show_text("barreira")

# ---------- a bola (personagem) ----------
def ball(cr, x, y, t, spin, mood='calmo', mouth=0.0, r=BR, squash=0.0, tilt=0.0):
    cr.save(); cr.translate(x, y)
    cr.set_source_rgba(0, 0, 0, 0.3); cr.save(); cr.scale(1, 0.35); cr.arc(10, r * 2.9, r * 0.95, 0, 2 * PI); cr.restore(); cr.fill()
    cr.rotate(tilt)
    cr.scale(1 + squash, 1 - squash)
    cr.set_source_rgba(*hexc('#f4f2fa')); cr.arc(0, 0, r, 0, 2 * PI); cr.fill()
    # gomos girando (spin = ângulo)
    cr.save(); cr.arc(0, 0, r, 0, 2 * PI); cr.clip()
    for k in range(5):
        a = spin + k * 2 * PI / 5
        px, py = 0.9 * r * math.cos(a), 0.9 * r * math.sin(a)
        cr.set_source_rgba(*hexc('#2b2640'))
        cr.new_sub_path()
        for j in range(5):
            b = a + j * 2 * PI / 5
            cr.line_to(px + 0.3 * r * math.cos(b), py + 0.3 * r * math.sin(b))
        cr.close_path(); cr.fill()
        cr.set_source_rgba(*hexc('#b9b6c6')); cr.set_line_width(3)
        cr.move_to(0.48 * r * math.cos(a + PI / 5), 0.48 * r * math.sin(a + PI / 5))
        cr.line_to(0.78 * r * math.cos(a + PI / 5), 0.78 * r * math.sin(a + PI / 5)); cr.stroke()
    cr.restore()
    # sombreado
    g = cairo.RadialGradient(-r * 0.35, -r * 0.4, r * 0.1, 0, 0, r)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.0); g.add_color_stop_rgba(1, 0.1, 0.08, 0.2, 0.35)
    cr.set_source(g); cr.arc(0, 0, r, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.set_line_width(5); cr.arc(0, 0, r, 0, 2 * PI); cr.stroke()
    cr.set_source_rgba(*hexc('#f4f2fa', 0.9)); cr.arc(0, 4, r * 0.56, 0, 2 * PI); cr.fill()
    face(cr, 0, 0, mood, t, mouth, r / BR)
    cr.restore()

def face(cr, cx, cy, mood, t, mouth, s=1.0):
    cr.save(); cr.translate(cx, cy); cr.scale(s, s)
    ink = hexc('#1d1a2e')
    cr.set_source_rgba(*ink); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    blink = (t % 2.9) < 0.1
    ex, ey = 34, -18
    if mood in ('calmo', 'fala', 'feliz'):
        for sg in (-1, 1):
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(sg * ex, ey, 17, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*ink)
            if blink: cr.move_to(sg * ex - 12, ey); cr.line_to(sg * ex + 12, ey); cr.stroke()
            else: cr.arc(sg * ex + 3, ey + 2, 9, 0, 2 * PI); cr.fill()
    elif mood == 'tonto':
        for sg in (-1, 1):
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(sg * ex, ey, 17, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*ink); cr.set_line_width(4)
            for k in range(3):
                cr.new_sub_path(); cr.arc(sg * ex, ey, 3 + k * 5, t * 9, t * 9 + 4.5); cr.stroke()
            cr.set_line_width(8)
    elif mood == 'susto':
        for sg in (-1, 1):
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(sg * ex, ey, 21, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*ink); cr.arc(sg * ex, ey, 5, 0, 2 * PI); cr.fill()
    elif mood == 'marra':   # olhar convencido
        for sg in (-1, 1):
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(sg * ex, ey, 17, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*ink); cr.arc(sg * ex + 6, ey + 3, 9, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*hexc('#f4f2fa')); cr.rectangle(sg * ex - 20, ey - 22, 40, 16); cr.fill()
            cr.set_source_rgba(*ink); cr.move_to(sg * ex - 18, ey - 6); cr.line_to(sg * ex + 18, ey - 6); cr.stroke()
    # boca: abre com a voz
    m = max(0.0, min(1.0, mouth))
    my = 34
    if m > 0.08:
        cr.set_source_rgba(*hexc('#5a1630'))
        cr.save(); cr.translate(0, my); cr.scale(1, 0.25 + 0.75 * m); cr.arc(0, 0, 22, 0, 2 * PI); cr.restore(); cr.fill()
        cr.set_source_rgba(*hexc('#ff7a90')); cr.save(); cr.translate(0, my + 8 * m); cr.scale(1, 0.4); cr.arc(0, 0, 11, 0, PI); cr.restore(); cr.fill()
    elif mood == 'susto':
        cr.arc(0, my, 10, 0, 2 * PI); cr.fill()
    elif mood == 'tonto':
        cr.move_to(-18, my); cr.curve_to(-8, my - 8, 8, my + 8, 18, my); cr.stroke()
    else:
        cr.new_sub_path(); cr.arc(0, my - 14, 22, 0.2 * PI, 0.8 * PI); cr.stroke()
    cr.restore()

def arrow(cr, x1, y1, x2, y2, col, a=1.0, w=12):
    cr.set_source_rgba(*hexc(col, a)); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x1, y1); cr.line_to(x2, y2); cr.stroke()
    ang = math.atan2(y2 - y1, x2 - x1)
    cr.move_to(x2 + 8 * math.cos(ang), y2 + 8 * math.sin(ang))
    cr.line_to(x2 - 34 * math.cos(ang - 0.5), y2 - 34 * math.sin(ang - 0.5))
    cr.line_to(x2 - 34 * math.cos(ang + 0.5), y2 - 34 * math.sin(ang + 0.5)); cr.close_path(); cr.fill()

def foot(cr, x, y, ang, a=1.0):
    # chuteira genérica (sem marca), vista de cima
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    cr.set_source_rgba(*hexc('#ff5d7a', a))
    cr.move_to(-40, 90); cr.curve_to(-50, 0, -40, -70, 0, -80); cr.curve_to(40, -70, 48, 0, 40, 90); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc('#f2f0f8', a)); cr.rectangle(-48, 90, 96, 60); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a * 0.5)); cr.set_line_width(4)
    for j in range(3): cr.move_to(-22, -20 + j * 26); cr.line_to(22, -20 + j * 26); cr.stroke()
    cr.restore()

# ---------- trajetória da curva (bezier) ----------
P0 = (CX + 40, PY + PH - 110)          # pé
P1 = (CX + 470, PY + 420)              # controle: abre por fora da barreira
P2 = (CX - 85, GOAL_Y - 20)            # cantinho do gol
def bez(u):
    x = (1 - u) ** 2 * P0[0] + 2 * (1 - u) * u * P1[0] + u * u * P2[0]
    y = (1 - u) ** 2 * P0[1] + 2 * (1 - u) * u * P1[1] + u * u * P2[1]
    return x, y

def stage(cr, n, name, col, t):
    a = ease(t / 0.3)
    font(cr, 64)
    txt = f"{n}/4  {name}"
    e = cr.text_extents(txt)
    bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1590, bw, 100, 50); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1663); cr.show_text(txt)

SCENES = [
    dict(kind='hook'),
    dict(n=1, name='O CHUTE', col='#6ec6ff', kind='s1',
         txt="Chutou com a parte de dentro do pé, de lado? Eu saio girando."),
    dict(n=2, name='O GIRO', col='#ff8a3d', kind='s2',
         txt="Girando, eu arrasto o ar. Um lado passa rápido, o outro devagar."),
    dict(n=3, name='A CURVA', col='#ff5d7a', kind='s3',
         txt="A pressão diferente me empurra pro lado. Efeito Magnus!"),
    dict(n=4, name='O GOL', col='#7CF5C4', kind='s4',
         txt="Passo por fora da barreira e volto pro cantinho. Desculpa, goleiro."),
    dict(kind='bico'),
    dict(kind='end'),
]
for i, sc in enumerate(SCENES): sc['i'] = i; sc['d'] = D[i]

def frame(cr, sc, t):
    k = sc['kind']; i = sc['i']; m = mouth_at(i, t)
    if k == 'hook':
        bg(cr); header(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 400); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Por que a bola", 0, -40, 76, (1, 1, 1, 0.92), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "FAZ CURVA?", 0, 60, 104, hexc('#ffd166'))
        cr.restore()
        bounce = abs(math.sin(t * 3.2)) * 140
        sq = 0.12 * max(0, 1 - abs(math.sin(t * 3.2)) * 6)
        ball(cr, CX, 1250 - bounce, t, t * 1.5, 'fala' if t < 3.4 else 'marra', m, r=150, squash=sq)
        a = ease((t - 3.4) / 0.3)
        text_center(cr, "é física, não mágica", CX, 1560, 56, hexc('#7CF5C4', a))
        return
    if k == 'bico':
        bg(cr, 0.25); header(cr)
        pitch(cr, goal=True)
        kick = 1.2
        if t < kick:
            fx, fy = CX, PY + PH + 40 - 160 * ease(t / kick)
            foot(cr, fx, fy, 0)
            ball(cr, CX, PY + PH - 140, t, 0, 'susto', m)
        else:
            u = (t - kick)
            foot(cr, CX, PY + PH - 120 + 40 * ease(u / 0.6), 0, max(0, 1 - u))
            # sem giro: trajetória que balança sem padrão e some por cima
            x = CX + 160 * math.sin(u * 5.1) * min(1, u) + 90 * math.sin(u * 8.7) * min(1, u)
            y = PY + PH - 140 - u * 230
            r = BR * (1 + 0.25 * min(1, u / 2))
            if y > PY - 260:
                ball(cr, x, max(y, PY - 250), t, 0.4 * math.sin(u * 7), 'tonto', m, r=r, tilt=0.3 * math.sin(u * 6))
        text_center(cr, "chute de BICO = sem giro", CX, PY + PH - 50, 52, hexc('#ffd166', ease((t - 1.6) / 0.3)))
        a = ease((t - 4.6) / 0.3)
        if a > 0:
            cr.set_source_rgba(*hexc('#1d1a2e', 0.85 * a)); rrect(cr, CX - 380, PY + 420, 760, 220, 40); cr.fill()
            # telhado
            cr.set_source_rgba(*hexc('#ff8a3d', a))
            cr.move_to(CX - 120, PY + 530); cr.line_to(CX, PY + 450); cr.line_to(CX + 120, PY + 530); cr.close_path(); cr.fill()
            cr.set_source_rgba(*hexc('#f4f2fa', a)); cr.rectangle(CX - 90, PY + 530, 180, 45); cr.fill()
            text_center(cr, "telhado do vizinho", CX, PY + 622, 44, (1, 1, 1, a))
        bubble(cr, "BOLA", "De bico eu saio sem giro e vou pra onde eu quiser.", CX, 420, 900, *BALLC, t - 0.4)
        a = ease((t - 0.2) / 0.3)
        cr.set_source_rgba(*hexc('#ffd166', a)); rrect(cr, CX - 300, 1590, 600, 100, 50); cr.fill()
        text_center(cr, "BICO = LOTERIA", CX, 1663, 60, hexc('#1d1a2e', a))
        return
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 560); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "A PELADA DE DOMINGO", 0, 60, 88, hexc('#ffd166'))
        text_center(cr, "(spoiler: eu sofro)", 0, 150, 50, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        ball(cr, CX, 900, t, t * 0.8, 'tonto' if 2.5 < t < 4 else 'fala', m, r=110)
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 1100, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 1172, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta o pior chute", CX, 1350, 56, (1, 1, 1, a2))
        text_center(cr, "que você já deu", CX, 1420, 56, (1, 1, 1, a2))
        return
    bg(cr, 0.1 if k == 's3' else 0.0); header(cr)
    if k == 's1':
        pitch(cr, goal=False)
        hit = 1.6
        bx, by = CX + 40, PY + 520
        if t < hit:
            p = ease(t / hit)
            foot(cr, bx - 260 + 150 * p, by + 260 - 140 * p, -0.9)
            ball(cr, bx, by, t, 0, 'calmo', m)
        else:
            u = t - hit
            foot(cr, bx - 110 - 60 * ease(u / 0.5), by + 120 + 60 * ease(u / 0.5), -0.9, max(0, 1 - u / 0.8))
            spin = -(u * 7 + u * u * 0.5)
            ball(cr, bx + 30 * ease(u / 0.4), by - 20 * ease(u / 0.4), t, spin, 'tonto' if u > 2.0 else 'susto', m,
                 squash=0.15 * max(0, 1 - u / 0.25))
            a = ease((u - 0.3) / 0.3)
            cr.set_source_rgba(*hexc('#ffd166', a)); cr.set_line_width(8)
            for j in range(2):
                cr.new_sub_path(); cr.arc_negative(bx + 30, by - 20, BR + 30 + j * 24, -0.3 - j - u * 4, -2.2 - j - u * 4); cr.stroke()
            text_center(cr, "GIRANDO", bx + 30, by + BR + 110, 52, hexc('#ffd166', a))
    elif k == 's2':
        pitch(cr, goal=False)
        bx, by = CX, PY + 470
        # ar passando (visto de cima, a bola indo pra cima => ar desce em relação a ela)
        for lane in range(-4, 5):
            if lane == 0: continue
            side = 1 if lane > 0 else -1
            fast = side < 0   # lado esquerdo: giro a favor do ar
            sp = 520 if fast else 190
            xo = bx + lane * 55 + side * (BR - 30)
            a = ease((t - 0.6) / 0.5) * (0.95 if fast else 0.6)
            for j in range(4):
                y0 = PY + ((t * sp + j * 230 + lane * 40) % (PH))
                cr.set_source_rgba(*hexc('#8fd3ff', a)); cr.set_line_width(7 if fast else 5)
                ln = 110 if fast else 50
                bend = side * 40 * math.exp(-((y0 - by) / 160) ** 2)
                cr.move_to(xo + bend, y0); cr.line_to(xo + bend, min(y0 + ln, PY + PH - 10)); cr.stroke()
        ball(cr, bx, by, t, -t * 7, 'fala', m)
        a1 = ease((t - 2.6) / 0.3); a2 = ease((t - 3.6) / 0.3)
        cr.set_source_rgba(*hexc('#1d1a2e', 0.8 * a1)); rrect(cr, PX + 30, PY + PH - 210, 380, 160, 24); cr.fill()
        text_center(cr, "+ rápido", PX + 220, PY + PH - 145, 50, hexc('#8fd3ff', a1))
        text_center(cr, "− pressão", PX + 220, PY + PH - 80, 44, (1, 1, 1, a1), cairo.FONT_WEIGHT_NORMAL)
        cr.set_source_rgba(*hexc('#1d1a2e', 0.8 * a2)); rrect(cr, PX + PW - 410, PY + PH - 210, 380, 160, 24); cr.fill()
        text_center(cr, "+ devagar", PX + PW - 220, PY + PH - 145, 50, hexc('#ffd166', a2))
        text_center(cr, "+ pressão", PX + PW - 220, PY + PH - 80, 44, (1, 1, 1, a2), cairo.FONT_WEIGHT_NORMAL)
    elif k == 's3':
        pitch(cr, goal=False)
        bx, by = CX + 60, PY + 520
        push = ease((t - 1.6) / 2.2)
        x = bx - 220 * push
        y = by - 160 * push
        # rastro da curva
        cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(6); cr.set_dash([16, 16])
        cr.move_to(bx, by + 260)
        cr.curve_to(bx + 10, by + 120, bx, by, x, y); cr.stroke(); cr.set_dash([])
        ball(cr, x, y, t, -t * 7, 'fala' if t < 4 else 'marra', m)
        a = ease((t - 0.8) / 0.4) * (0.6 + 0.4 * math.sin(t * 8) ** 2)
        arrow(cr, x + BR + 170, y, x + BR + 30, y, '#ff5d7a', a, 16)
        text_center(cr, "empurrão", x + BR + 120, y - 50, 40, hexc('#ff5d7a', ease((t - 0.8) / 0.4)))
        a3 = ease((t - 2.4) / 0.4)
        cr.set_source_rgba(*hexc('#1d1a2e', 0.85 * a3)); rrect(cr, CX - 330, PY + PH - 200, 660, 130, 30); cr.fill()
        text_center(cr, "EFEITO MAGNUS", CX, PY + PH - 112, 64, hexc('#ffd166', a3))
    elif k == 's4':
        q = max(0.0, min(1.0, (t - 0.7) / 2.8)); u = q * q * (3 - 2 * q)
        gol = t > 3.5
        pitch(cr, goal=True, shake=max(0, 1 - (t - 3.5) / 0.8) if gol else 0, t=t)
        wall(cr, CX + 20, PY + 430, t)
        kx = CX + 230 * ease((t - 2.5) / 0.6)
        keeper(cr, kx, PY + 95, t, dive=-ease((t - 2.5) / 0.6))
        # rastro
        cr.set_source_rgba(1, 1, 1, 0.55); cr.set_line_width(6); cr.set_dash([14, 14])
        cr.move_to(*P0)
        n = 30
        for j in range(1, int(n * u) + 1): cr.line_to(*bez(j / n))
        cr.stroke(); cr.set_dash([])
        x, y = bez(u)
        r = BR * (0.75 - 0.2 * u)
        ball(cr, x, y, t, -t * 7, 'marra' if gol else 'fala', m, r=r)
        if gol:
            a = ease((t - 3.5) / 0.25)
            s = ease_out_back((t - 3.5) / 0.4)
            cr.save(); cr.translate(CX, PY + 680); cr.scale(max(s, .001), max(s, .001))
            text_center(cr, "GOOOL", 0, 0, 120, hexc('#ffd166', a))
            cr.restore()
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
        frame(cr, sc, f / FPS)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() != 0: sys.exit('ffmpeg failed')

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for j, (si, tt) in enumerate([(0, 3.8), (1, 2.6), (2, 4.0), (3, 4.5), (4, 2.0), (4, 4.2), (5, 3.0), (5, 5.5), (6, 2.0)]):
            render_scene(SCENES[si], f'{WORK}/still{j}.png', only_t=tt)
    elif sys.argv[1] == 'scene':
        sc = SCENES[int(sys.argv[3])]; render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
    else:
        import json; json.dump(D, open(f'{WORK}/D.json', 'w'))
        with open(f'{WORK}/list.txt', 'w') as f:
            for sc in SCENES:
                render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
                f.write(f"file 'scene{sc['i']}.mp4'\n")
