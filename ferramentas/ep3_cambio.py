"""Seu carro, se ele falasse - Ep. 3: o câmbio.
Uso: python3 ep3_cambio.py stills|render|scene N WORKDIR  (WORKDIR com v0..v6.wav da narração)"""
import cairocffi as cairo, math, subprocess, sys, os, json
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg)

CX = W / 2
WORK = sys.argv[-1] if len(sys.argv) > 2 else '/home/claude/cambio'
CAM = (hexc('#ffffff'), hexc('#1d1a2e'), hexc('#3d6fb0'))
HB = (110, 640, 860, 900)          # carcaça (x, y, w, h)
WIN = (150, 860, 780, 540)          # janela com as engrenagens
GY = 1130                           # altura dos eixos
MOD = 7.5                           # raio primitivo = dentes * MOD
SETS = {1: (12, 32), 2: (17, 27), 3: (20, 24), 4: (22, 22), 5: (25, 19)}   # todos somam 44 -> mesma distância entre eixos
WIN_SPEED = 3.2                     # rad/s do eixo de entrada (motor)
FMAX, VMAX = 32 / 12, 25 / 19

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
    txt = "SEU CARRO, SE ELE FALASSE  •  EP. 3"
    e = cr.text_extents(txt)
    bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

# ---------- rosto com boca sincronizada ----------
def face(cr, cx, cy, mood, t, mouth, s=1.4):
    cr.save(); cr.translate(cx, cy); cr.scale(s, s)
    ink = hexc('#1d1a2e')
    cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    blink = (t % 2.9) < 0.1
    ex, ey = 36, -18
    for sg in (-1, 1):
        rr = 21 if mood == 'susto' else 17
        cr.set_source_rgba(1, 1, 1, 1); cr.arc(sg * ex, ey, rr, 0, 2 * PI); cr.fill()
        cr.set_source_rgba(*ink); cr.set_line_width(3); cr.arc(sg * ex, ey, rr, 0, 2 * PI); cr.stroke(); cr.set_line_width(8)
        if mood == 'susto':
            cr.arc(sg * ex, ey, 5, 0, 2 * PI); cr.fill()
        elif mood == 'tonto':
            cr.set_line_width(4)
            for k in range(3):
                cr.new_sub_path(); cr.arc(sg * ex, ey, 3 + k * 5, t * 9, t * 9 + 4.5); cr.stroke()
            cr.set_line_width(8)
        elif blink and mood != 'bravo':
            cr.move_to(sg * ex - 12, ey); cr.line_to(sg * ex + 12, ey); cr.stroke()
        else:
            cr.arc(sg * ex + 3, ey + 2, 9, 0, 2 * PI); cr.fill()
        if mood == 'bravo':
            cr.move_to(sg * (ex + 22), ey - 30); cr.line_to(sg * (ex - 18), ey - 16); cr.stroke()
        elif mood == 'marra':
            cr.move_to(sg * ex - 18, ey - 8); cr.line_to(sg * ex + 18, ey - 8); cr.stroke()
    m = max(0.0, min(1.0, mouth)); my = 36
    if m > 0.08:
        cr.set_source_rgba(*hexc('#5a1630'))
        cr.save(); cr.translate(0, my); cr.scale(1, 0.25 + 0.75 * m); cr.arc(0, 0, 22, 0, 2 * PI); cr.restore(); cr.fill()
        cr.set_source_rgba(*hexc('#ff7a90')); cr.save(); cr.translate(0, my + 8 * m); cr.scale(1, 0.4); cr.arc(0, 0, 11, 0, PI); cr.restore(); cr.fill()
    elif mood == 'susto':
        cr.set_source_rgba(*ink); cr.arc(0, my, 10, 0, 2 * PI); cr.fill()
    elif mood == 'bravo':
        cr.set_source_rgba(*ink); cr.new_sub_path(); cr.arc(0, my + 14, 20, 1.2 * PI, 1.8 * PI); cr.stroke()
    else:
        cr.set_source_rgba(*ink); cr.new_sub_path(); cr.arc(0, my - 14, 22, 0.2 * PI, 0.8 * PI); cr.stroke()
    cr.restore()

# ---------- engrenagens ----------
def gear(cr, cx, cy, n, ang, col, a=1.0, glow=0.0):
    r = n * MOD; p = 2 * PI / n; ro, ri = r + 10, r - 11
    if glow > 0:
        cr.set_source_rgba(*hexc('#ffd166', 0.35 * glow)); cr.arc(cx, cy, ro + 22, 0, 2 * PI); cr.fill()
    cr.new_path()
    for k in range(n):
        b = ang + k * p
        for (da, rad) in ((-0.5, ri), (-0.28, ri), (-0.16, ro), (0.16, ro), (0.28, ri)):
            x = cx + rad * math.cos(b + da * p); y = cy + rad * math.sin(b + da * p)
            if k == 0 and da == -0.5: cr.move_to(x, y)
            else: cr.line_to(x, y)
    cr.close_path(); cr.set_source_rgba(*hexc(col, a)); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.18 * a); cr.arc(cx, cy, ri - 14, 0, 2 * PI); cr.fill()
    if r > 80:   # furos de alívio, mostram o giro
        for k in range(5):
            b = ang + k * 2 * PI / 5
            cr.set_source_rgba(*hexc('#1a1630', a)); cr.arc(cx + (r * 0.52) * math.cos(b), cy + (r * 0.52) * math.sin(b), r * 0.14, 0, 2 * PI); cr.fill()
    else:
        cr.set_source_rgba(*hexc('#1a1630', a)); cr.set_line_width(8)
        cr.move_to(cx + 20 * math.cos(ang), cy + 20 * math.sin(ang)); cr.line_to(cx + (r - 26) * math.cos(ang), cy + (r - 26) * math.sin(ang)); cr.stroke()
    cr.set_source_rgba(*hexc('#e9e6f2', a)); cr.arc(cx, cy, 22, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#1a1630', a)); cr.arc(cx, cy, 9, 0, 2 * PI); cr.fill()

def mesh(a1, n1, n2, th):
    return -(a1 - th) * n1 / n2 + th + PI + PI / n2

def pair_pos(g):
    n1, n2 = SETS[g]; C = (n1 + n2) * MOD
    x1 = CX - C + n1 * MOD
    return x1, x1 + C

def draw_pair(cr, g, a_in, alpha=1.0, dy=0.0, glow=0.0):
    n1, n2 = SETS[g]; x1, x2 = pair_pos(g)
    gear(cr, x1, GY + dy, n1, a_in, '#ffd166', alpha)
    gear(cr, x2, GY + dy, n2, mesh(a_in, n1, n2, 0), '#6ec6ff', alpha, glow)
    return x1, x2

def bars(cr, force, speed, a=1.0):
    font(cr, 30)
    for k, (lab, v, col) in enumerate((("FORÇA", force, '#ff8a3d'), ("VELOCIDADE", speed, '#7CF5C4'))):
        y = 1428 + k * 52
        cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(160, y + 26); cr.show_text(lab)
        cr.set_source_rgba(*hexc('#1a1630', 0.35 * a)); rrect(cr, 400, y, 520, 34, 17); cr.fill()
        cr.set_source_rgba(*hexc(col, a)); rrect(cr, 400, y, max(34, 520 * max(0, min(1, v))), 34, 17); cr.fill()

HPOS = {'N': (1, 0.5), 1: (0, 0), 2: (0, 1), 3: (1, 0), 4: (1, 1), 5: (2, 0), 'R': (2, 1)}

def hpattern(cr, pos_from, pos_to, u):
    x0, y0, sx, sy = 790, 680, 55, 110
    cr.set_source_rgba(*hexc('#1d1a2e', 0.55)); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x0, y0 + sy / 2); cr.line_to(x0 + 2 * sx, y0 + sy / 2); cr.stroke()
    for c in range(3):
        cr.move_to(x0 + c * sx, y0); cr.line_to(x0 + c * sx, y0 + sy); cr.stroke()
    font(cr, 22); cr.set_source_rgba(*hexc('#1d1a2e', 0.8))
    for k, (c, r) in HPOS.items():
        if k == 'N': continue
        cr.move_to(x0 + c * sx - 7, y0 + (-12 if r == 0 else sy + 30)); cr.show_text(str(k))
    def xy(p):
        c, r = HPOS[p]; return x0 + c * sx, y0 + r * sy
    a, b = xy(pos_from), xy(pos_to); u = ease(u)
    # passa pelo neutro (como na alavanca de verdade)
    n = (a[0], y0 + sy / 2); m = (b[0], y0 + sy / 2)
    pts = [a, n, m, b]
    seg = min(2, int(u * 3)); f = u * 3 - seg if u < 1 else 1; seg = 2 if u >= 1 else seg
    px = pts[seg][0] + (pts[seg + 1][0] - pts[seg][0]) * f; py = pts[seg][1] + (pts[seg + 1][1] - pts[seg][1]) * f
    cr.set_source_rgba(*hexc('#ff5d7a')); cr.arc(px, py, 17, 0, 2 * PI); cr.fill()

def clutch_lamp(cr, on):
    x, y = 150, 690
    cr.set_source_rgba(*hexc('#ff5d7a' if on else '#1d1a2e', 1 if on else 0.25)); rrect(cr, x, y, 200, 56, 28); cr.fill()
    font(cr, 24); cr.set_source_rgba(*hexc('#ffffff' if on else '#1d1a2e', 1 if on else 0.6))
    cr.move_to(x + 22, y + 37); cr.show_text("EMBREAGEM")

def housing(cr, t, mood, mouth, shake=0.0):
    sx = math.sin(t * 60) * shake * 10; sy = math.cos(t * 53) * shake * 6
    cr.translate(sx, sy)
    x, y, w, h = HB
    cr.set_source_rgba(0, 0, 0, 0.35); rrect(cr, x + 10, y + 16, w, h, 60); cr.fill()
    cr.set_source_rgba(*hexc('#c9c4d8')); rrect(cr, x, y, w, h, 60); cr.fill()
    cr.set_source_rgba(*hexc('#b3adc6'))
    for k in range(4):   # aletas da carcaça
        cr.rectangle(x + 40 + k * 26, y + 120, 12, 70); cr.fill()
    for bx, by in ((x + 30, y + 30), (x + w - 30, y + 30), (x + 30, y + h - 30), (x + w - 30, y + h - 30)):
        cr.set_source_rgba(*hexc('#8e88a6')); cr.arc(bx, by, 11, 0, 2 * PI); cr.fill()
    wx, wy, ww, wh = WIN
    cr.set_source_rgba(*hexc('#1a1630')); rrect(cr, wx, wy, ww, wh, 34); cr.fill()
    face(cr, CX, 760, mood, t, mouth)

def labels(cr, x1, x2, a=1.0, l2="pras rodas"):
    font(cr, 28); cr.set_source_rgba(*hexc('#ffd166', 0.85 * a)); cr.move_to(x1 - 55, 900); cr.show_text("do motor")
    e = cr.text_extents(l2); cr.set_source_rgba(*hexc('#6ec6ff', 0.85 * a)); cr.move_to(min(x2 - e[4] / 2, 915 - e[4]), 1390); cr.show_text(l2)

def stage(cr, n, name, col, t):
    a = ease(t / 0.3)
    font(cr, 64)
    txt = f"{n}/4  {name}" if n else name
    e = cr.text_extents(txt)
    bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1600, bw, 100, 50); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1673); cr.show_text(txt)

def ratio_tag(cr, g, a=1.0):
    n1, n2 = SETS[g]
    txt = f"{n1} dentes → {n2} dentes"
    font(cr, 30); e = cr.text_extents(txt)
    cr.set_source_rgba(1, 1, 1, 0.75 * a); cr.move_to(CX - e[4] / 2, 1770); cr.show_text(txt)

def hand(cr, x, y, press):
    cr.save(); cr.translate(x, y + 10 * press)
    cr.set_source_rgba(*hexc('#f4f2fa')); rrect(cr, -70, -40, 140, 70, 34); cr.fill()
    for k in range(4):
        rrect(cr, -66 + k * 34, -4, 30, 58, 15); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', 0.4)); cr.set_line_width(4)
    for k in range(1, 4):
        cr.move_to(-66 + k * 34 - 2, 10); cr.line_to(-66 + k * 34 - 2, 48); cr.stroke()
    cr.restore()

SCENES = [
    dict(kind='hook'),
    dict(n=1, name='PRIMEIRA', col='#ff8a3d', kind='s1',
         txt="Pequena gira grandona: devagar, mas com muita força."),
    dict(n=2, name='MARCHA ALTA', col='#7CF5C4', kind='s2',
         txt="Grande gira pequena: menos força, mais velocidade."),
    dict(n=3, name='A TROCA', col='#ffd166', kind='s3',
         txt="Embreagem solta o motor. O sincronizador iguala o giro e engata."),
    dict(n=4, name='A RÉ', col='#ff5d7a', kind='s4',
         txt="Uma engrenagem a mais no meio inverte o giro."),
    dict(kind='mao'),
    dict(kind='end'),
]
for i, sc in enumerate(SCENES): sc['i'] = i; sc['d'] = D[i]

def gscale(cr, f):
    cr.translate(CX, GY); cr.scale(f, f); cr.translate(-CX, -GY)

def frame(cr, sc, t):
    k = sc['kind']; i = sc['i']; m = mouth_at(i, t)
    a_in = t * WIN_SPEED
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 640); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "A EMBREAGEM", 0, 70, 116, hexc('#ffd166'))
        text_center(cr, "(coitada, vive sendo pisada)", 0, 160, 50, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 1000, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 1072, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta qual peça", CX, 1260, 56, (1, 1, 1, a2))
        text_center(cr, "você quer ver depois", CX, 1330, 56, (1, 1, 1, a2))
        # câmbio pequenininho dando tchau
        cr.save(); cr.translate(CX, 1560); cr.scale(0.5, 0.5); cr.translate(-CX, -760)
        cr.set_source_rgba(*hexc('#c9c4d8')); rrect(cr, CX - 220, 640, 440, 260, 60); cr.fill()
        face(cr, CX, 760, 'calmo', t, m)
        cr.restore()
        return
    if k == 'hook':
        bg(cr); header(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 360); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "O turbo disse que eu tenho", 0, -40, 60, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "marcha pra tudo.", 0, 46, 72, (1, 1, 1, 1))
        cr.restore()
        ts = 3.4
        if t > ts:
            s2 = ease_out_back((t - ts) / 0.45)
            cr.save(); cr.translate(CX, 545); cr.scale(max(s2, .001), max(s2, .001))
            text_center(cr, "E TENHO MESMO.", 0, 0, 76, hexc('#ffd166', ease((t - ts) / 0.3)))
            cr.restore()
        # passa por todas as marchas
        g = 1 + min(4, max(0, int((t - 1.0) / 1.0)))
        tg = (t - 1.0) % 1.0 if 1.0 < t < 5.0 else 1.0
        bravo = t > 5.6
        cr.save(); housing(cr, t, 'bravo' if bravo else ('marra' if t > ts else 'calmo'), m)
        clutch_lamp(cr, bravo and (t % 0.6) < 0.3)
        pop = 1 - 0.06 * max(0, 1 - tg / 0.25)
        cr.save(); gscale(cr, pop); x1, x2 = draw_pair(cr, g, a_in); cr.restore()
        labels(cr, x1, x2)
        n1, n2 = SETS[g]
        bars(cr, (n2 / n1) / FMAX, (n1 / n2) / VMAX)
        hpattern(cr, max(1, g - 1) if g > 1 else 'N', g, min(1, tg / 0.4))
        cr.restore()
        if bravo:
            a = ease((t - 5.6) / 0.3)
            cr.set_source_rgba(*hexc('#ff5d7a', a)); rrect(cr, CX - 360, 1600, 720, 100, 50); cr.fill()
            text_center(cr, "PISA NA EMBREAGEM!", CX, 1673, 58, hexc('#ffffff', a))
        return
    if k == 's1' or k == 's2':
        bg(cr); header(cr)
        g = 1 if k == 's1' else 5
        cr.save(); housing(cr, t, 'feliz' if k == 's2' else 'calmo', m)
        clutch_lamp(cr, False)
        x1, x2 = draw_pair(cr, g, a_in); labels(cr, x1, x2)
        n1, n2 = SETS[g]; p = ease((t - 0.6) / 1.2)
        bars(cr, p * (n2 / n1) / FMAX, p * (n1 / n2) / VMAX)
        hpattern(cr, 'N' if g == 1 else 4, g, min(1, t / 0.8))
        cr.restore()
        stage(cr, sc['n'], sc['name'], sc['col'], t); ratio_tag(cr, g, ease((t - 1) / 0.4))
        bubble(cr, "CÂMBIO", sc['txt'], CX, 420, 900, *CAM, t - 0.5)
        return
    if k == 's3':
        bg(cr); header(cr)
        T_CL, T_OUT, T_IN, T_SYNC, T_ENG, T_REL, T_GRIND = 1.4, 2.2, 3.4, 4.0, 6.6, 7.4, 9.3
        clutch = T_CL < t < T_REL
        grind = T_GRIND < t < T_GRIND + 1.2
        mood = 'susto' if grind else ('forca' if clutch else 'calmo')
        cr.save(); housing(cr, t, 'susto' if grind else ('calmo' if not clutch else 'marra'), m, shake=0.5 if grind else 0)
        clutch_lamp(cr, clutch)
        # motor desacoplado: o eixo de entrada perde giro
        if t < T_CL: w = WIN_SPEED; a = t * w
        else:
            a = T_CL * WIN_SPEED + (min(t, T_REL) - T_CL) * WIN_SPEED * 0.45 + max(0, t - T_REL) * WIN_SPEED
        if t < T_IN:
            u = ease((t - T_OUT) / 0.9)
            x1, x2 = draw_pair(cr, 1, a, 1 - u, 160 * u)
        else:
            u = ease((t - T_IN) / 0.8)
            sync = max(0, min(1, (t - T_SYNC) / (T_ENG - T_SYNC)))
            glow = 1 if T_SYNC < t < T_ENG else 0
            x1, x2 = draw_pair(cr, 2, a, u, -160 * (1 - u) if t < T_SYNC else 0, glow * (0.6 + 0.4 * math.sin(t * 14)))
            if T_SYNC < t < T_ENG + 0.6:
                font(cr, 34); txt = "sincronizando..." if t < T_ENG else "ENGATOU!"
                e = cr.text_extents(txt)
                cr.set_source_rgba(*hexc('#ffd166')); cr.move_to(CX - e[4] / 2, 960); cr.show_text(txt)
        if grind:
            # faíscas no ponto de contato
            n1, n2 = SETS[2]; px = x1 + n1 * MOD
            for j in range(10):
                ang = j * 0.63 + t * 20; ln = 30 + 30 * ((j * 37) % 10) / 10
                cr.set_source_rgba(*hexc('#ffd166')); cr.set_line_width(5)
                cr.move_to(px, GY); cr.line_to(px + ln * math.cos(ang), GY + ln * math.sin(ang)); cr.stroke()
            font(cr, 44); cr.set_source_rgba(*hexc('#ff5d7a')); cr.move_to(CX - 120, 980); cr.show_text("CRÉC CRÉC")
        labels(cr, x1, x2, 1.0)
        g = 1 if t < T_IN else 2
        n1, n2 = SETS[g]
        bars(cr, (n2 / n1) / FMAX, (n1 / n2) / VMAX)
        hpattern(cr, 1, 2, max(0, min(1, (t - T_OUT) / (T_ENG - T_OUT))))
        cr.restore()
        stage(cr, sc['n'], sc['name'], sc['col'], t)
        bubble(cr, "CÂMBIO", sc['txt'], CX, 420, 900, *CAM, t - 0.5)
        return
    if k == 's4':
        bg(cr, 0.15); header(cr)
        cr.save(); housing(cr, t, 'calmo', m)
        clutch_lamp(cr, t < 1.6)
        ni, nd, no = 12, 10, 22
        xi, yi = 300, GY + 40
        th1 = -0.70; th2 = 0.62
        xd = xi + (ni + nd) * MOD * math.cos(th1); yd = yi + (ni + nd) * MOD * math.sin(th1)
        xo = xd + (nd + no) * MOD * math.cos(th2); yo = yd + (nd + no) * MOD * math.sin(th2)
        go = t > 1.6
        a = max(0, t - 1.6) * WIN_SPEED
        ad = mesh(a, ni, nd, th1); ao = mesh(ad, nd, no, th2)
        slide = ease((t - 0.4) / 0.9)
        gear(cr, xi, yi, ni, a, '#ffd166')
        gear(cr, xo, yo, no, ao, '#6ec6ff')
        gear(cr, xd, yd - 140 * (1 - slide), nd, ad, '#ff8a3d', slide)
        font(cr, 28)
        cr.set_source_rgba(*hexc('#ff8a3d', slide)); cr.move_to(xd + 80, yd - 70); cr.show_text("engrenagem da ré")
        cr.set_source_rgba(*hexc('#ffd166', 0.85)); cr.move_to(xi - 60, yi + 135); cr.show_text("do motor")
        cr.set_source_rgba(*hexc('#6ec6ff', 0.85)); cr.move_to(xo - 20, 1390); cr.show_text("pras rodas")
        if go:   # setas de giro: entrada e saída giram no mesmo sentido
            for (x, y, r, col) in ((xi, yi, ni * MOD + 30, '#ffd166'), (xo, yo, no * MOD + 30, '#6ec6ff')):
                cr.set_source_rgba(*hexc(col, 0.8)); cr.set_line_width(7)
                a0 = t * 2.0
                cr.new_sub_path(); cr.arc(x, y, r, a0, a0 + 1.1); cr.stroke()
                ex_, ey_ = x + r * math.cos(a0 + 1.1), y + r * math.sin(a0 + 1.1); tg = a0 + 1.1 + PI / 2
                cr.move_to(ex_ + 18 * math.cos(tg), ey_ + 18 * math.sin(tg))
                cr.line_to(ex_ + 14 * math.cos(tg + 2.3), ey_ + 14 * math.sin(tg + 2.3))
                cr.line_to(ex_ + 14 * math.cos(tg - 2.3), ey_ + 14 * math.sin(tg - 2.3)); cr.close_path(); cr.fill()
        bars(cr, (no / ni) / FMAX, (ni / no) / VMAX)
        hpattern(cr, 'N', 'R', min(1, max(0, (t - 0.3) / 1.2)))
        cr.restore()
        if t < 5.6:
            stage(cr, sc['n'], sc['name'], sc['col'], t)
        else:
            a2 = ease((t - 5.6) / 0.3)
            cr.set_source_rgba(*hexc('#ff5d7a', a2)); rrect(cr, CX - 420, 1600, 840, 100, 50); cr.fill()
            text_center(cr, "SÓ COM O CARRO PARADO", CX, 1673, 56, hexc('#ffffff', a2))
        bubble(cr, "CÂMBIO", sc['txt'], CX, 420, 900, *CAM, t - 0.5)
        return
    if k == 'mao':
        bg(cr, 0.25); header(cr)
        press = 0.5 + 0.5 * math.sin(t * 3)
        hand_in = ease((t - 0.8) / 0.6)
        cr.save(); housing(cr, t, 'bravo' if t > 1.6 else 'calmo', m)
        clutch_lamp(cr, False)
        x1, x2 = draw_pair(cr, 5, a_in)
        # garfo encostando no anel que gira (desgaste)
        n1, n2 = SETS[5]; rx = x2; contact = hand_in * (0.6 + 0.4 * press)
        cr.set_source_rgba(*hexc('#ff8a3d', 0.4 + 0.5 * contact)); cr.set_line_width(14)
        cr.new_sub_path(); cr.arc(rx, GY, n2 * MOD * 0.42, 0, 2 * PI); cr.stroke()
        fx = rx; fy = GY - n2 * MOD * 0.42 - 40 + 28 * contact
        cr.set_source_rgba(*hexc('#ffd166')); cr.set_line_width(16); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(fx, 860); cr.line_to(fx, fy - 10); cr.stroke()
        cr.move_to(fx - 46, fy + 10); cr.line_to(fx - 46, fy - 10); cr.line_to(fx + 46, fy - 10); cr.line_to(fx + 46, fy + 10); cr.stroke()
        if contact > 0.5:
            for j in range(7):
                ang = -PI / 2 + (j - 3) * 0.35 + math.sin(t * 30 + j) * 0.2; ln = 26 + 18 * ((j * 7) % 5) / 5
                cr.set_source_rgba(*hexc('#ffd166', contact)); cr.set_line_width(5)
                cr.move_to(fx + (j - 3) * 12, fy + 12); cr.line_to(fx + (j - 3) * 12 + ln * math.cos(ang + PI), fy + 12 - ln * math.sin(ang)); cr.stroke()
        font(cr, 30); cr.set_source_rgba(*hexc('#ffd166')); cr.move_to(fx - 300, 940); cr.show_text("garfo")
        cr.set_source_rgba(*hexc('#ff8a3d', hand_in)); cr.move_to(fx - 330, GY + 230); cr.show_text("gastando à toa")
        n1, n2 = SETS[5]
        bars(cr, (n2 / n1) / FMAX, (n1 / n2) / VMAX)
        cr.restore()
        # alavanca + mão em cima
        lx = CX + 340
        cr.set_source_rgba(*hexc('#3a3550')); cr.set_line_width(22); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(lx, 650); cr.line_to(lx, 590); cr.stroke()
        cr.set_source_rgba(*hexc('#1d1a2e')); cr.arc(lx, 578, 36, 0, 2 * PI); cr.fill()
        if hand_in > 0:
            hand(cr, lx, 560 - 300 * (1 - hand_in), press * hand_in)
            a = ease((t - 1.4) / 0.3)
            cr.set_source_rgba(*hexc('#ff5d7a', a)); cr.set_line_width(8)
            cr.move_to(lx - 140, 520); cr.line_to(lx - 140, 600); cr.stroke()
            cr.move_to(lx - 158, 582); cr.line_to(lx - 140, 606); cr.line_to(lx - 122, 582); cr.stroke()
            font(cr, 26); cr.set_source_rgba(*hexc('#ff5d7a', a)); cr.move_to(lx - 30, 455); cr.show_text("peso")
        a2 = ease((t - 0.3) / 0.3)
        cr.set_source_rgba(*hexc('#ffd166', a2)); rrect(cr, CX - 430, 1600, 860, 100, 50); cr.fill()
        text_center(cr, "ALAVANCA ≠ APOIO DE BRAÇO", CX, 1670, 50, hexc('#1d1a2e', a2))
        bubble(cr, "CÂMBIO", "Mão em cima da alavanca? Encosta o garfo e me gasta.", 400, 445, 660, *CAM, t - 0.5)
        return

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
        cr.save(); frame(cr, sc, f / FPS); cr.restore()
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() != 0: sys.exit('ffmpeg failed')

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for j, (si, tt) in enumerate([(0, 2.0), (0, 6.5), (1, 3.0), (2, 3.0), (3, 2.8), (3, 5.0), (3, 9.6), (4, 3.0), (4, 7.0), (5, 3.0), (6, 2.5)]):
            render_scene(SCENES[si], f'{WORK}/still{j}.png', only_t=tt)
    elif sys.argv[1] == 'scene':
        sc = SCENES[int(sys.argv[2])]; render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
    else:
        json.dump(D, open(f'{WORK}/D.json', 'w'))
        with open(f'{WORK}/list.txt', 'w') as f:
            for sc in SCENES:
                f.write(f"file 'scene{sc['i']}.mp4'\n")
