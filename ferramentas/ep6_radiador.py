"""Seu carro, se ele falasse - Ep. 6: o radiador (arrefecimento).
Uso: python3 ep6_radiador.py stills|render|scene N WORKDIR  (WORKDIR com v0..v6.wav da narração)"""
import cairocffi as cairo, math, subprocess, sys, os, json
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg)
from ep4_embreagem import face

CX = W / 2
WORK = sys.argv[-1] if len(sys.argv) > 2 else '/home/claude/rad'
RAD = (hexc('#ffffff'), hexc('#1d1a2e'), hexc('#6ec6ff'))
RX, RY, RW, RH = CX, 870, 560, 350      # miolo do radiador (personagem), centro e tamanho
HOT, COLD = '#ff4a2a', '#4aa8ff'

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
    txt = "SEU CARRO, SE ELE FALASSE  •  EP. 6"
    e = cr.text_extents(txt)
    bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

def mix(c1, c2, u, a=1.0):
    u = max(0.0, min(1.0, u))
    x, y = hexc(c1), hexc(c2)
    return tuple(x[i] * (1 - u) + y[i] * u for i in range(3)) + (a,)

def tcol(T, a=1.0):   # cor pela temperatura (°C)
    if T < 60: return mix('#7f9cc8', '#b8b4c8', (T - 20) / 40, a)
    if T < 95: return mix('#b8b4c8', '#ff8a3d', (T - 60) / 35, a)
    return mix('#ff8a3d', '#ff3b1f', (T - 95) / 20, a)

# ---------- estado de cada cena ----------
CAP_T = 6.4   # cena 4: a tampa abre
def state(k, t):
    st = dict(T=92, P=0.9, flow=1.0, valve=1.0, air=0.6, fan=0.0, cap=0.0, boil=0.0, leak=0.0, res=0.0)
    if k == 'hook':
        st.update(T=104, P=1.0, leak=ease((t - 2.4) / 0.5), air=0.3)
    elif k == 's1':
        st.update(T=90, air=0.3)
    elif k == 's2':
        st.update(T=92, air=1.0, fan=ease((t - 6.8) / 0.6))
    elif k == 's3':
        T = 25 + 67 * min(1.0, t / 7.2)
        st.update(T=T, P=0.1 + 0.8 * ease(t / 7.2), valve=ease((t - 7.0) / 0.6), air=0.4 * ease((t - 7.0) / 0.6))
    elif k == 's4':
        op = ease((t - CAP_T) / 0.25)
        st.update(T=108 - 8 * ease((t - CAP_T) / 1.5), P=1.0 * (1 - op), cap=op, capt=max(0.0, t - CAP_T), boil=op * (1 - 0.6 * ease((t - CAP_T - 2.5) / 1.0)), air=0.3)
    elif k == 's5':
        if t < 7.0: st.update(T=40, P=0.1, flow=0.4, air=0.2, res=1.0)
        else: st.update(T=92 + 26 * ease((t - 7.0) / 1.4), P=1.0, air=0.4)
    elif k == 'end':
        st.update(T=88)
    return st

# ---------- vapor, gotas, bolhas ----------
def steam(cr, x, y, t, a, power=1.0):
    if a <= 0.02: return
    for j in range(14):
        ph = (t * (0.9 + 0.6 * power) + j / 14) % 1
        xx = x + math.sin(j * 2.3 + t * 2) * 50 * ph + (j - 7) * 6 * power
        yy = y - (120 + 300 * power) * ph
        cr.set_source_rgba(0.92, 0.92, 0.97, 0.55 * a * (1 - ph)); cr.arc(xx, yy, 14 + (30 + 40 * power) * ph, 0, 2 * PI); cr.fill()

def droplets(cr, x, y, t, a):
    if a <= 0.02: return
    for j in range(16):
        ph = (t * 1.3 + j * 0.173) % 1
        ang = -PI / 2 + (((j * 0.618) % 1) - 0.5) * 2.2
        sp = 260 + 140 * ((j * 0.37) % 1)
        xx = x + math.cos(ang) * sp * ph; yy = y + math.sin(ang) * sp * ph + 420 * ph * ph
        cr.set_source_rgba(*hexc('#6ec6ff', a * (1 - ph))); cr.arc(xx, yy, 9, 0, 2 * PI); cr.fill()

def bubbles(cr, x0, y0, w, h, t, a):
    if a <= 0.02: return
    for j in range(26):
        ph = (t * 1.1 + j * 0.137) % 1
        xx = x0 + 20 + ((j * 0.618) % 1) * (w - 40) + 6 * math.sin(t * 8 + j)
        yy = y0 + h - 10 - (h - 20) * ph
        cr.set_source_rgba(1, 1, 1, 0.75 * a * math.sin(PI * ph)); cr.set_line_width(3)
        cr.arc(xx, yy, 6 + 6 * ph, 0, 2 * PI); cr.stroke()

# ---------- o radiador de frente (personagem) ----------
def radiator(cr, st, mood, t, mouth, x=RX, y=RY, w=RW, h=RH, sc=1.0, face_on=True):
    cr.save(); cr.translate(x, y); cr.scale(sc, sc)
    T = st['T']; flow = st['flow'] * st['valve']
    shake = 3 * st['leak'] * math.sin(t * 40) if st['cap'] < 0.5 else 0
    x0, y0 = -w / 2, -h / 2
    if T > 100:
        cr.set_source_rgba(1, 0.35, 0.1, 0.25 + 0.1 * math.sin(t * 8)); rrect(cr, x0 - 30, y0 - 70, w + 60, h + 140, 40); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.35); rrect(cr, x0 + 10, y0 - 46, w, h + 92, 22); cr.fill()
    # miolo: em cima quente, embaixo mais frio quando o líquido circula
    g = cairo.LinearGradient(0, y0, 0, y0 + h)
    g.add_color_stop_rgba(0, *tcol(T)); g.add_color_stop_rgba(1, *tcol(T - 38 * flow))
    cr.set_source(g); cr.rectangle(x0, y0, w, h); cr.fill()
    # aletas (zigue-zague fino) e tubos
    cr.set_source_rgba(*hexc('#1d1a2e', 0.18)); cr.set_line_width(2)
    for yy in range(int(y0) + 8, int(y0 + h), 14):
        cr.move_to(x0, yy)
        for xx in range(int(x0), int(x0 + w) + 1, 10):
            cr.line_to(xx, yy + (4 if (xx // 10) % 2 else -4))
        cr.stroke()
    ntub = 14
    for k in range(ntub):
        tx = x0 + (k + 0.5) * w / ntub
        cr.set_source_rgba(*hexc('#e9e6f2', 0.35)); cr.rectangle(tx - 5, y0, 10, h); cr.fill()
        if flow > 0.05:   # líquido descendo nos tubos
            for j in range(4):
                ph = (t * 0.55 * flow + j / 4 + k * 0.13) % 1
                cr.set_source_rgba(*mix(HOT, COLD, ph, 0.85 * flow)); cr.arc(tx, y0 + h * ph, 4.5, 0, 2 * PI); cr.fill()
    bubbles(cr, x0, y0, w, h, t, st['boil'])
    # caixas de cima e de baixo
    cr.set_source_rgba(*hexc('#3a3550')); rrect(cr, x0 - 14 + shake, y0 - 46, w + 28, 50, 16); cr.fill()
    rrect(cr, x0 - 14, y0 + h - 4, w + 28, 50, 16); cr.fill()
    cr.set_source_rgba(*hexc('#4a4560'))
    rrect(cr, x0 - 50, y0 - 32, 40, 26, 8); cr.fill()            # mangueira de entrada (quente)
    rrect(cr, x0 + w + 10, y0 + h + 8, 40, 26, 8); cr.fill()      # saída (fria)
    # tampa
    capx, capy = x0 + w - 90, y0 - 46
    cr.set_source_rgba(*hexc('#2a2540')); rrect(cr, capx - 24, capy - 14, 48, 18, 5); cr.fill()   # gargalo
    cp = st['cap']
    cr.save()
    u = min(1.6, st.get('capt', 0.0) / 0.9) if cp > 0 else 0.0
    cr.translate(capx + 150 * u + shake, capy - 22 - 300 * u + 260 * u * u); cr.rotate(4 * u)
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, -38, -16, 76, 30, 10); cr.fill()
    cr.set_source_rgba(*hexc('#c99a2e')); cr.set_line_width(3)
    for k in range(-2, 3): cr.move_to(k * 12, -12); cr.line_to(k * 12, 10); cr.stroke()
    cr.restore()
    if st['leak'] > 0 and cp < 0.5:   # chiadinho de vapor escapando
        steam(cr, capx, capy - 30, t, 0.6 * st['leak'], 0.2)
    if cp > 0.05:
        steam(cr, capx, capy - 20, t, cp * max(0.3, st['boil']), 1.0)
        droplets(cr, capx, capy - 20, t, cp * st['boil'])
    if face_on:
        cr.set_source_rgba(1, 1, 1, 0.22); rrect(cr, -110, -80, 220, 170, 60); cr.fill()
        face(cr, 0, 0, mood, t, mouth, s=1.35)
    cr.restore()

def air(cr, t, a, x=RX, y=RY, w=RW, h=RH):
    if a <= 0.02: return
    cr.set_line_width(6); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(5):
        yy = y - h / 2 + (j + 0.5) * h / 5
        ph = (t * 0.9 + j * 0.31) % 1
        xs = x - w / 2 - 180 + (w + 360) * ph
        for k in range(3):
            xa = xs - k * 46
            u = (xa - (x - w / 2)) / w
            cr.set_source_rgba(*mix(COLD, '#ff8a3d', u, a * 0.9 * math.sin(PI * ph)))
            cr.move_to(xa, yy + 8 * math.sin(xa / 40 + t * 6)); cr.line_to(xa + 30, yy + 8 * math.sin((xa + 30) / 40 + t * 6)); cr.stroke()

# ---------- circuito de arrefecimento (diagrama embaixo) ----------
EX0, EX1, EY0, EY1 = 70, 360, 1290, 1560     # motor
TX, TY = 450, 1330                             # válvula termostática
PX, PY = 450, 1530                             # bomba d'água
MX0, MX1, MY0, MY1 = 690, 900, 1285, 1575      # radiador mini
FX, FY = 975, 1430                             # ventoinha
PATH_OPEN = [(220, 1330), (TX, 1330), (MX0 + 20, 1330), (MX0 + 105, 1330), (MX0 + 105, 1530), (MX0 + 20, 1530), (PX, 1530), (220, 1530), (220, 1330)]
PATH_BY = [(220, 1330), (TX, 1330), (TX, 1530), (220, 1530), (220, 1330)]

def poly_pt(pts, u):
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    s = u * sum(L)
    for i, l in enumerate(L):
        if s <= l: f = s / l; return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f), i
        s -= l
    return pts[-1], len(L) - 1

def pipe(cr, pts, col, wdt=26):
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(*col); cr.set_line_width(wdt)
    cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.stroke()

def circuit(cr, st, t, hl=None, labs=1.0):
    T = st['T']; v = st['valve']; flow = st['flow']
    hot, cold = tcol(T), tcol(T - 35 * v)
    # canos (fundo)
    pipe(cr, [(EX1, 1330), (MX0, 1330)], hexc('#3a3550'), 30)
    pipe(cr, [(MX0, 1530), (EX1, 1530)], hexc('#3a3550'), 30)
    pipe(cr, [(TX, 1330), (TX, 1530)], hexc('#3a3550'), 22)
    pipe(cr, [(EX1, 1330), (MX0, 1330)], hot[:3] + (0.35,), 16)
    pipe(cr, [(MX0, 1530), (EX1, 1530)], cold[:3] + (0.35,), 16)
    # motor
    cr.set_source_rgba(*tcol(T)); rrect(cr, EX0, EY0, EX1 - EX0, EY1 - EY0, 24); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', 0.35))
    for k in range(3):
        rrect(cr, EX0 + 30 + k * 85, EY0 + 30, 60, 90, 12); cr.fill()
    for k in range(3):   # combustão piscando
        fl = 0.5 + 0.5 * math.sin(t * 14 + k * 2.1)
        cr.set_source_rgba(1, 0.85, 0.3, 0.8 * fl); cr.arc(EX0 + 60 + k * 85, EY0 + 70, 14 + 6 * fl, 0, 2 * PI); cr.fill()
    # radiador mini
    cr.set_source_rgba(*hexc('#3a3550')); rrect(cr, MX0 - 6, MY0 - 6, MX1 - MX0 + 12, MY1 - MY0 + 12, 14); cr.fill()
    gr = cairo.LinearGradient(0, MY0, 0, MY1)
    gr.add_color_stop_rgba(0, *(tcol(T) if v > 0.5 else tcol(min(T, 40))))
    gr.add_color_stop_rgba(1, *(tcol(T - 35 * v) if v > 0.5 else tcol(min(T, 40))))
    cr.set_source(gr); cr.rectangle(MX0 + 6, MY0 + 6, MX1 - MX0 - 12, MY1 - MY0 - 12); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.3)
    for k in range(9): cr.rectangle(MX0 + 18 + k * 21, MY0 + 6, 5, MY1 - MY0 - 12); cr.fill()
    # ventoinha (atrás do radiador, de perfil girando)
    fa = t * (2 + 30 * st['fan'])
    cr.save(); cr.translate(FX, FY)
    cr.set_source_rgba(*hexc('#4a4560')); cr.arc(0, 0, 70, 0, 2 * PI); cr.fill()
    for k in range(5):
        b = fa + k * 2 * PI / 5
        cr.save(); cr.rotate(b); cr.scale(1, 0.38)
        cr.set_source_rgba(*hexc('#c9c4d8')); cr.arc(36, 0, 32, 0, 2 * PI); cr.fill(); cr.restore()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.arc(0, 0, 12, 0, 2 * PI); cr.fill()
    cr.restore()
    if st['fan'] > 0.1:
        cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in range(4):
            ph = (t * 2 + j / 4) % 1
            xx = FX + 40 - 260 * ph
            cr.set_source_rgba(*hexc('#6ec6ff', st['fan'] * math.sin(PI * ph)))
            for yy in (1380, 1480):
                cr.move_to(xx, yy); cr.line_to(xx - 30, yy); cr.stroke()
    # válvula termostática: disco que gira para abrir
    cr.save(); cr.translate(TX, TY)
    cr.set_source_rgba(*hexc('#e9e6f2')); cr.arc(0, 0, 30, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#ff5d7a' if v < 0.5 else '#7CF5C4')); cr.set_line_width(8)
    a = (1 - v) * PI / 2
    cr.move_to(-22 * math.cos(a), -22 * math.sin(a)); cr.line_to(22 * math.cos(a), 22 * math.sin(a)); cr.stroke()
    cr.restore()
    # bomba d'água: rotor girando
    cr.save(); cr.translate(PX, PY)
    cr.set_source_rgba(*hexc('#e9e6f2')); cr.arc(0, 0, 32, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.set_line_width(5)
    for k in range(6):
        b = t * 9 * flow + k * PI / 3
        cr.move_to(0, 0); cr.line_to(24 * math.cos(b), 24 * math.sin(b)); cr.stroke()
    cr.restore()
    # reservatório
    rsx, rsy = 560, 1185
    cr.set_source_rgba(*hexc('#e9e6f2', 0.35 + 0.4 * st['res'])); rrect(cr, rsx, rsy, 90, 90, 12); cr.fill()
    lv = 0.35 + 0.3 * ease((t - 1.0) / 1.5) * st['res']
    cr.set_source_rgba(*hexc('#ff7ac6', 0.9)); cr.rectangle(rsx + 6, rsy + 84 - 78 * lv, 78, 78 * lv); cr.fill()
    cr.set_source_rgba(*hexc('#3a3550')); cr.set_line_width(6); cr.move_to(rsx + 45, rsy + 90); cr.line_to(rsx + 45, 1316); cr.stroke()
    # bolinhas do líquido andando
    if flow > 0.02:
        n = 22
        for j in range(n):
            u = (t * 0.16 * flow + j / n) % 1
            for pts, wgt in ((PATH_OPEN, v), (PATH_BY, 1 - v)):
                if wgt < 0.05: continue
                (xx, yy), seg = poly_pt(pts, u)
                if pts is PATH_OPEN:
                    if seg <= 2: c = hot
                    elif seg == 3: f = (yy - 1330) / 200; c = tuple(hot[q] * (1 - f) + cold[q] * f for q in range(3)) + (1,)
                    elif seg <= 6: c = cold
                    else: f = (1530 - yy) / 200; c = tuple(cold[q] * (1 - f) + hot[q] * f for q in range(3)) + (1,)
                else: c = hot
                cr.set_source_rgba(c[0], c[1], c[2], 0.95 * wgt); cr.arc(xx, yy, 8, 0, 2 * PI); cr.fill()
                cr.set_source_rgba(1, 1, 1, 0.5 * wgt); cr.arc(xx, yy, 8, 0, 2 * PI); cr.set_line_width(2); cr.stroke()
    # rótulos
    font(cr, 28)
    for key, txt, x, y, col in (('motor', "motor", 160, EY1 + 42, '#ffb36b'), ('valv', "válvula", TX - 50, TY - 46, '#7CF5C4'),
                                ('bomba', "bomba d'água", PX - 80, PY + 64, '#e9e6f2'), ('rad', "radiador (eu)", MX0, MY1 + 42, '#6ec6ff'),
                                ('fan', "ventoinha", FX - 70, FY - 86, '#c9c4d8'), ('res', "reservatório", rsx - 170, rsy + 40, '#ff7ac6')):
        a = labs if hl is None else (1.0 if key == hl else 0.45)
        cr.set_source_rgba(*hexc(col, a)); cr.move_to(x, y); cr.show_text(txt)
    if hl:
        box = dict(motor=(EX0 - 12, EY0 - 12, EX1 - EX0 + 24, EY1 - EY0 + 24), valv=(TX - 44, TY - 44, 88, 88), bomba=(PX - 46, PY - 46, 92, 92),
                   rad=(MX0 - 18, MY0 - 18, MX1 - MX0 + 36, MY1 - MY0 + 36), fan=(FX - 84, FY - 84, 168, 168), res=(rsx - 12, rsy - 12, 114, 114))[hl]
        cr.set_source_rgba(*hexc('#ffd166', 0.6 + 0.4 * math.sin(t * 6))); cr.set_line_width(5); rrect(cr, *box, 18); cr.stroke()

def meters(cr, st, a=1.0):
    font(cr, 28)
    T = st['T']; tc = tcol(T)
    rows = (("TEMPERATURA", (T - 20) / 100, tc[:3] + (a,), f"{int(round(T))} °C"),
            ("PRESSÃO", st['P'] / 1.1, hexc('#6ec6ff', a), f"{st['P']:.1f} bar"))
    for k, (lab, v, col, val) in enumerate(rows):
        y = 1090 + k * 46
        cr.set_source_rgba(*col); cr.move_to(90, y + 24); cr.show_text(lab)
        cr.set_source_rgba(1, 1, 1, 0.12 * a); rrect(cr, 330, y, 420, 30, 15); cr.fill()
        cr.set_source_rgba(*col); rrect(cr, 330, y, max(30, 420 * max(0, min(1, v))), 30, 15); cr.fill()
        cr.move_to(770, y + 25); cr.show_text(val)

def stage(cr, n, name, col, t):
    a = ease(t / 0.3)
    font(cr, 64)
    txt = f"{n}/4  {name}" if n else name
    e = cr.text_extents(txt)
    bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1650, bw, 100, 50); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1723); cr.show_text(txt)

def banner(cr, txt, col, fg, t, size=54):
    a = ease(t / 0.3)
    font(cr, size); e = cr.text_extents(txt); bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1650, bw, 100, 50); cr.fill()
    text_center(cr, txt, CX, 1720, size, hexc(fg, a))

def tag(cr, txt, col, x, y, a, size=38):
    font(cr, size); e = cr.text_extents(txt)
    cr.set_source_rgba(*hexc('#0e0b1c', 0.7 * a)); rrect(cr, x - 14, y - size - 4, e[4] + 28, size + 22, 14); cr.fill()
    cr.set_source_rgba(*hexc(col, a)); cr.move_to(x, y); cr.show_text(txt)

SCENES = [
    dict(kind='hook'),
    dict(n=1, name='O CAMINHO', col='#ffb36b', kind='s1', hl='bomba',
         txt="A bomba empurra o líquido: ele pega o calor do motor e vem pra mim."),
    dict(n=2, name='AS ALETAS', col='#6ec6ff', kind='s2', hl='rad',
         txt="O ar passa nas aletas e rouba o calor. Parado? Ventoinha!"),
    dict(n=3, name='A VÁLVULA', col='#7CF5C4', kind='s3', hl='valv',
         txt="Motor frio: válvula fechada. Lá pelos 90 °C ela abre."),
    dict(n=4, name='A TAMPA', col='#ffd166', kind='s4', hl=None,
         txt="Sob pressão, passa dos 100 °C sem ferver. Abriu quente? Ferve e espirra!"),
    dict(kind='s5', hl='res'),
    dict(kind='end'),
]
for i, sc in enumerate(SCENES): sc['i'] = i; sc['d'] = D[i]

def frame(cr, sc, t):
    k = sc['kind']; i = sc['i']; m = mouth_at(i, t); st = state(k, t)
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 600); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "A INJEÇÃO", 0, 70, 120, hexc('#ffd166'))
        text_center(cr, "(e o combustível que você coloca)", 0, 160, 40, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 960, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 1032, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta qual peça", CX, 1210, 56, (1, 1, 1, a2))
        text_center(cr, "você quer ver depois", CX, 1280, 56, (1, 1, 1, a2))
        radiator(cr, st, 'feliz', t, m, x=CX, y=1560, sc=0.5)
        return
    warm = max(0.0, (st['T'] - 95) / 25)
    bg(cr, 0.35 * warm); header(cr)
    if k == 'hook':
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 330); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "O freio me chamou.", 0, -40, 58, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "E eu tô FERVENDO.", 0, 46, 68, (1, 1, 1, 1))
        cr.restore()
        ts = 5.2
        if t > ts:
            s2 = ease_out_back((t - ts) / 0.45)
            cr.save(); cr.translate(CX, 520); cr.scale(max(s2, .001), max(s2, .001))
            text_center(cr, "COM QUEM ABRE A TAMPA QUENTE!", 0, 0, 56, hexc('#ffd166', ease((t - ts) / 0.3)))
            cr.restore()
        mood = 'feliz' if t < 1.4 else 'bravo'
        radiator(cr, st, mood, t, m)
        air(cr, t, st['air'])
        circuit(cr, st, t)
        meters(cr, st)
        if t > 6.6: banner(cr, "SEM MIM, O MOTOR COZINHA", '#ff5d7a', '#ffffff', t - 6.6, 50)
        return
    hl = sc.get('hl')
    if k == 's1':
        mood = 'calmo'
        hl = 'bomba' if t < 4.0 else 'motor'
    elif k == 's2':
        mood = 'feliz' if t < 6.8 else 'aperto'
        if t > 6.8: hl = 'fan'
    elif k == 's3':
        mood = 'marra' if t < 7.0 else ('susto' if t < 7.8 else 'feliz')
    elif k == 's4':
        mood = 'marra' if t < 5.4 else ('bravo' if t < CAP_T else 'susto')
    else:
        mood = 'calmo' if t < 7.0 else ('susto' if t < 8.6 else 'bravo')
        if t > 7.0: hl = None
    radiator(cr, st, mood, t, m)
    air(cr, t, st['air'] * (1.6 if k == 's2' else 1))
    circuit(cr, st, t, hl=hl)
    meters(cr, st)
    if k == 's1' and t > 4.0:
        tag(cr, "calor da combustão", '#ffb36b', 70, 1250, ease((t - 4.0) / 0.3), 34)
    if k == 's2':
        if t < 6.8: tag(cr, "carro andando: o vento faz o serviço", '#6ec6ff', 110, 1060, ease((t - 2.4) / 0.3), 34)
        else: tag(cr, "trânsito parado: ventoinha liga", '#7CF5C4', 150, 1060, ease((t - 6.8) / 0.3), 34)
    if k == 's3':
        if t < 7.0: tag(cr, "MOTOR FRIO: VÁLVULA FECHADA", '#ff5d7a', 170, 1060, ease((t - 0.8) / 0.3), 36)
        else: tag(cr, "~90 °C: VÁLVULA ABRIU ✓", '#7CF5C4', 220, 1060, ease((t - 7.0) / 0.3), 36)
    if k == 's4':
        if t < CAP_T: tag(cr, "sob pressão: ferve só lá pelos 120 °C", '#ffd166', 90, 1060, ease((t - 1.8) / 0.3), 34)
        else: tag(cr, "SEM PRESSÃO, 100 °C = FERVE!", '#ff5d7a', 150, 1060, 0.75 + 0.25 * math.sin(t * 10), 40)
    if k == 's5' and 7.0 < t:
        tag(cr, "PONTEIRO SUBINDO!", '#ff5d7a', 300, 1060, 0.75 + 0.25 * math.sin(t * 10), 40)
    # faixa de baixo
    if k == 's4' and t > 8.0:
        banner(cr, "MOTOR QUENTE: NÃO ABRA!", '#ff5d7a', '#ffffff', t - 8.0, 54)
    elif k == 's5':
        if t < 3.0: banner(cr, "ESPERA ESFRIAR", '#7CF5C4', '#0e2a22', t - 0.3, 56)
        elif t < 7.0: banner(cr, "ADITIVO + ÁGUA DESMINERALIZADA", '#ff7ac6', '#1d1a2e', t - 3.0, 44)
        else: banner(cr, "SUBIU? PARA O CARRO!", '#ff5d7a', '#ffffff', t - 7.0, 56)
    else:
        stage(cr, sc['n'], sc['name'], sc['col'], t)
    txt = sc.get('txt') or "Espera esfriar e completa no reservatório. Ponteiro subiu? Para!"
    if not (k == 's4' and t > CAP_T):
        bubble(cr, "RADIADOR", txt, CX, 410, 900, *RAD, t - 0.5, tailx=-60)
    if k == 's4' and st['cap'] > 0.05:   # o jato de vapor passa por cima de tudo
        cx_, cy_ = RX + RW / 2 - 90, RY - RH / 2 - 66
        steam(cr, cx_, cy_, t, st['cap'] * max(0.3, st['boil']) * 0.9, 1.3)
        droplets(cr, cx_, cy_, t, st['cap'] * st['boil'])
        if t - CAP_T < 2.0:
            s3 = ease_out_back((t - CAP_T) / 0.3)
            cr.save(); cr.translate(CX - 60, 360); cr.scale(max(s3, .001), max(s3, .001)); cr.rotate(-0.15)
            text_center(cr, "PSSSHHH!", 0, 0, 80, hexc('#ffd166')); cr.restore()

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
        for j, (si, tt) in enumerate([(0, 1.0), (0, 6.0), (0, 7.5), (1, 5.0), (2, 4.0), (2, 8.0), (3, 3.0), (3, 8.5), (4, 3.0), (4, 7.2), (5, 2.0), (5, 4.5), (5, 9.5), (6, 2.5)]):
            render_scene(SCENES[si], f'{WORK}/still{j}.png', only_t=tt)
    elif sys.argv[1] == 'scene':
        sc = SCENES[int(sys.argv[2])]; render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
    else:
        json.dump(D, open(f'{WORK}/D.json', 'w'))
        with open(f'{WORK}/list.txt', 'w') as f:
            for sc in SCENES:
                f.write(f"file 'scene{sc['i']}.mp4'\n")
