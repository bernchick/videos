"""Seu carro, se ele falasse - Ep. 8: o alternador e a bateria (brigando).
Uso: python3 ep8_alternador.py stills|render|scene N WORKDIR  (WORKDIR com v0..v6.wav da narração)
Falas alternadas: bateria (B, voz com pitch 1.08) e alternador (A)."""
import cairocffi as cairo, math, subprocess, sys, os, json
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg)
from ep4_embreagem import face

CX = W / 2
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = sys.argv[-1] if len(sys.argv) > 2 else '/home/claude/alt'
FALAS = [l.strip() for l in open(f'{HERE}/ep8_falas.txt', encoding='utf-8') if l.strip()]
SPK = 'BABABAB'
BX, BY = 290, 880            # bateria (centro)
AX, AY = 785, 840            # alternador (centro)
AR = 150
PX, PY, PR = AX, 1075, 46    # polia do alternador
KX, KY, KR = AX, 1440, 88    # polia do virabrequim
BUS = 1345                   # barramento dos consumidores

VOICE, ENV = [], []
for i in range(7):
    s, sr = sf.read(f'{WORK}/v{i}.wav')
    if s.ndim > 1: s = s.mean(axis=1)
    VOICE.append(len(s) / sr)
    hop = sr // FPS
    e = np.array([np.sqrt(np.mean(s[j * hop:(j + 1) * hop] ** 2) + 1e-12) for j in range(len(s) // hop + 1)])
    ENV.append(np.clip(e / (np.percentile(e, 95) + 1e-9), 0, 1))
D = [round(v + 0.8, 2) for v in VOICE]

def kw(i, word):
    txt = FALAS[i]; p = txt.find(word)
    if p < 0: raise ValueError(word)
    return 0.3 + VOICE[i] * p / len(txt)

def mouth_at(i, t):
    f = int((t - 0.3) * FPS)
    if f < 0 or f >= len(ENV[i]): return 0.0
    return float(ENV[i][f])

def mix(c1, c2, u, a=1.0):
    u = max(0.0, min(1.0, u)); x, y = hexc(c1), hexc(c2)
    return tuple(x[i] * (1 - u) + y[i] * u for i in range(3)) + (a,)

def header(cr):
    font(cr, 38)
    txt = "SEU CARRO, SE ELE FALASSE  •  EP. 8"
    e = cr.text_extents(txt); bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

# ---------- estado ----------
def state(k, t):
    st = dict(eng=0.0, crank=0.0, charge=0.8, volt=12.6, amp=0.0, alt2bat=0.0, alt2load=0.0, bat2load=0.0,
              bat2start=0.0, farol=0.0, som=0.0, night=0.0, light=0.0, fail=0.0, shakeB=0.0, belt=1.0)
    if k == 'hook':
        st.update(charge=0.08, volt=11.5)
        # tentativas de partida fracas
        for t0 in (1.0, kw(0, 'pode olhar')):
            if t0 <= t < t0 + 1.3: st.update(crank=0.35, fail=1.0, bat2start=0.5, volt=10.2, amp=60, shakeB=0.5)
    elif k == 's1':
        st.update(eng=1.0, volt=14.2, alt2load=1.0)
        st['farol'] = ease((t - kw(1, 'farol')) / 0.3); st['som'] = ease((t - kw(1, 'o som')) / 0.3)
    elif k == 's2':
        st.update(charge=1.0)
        a, b = kw(2, 'O motor de arranque'), kw(2, 'Isso ninguém')
        if t >= a:
            u = ease((t - a) / 0.3)
            st.update(crank=u, bat2start=u, amp=150 * u + 15 * math.sin(t * 19) * u, volt=12.6 - 2.2 * u, shakeB=0.7 * u)
        if t >= b:
            u = ease((t - b) / 0.5)
            st.update(crank=0.0, bat2start=0.0, amp=0, eng=u, volt=12.6 + 1.6 * u, shakeB=0)
    elif k == 's3':
        st.update(eng=1.0, volt=14.2, alt2bat=1.0, alt2load=0.4)
        st['charge'] = 0.35 + 0.6 * ease((t - 0.5) / (D[3] - 1.2))
    elif k == 's4':
        st['night'] = 1.0
        st['farol'] = 1.0
        a = kw(4, 'E eu fui')
        st['bat2load'] = 1.0
        u = ease((t - kw(4, 'farol')) / (D[4] - 1.5 - kw(4, 'farol')))
        st['charge'] = 0.85 - 0.8 * u
        st['volt'] = 12.6 - 1.3 * u
        st['farol'] = 1.0 - 0.75 * u
        tp = kw(4, 'nem pra partida')
        if t >= tp:
            st.update(crank=0.3, fail=1.0, bat2start=0.4, shakeB=0.4, volt=10.0)
    elif k == 's5':
        st.update(eng=1.0, volt=14.2, alt2load=0.6, charge=0.7)
        b = kw(5, 'E se a luz')
        if t >= b:
            u = ease((t - b) / 0.4)
            st.update(light=u, belt=1 - u, alt2load=0, alt2bat=0, bat2load=u, volt=14.2 - 2.0 * u)
    elif k == 'end':
        st.update(eng=1.0, charge=1.0, volt=14.2, alt2bat=1.0)
    return st

# ---------- bateria ----------
def battery(cr, st, mood, t, mouth, x=BX, y=BY, sc=1.0):
    cr.save()
    sh = 6 * st['shakeB'] * math.sin(t * 41)
    cr.translate(x + sh, y); cr.scale(sc, sc)
    w, h = 300, 250
    cr.set_source_rgba(0, 0, 0, 0.35); rrect(cr, -w / 2 + 10, -h / 2 + 14, w, h, 30); cr.fill()
    # bornes
    for sx, col, sg in ((-80, '#ff5d7a', '+'), (80, '#4a4560', '−')):
        cr.set_source_rgba(*hexc('#c9c4d8')); rrect(cr, sx - 26, -h / 2 - 38, 52, 46, 8); cr.fill()
        cr.set_source_rgba(*hexc(col)); rrect(cr, sx - 30, -h / 2 - 16, 60, 18, 6); cr.fill()
        text_center(cr, sg, sx, -h / 2 - 54, 44, hexc(col if sg == '+' else '#c9c4d8'))
    # corpo
    g = cairo.LinearGradient(-w / 2, 0, w / 2, 0)
    g.add_color_stop_rgba(0, *hexc('#2a2540')); g.add_color_stop_rgba(0.4, *hexc('#4a4366')); g.add_color_stop_rgba(1, *hexc('#221d36'))
    cr.set_source(g); rrect(cr, -w / 2, -h / 2, w, h, 30); cr.fill()
    # nível de carga (líquido por dentro)
    c = st['charge']
    col = mix('#ff5d7a', '#7CF5C4', (c - 0.15) / 0.6, 0.55)
    cr.save(); rrect(cr, -w / 2 + 12, -h / 2 + 12, w - 24, h - 24, 22); cr.clip()
    lvl = h / 2 - 12 - (h - 24) * c
    cr.set_source_rgba(*col)
    cr.move_to(-w / 2, h / 2)
    for k in range(0, w + 1, 10):
        xx = -w / 2 + k; cr.line_to(xx, lvl + 4 * math.sin(xx / 30 + t * 4))
    cr.line_to(w / 2, h / 2); cr.close_path(); cr.fill()
    cr.restore()
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, -w / 2, -h / 2, w, 26, 13); cr.fill()
    font(cr, 22); cr.set_source_rgba(*hexc('#1d1a2e')); cr.move_to(-w / 2 + 18, -h / 2 + 20); cr.show_text("12 V")
    font(cr, 26); pct = f"{int(round(c * 100))}%"; e = cr.text_extents(pct)
    cr.set_source_rgba(1, 1, 1, 0.9); cr.move_to(w / 2 - 18 - e[4], h / 2 - 16); cr.show_text(pct)
    face(cr, 0, 10, mood, t + 0.7, mouth, s=1.15)
    cr.restore()

# ---------- alternador ----------
def alternator(cr, st, mood, t, mouth, x=AX, y=AY, sc=1.0, pulley=True):
    cr.save(); cr.translate(x, y); cr.scale(sc, sc)
    rot = t * 14 * st['eng'] * st['belt']
    cr.set_source_rgba(0, 0, 0, 0.35); cr.arc(10, 14, AR, 0, 2 * PI); cr.fill()
    # orelhas de fixação
    cr.set_source_rgba(*hexc('#6a6488'))
    for a in (-2.4, -0.7):
        cr.save(); cr.rotate(a); rrect(cr, AR - 20, -22, 60, 44, 18); cr.fill(); cr.restore()
    # carcaça
    g = cairo.RadialGradient(-40, -50, 10, 0, 0, AR)
    g.add_color_stop_rgba(0, *hexc('#d6d2e4')); g.add_color_stop_rgba(1, *hexc('#6a6488'))
    cr.set_source(g); cr.arc(0, 0, AR, 0, 2 * PI); cr.fill()
    # aletas de ventilação girando
    cr.set_source_rgba(*hexc('#2a2540', 0.85))
    for k in range(14):
        a = rot + k * 2 * PI / 14
        cr.save(); cr.rotate(a); rrect(cr, AR - 34, -7, 26, 14, 6); cr.fill(); cr.restore()
    cr.set_source_rgba(*hexc('#b8b4c8')); cr.arc(0, 0, AR - 42, 0, 2 * PI); cr.fill()
    # terminal B+
    cr.set_source_rgba(*hexc('#ff5d7a')); rrect(cr, -AR - 20, 40, 34, 30, 8); cr.fill()
    # raios elétricos quando gera
    gen = st['eng'] * st['belt']
    if gen > 0.1:
        cr.set_source_rgba(1, 0.85, 0.3, 0.7 * gen); cr.set_line_width(5)
        for k in range(3):
            a = -1.9 + k * 0.5 + 0.1 * math.sin(t * 20 + k)
            r0 = AR + 14; cr.move_to(r0 * math.cos(a), r0 * math.sin(a))
            cr.line_to((r0 + 18) * math.cos(a + 0.06), (r0 + 18) * math.sin(a + 0.06))
            cr.line_to((r0 + 34) * math.cos(a - 0.03), (r0 + 34) * math.sin(a - 0.03)); cr.stroke()
    face(cr, 0, 0, mood, t, mouth, s=1.15)
    cr.restore()

def pulley(cr, x, y, r, ang):
    cr.set_source_rgba(*hexc('#3a3550')); cr.arc(x, y, r, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#8a84a8')); cr.arc(x, y, r - 10, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#2a2540')); cr.set_line_width(6)
    for k in range(3):
        a = ang + k * 2 * PI / 3
        cr.move_to(x, y); cr.line_to(x + (r - 12) * math.cos(a), y + (r - 12) * math.sin(a)); cr.stroke()
    cr.set_source_rgba(*hexc('#e9e6f2')); cr.arc(x, y, 9, 0, 2 * PI); cr.fill()

# ---------- motor + correia ----------
def engine_block(cr, st, t, hl=False):
    sh = 3 * st['crank'] * math.sin(t * 50) + 2 * st['eng'] * math.sin(t * 60)
    cr.save(); cr.translate(sh, 0)
    cr.set_source_rgba(*hexc('#3a3550')); rrect(cr, KX - 150, 1300, 300, 330, 26); cr.fill()
    cr.set_source_rgba(*hexc('#4a4560'))
    for k in range(4): rrect(cr, KX - 130 + k * 66, 1310, 50, 30, 8); cr.fill()
    cr.restore()
    rpm = 12 * st['eng'] * st['belt'] + 5 * st['crank']
    if st['belt'] < 0.5:   # correia escorregando: polia do motor gira, a do alternador quase não
        rpm_k = 12 * st['eng']
    else:
        rpm_k = rpm
    ak = t * rpm_k * (PR / KR)
    # correia
    belt_a = 1.0 if st['belt'] > 0.5 else 0.6
    sag = 0 if st['belt'] > 0.5 else 26 * (1 - st['belt'])
    cr.set_source_rgba(*hexc('#1d1a2e', belt_a)); cr.set_line_width(14)
    for sg in (-1, 1):
        cr.move_to(PX + sg * PR, PY); cr.curve_to(PX + sg * PR + sg * sag, (PY + KY) / 2, KX + sg * KR, (PY + KY) / 2, KX + sg * KR, KY); cr.stroke()
    cr.arc(PX, PY, PR + 3, PI, 2 * PI); cr.stroke(); cr.arc(KX, KY, KR + 3, 0, PI); cr.stroke()
    # marcas da correia andando
    if rpm_k > 0.1:
        L = KY - PY
        for j in range(5):
            u = (t * rpm_k * 0.09 + j / 5) % 1
            cr.set_source_rgba(*hexc('#ffd166', 0.8)); cr.set_line_width(5)
            yy = PY + L * u; xx = PX - PR - (KR - PR) * u
            cr.move_to(xx - 7, yy); cr.line_to(xx + 7, yy); cr.stroke()
            yy2 = KY - L * u; xx2 = PX + PR + (KR - PR) * (1 - u)
            cr.move_to(xx2 - 7, yy2); cr.line_to(xx2 + 7, yy2); cr.stroke()
    pulley(cr, KX + sh, KY, KR, ak * KR / PR * 0.3)
    pulley(cr, PX, PY, PR, t * rpm * 0.3)
    font(cr, 26); cr.set_source_rgba(*hexc('#c9c4d8', 0.9))
    cr.move_to(KX - 52, 1600); cr.show_text("motor")
    if hl:
        cr.set_source_rgba(*hexc('#ffd166', 0.6 + 0.4 * math.sin(t * 6))); cr.set_line_width(5)
        rrect(cr, PX - KR - 40, PY - PR - 20, 2 * KR + 80, KY - PY + KR + PR + 40, 24); cr.stroke()

# ---------- circuito ----------
def poly_pt(pts, u):
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    s = u * sum(L)
    for i, l in enumerate(L):
        if s <= l: f = s / l; return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
        s -= l
    return pts[-1]

def wire(cr, pts, col, w=6):
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(*col); cr.set_line_width(w); cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.stroke()

def flow(cr, pts, t, col, a, speed=0.8, n=6, r=8):
    if a <= 0.02: return
    for j in range(n):
        u = (t * speed + j / n) % 1
        xx, yy = poly_pt(pts, u)
        cr.set_source_rgba(*hexc(col, a)); cr.arc(xx, yy, r, 0, 2 * PI); cr.fill()

W_A2B = [(AX - AR - 20, AY + 55), (520, AY + 55), (520, 690), (BX - 80, 690), (BX - 80, BY - 125 - 40)]
W_A2L = [(AX - AR - 20, AY + 55), (560, AY + 55), (560, BUS), (110, BUS)]
W_B2L = [(BX - 80, BY - 125 - 40), (BX - 80, 690), (95, 690), (95, BUS), (330, BUS)]
W_B2S = [(BX - 80, BY - 125 - 40), (BX - 80, 690), (95, 690), (95, 1585), (330, 1585)]
FAROL = (170, 1440)
SOM = (340, 1440)
ARR = (420, 1585)

def circuit(cr, st, t, hl=None):
    base = hexc('#4a4560')
    for pts in (W_A2L, W_B2L, W_B2S, W_A2B): wire(cr, pts, base, 6)
    wire(cr, [(FAROL[0], BUS), (FAROL[0], FAROL[1] - 40)], base, 5)
    wire(cr, [(SOM[0], BUS), (SOM[0], SOM[1] - 40)], base, 5)
    # fluxos
    flow(cr, W_A2B, t, '#7CF5C4', st['alt2bat'], 0.7, 7)
    flow(cr, W_A2L, t, '#ffd166', st['alt2load'], 0.6, 7)
    flow(cr, W_B2L, t, '#ffd166', st['bat2load'], 0.45, 7)
    if st['bat2start'] > 0.02:
        flow(cr, W_B2S, t, '#ff5d7a', st['bat2start'], 1.6 * st['bat2start'] + 0.2, 10, 6 + 8 * st['bat2start'])
    # farol
    fx, fy = FAROL; fa = st['farol']
    if fa > 0.03:
        g = cairo.RadialGradient(fx, fy, 10, fx, fy, 150)
        g.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.55 * fa); g.add_color_stop_rgba(1, 1, 0.95, 0.7, 0)
        cr.set_source(g); cr.arc(fx, fy, 150, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*mix('#6a6488', '#fff3c0', fa)); cr.arc(fx, fy, 40, PI / 2, 3 * PI / 2); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc('#fff3c0', 0.3 + 0.7 * fa)); cr.set_line_width(6)
    for k in (-1, 0, 1):
        cr.move_to(fx + 10, fy + 22 * k); cr.line_to(fx + 46, fy + 22 * k + 6 * k); cr.stroke()
    # som (alto-falante)
    sx, sy = SOM; sa = st['som']
    cr.set_source_rgba(*hexc('#8a84a8')); cr.rectangle(sx - 34, sy - 16, 22, 32); cr.fill()
    cr.move_to(sx - 12, sy - 16); cr.line_to(sx + 10, sy - 36); cr.line_to(sx + 10, sy + 36); cr.line_to(sx - 12, sy + 16); cr.close_path(); cr.fill()
    if sa > 0.05:
        cr.set_line_width(5)
        for k in range(3):
            ph = (t * 2 + k / 3) % 1
            cr.set_source_rgba(*hexc('#b9a8ff', sa * (1 - ph))); cr.new_sub_path(); cr.arc(sx + 14, sy, 20 + 40 * ph, -0.7, 0.7); cr.stroke()
    # motor de arranque
    ax, ay = ARR; c = st['crank']
    cr.save(); cr.translate(ax + 3 * c * math.sin(t * 60), ay)
    cr.set_source_rgba(*hexc('#6a6488')); rrect(cr, -90, -36, 130, 72, 20); cr.fill()
    cr.set_source_rgba(*hexc('#8a84a8')); rrect(cr, 40, -20, 40, 40, 8); cr.fill()
    pulley(cr, 92, 0, 22, t * 30 * c)
    cr.restore()
    font(cr, 24)
    for key, txt, x, y, col in (('farol', "farol", FAROL[0] - 30, FAROL[1] + 76, '#fff3c0'), ('som', "som", SOM[0] - 18, SOM[1] + 76, '#b9a8ff'),
                                ('arr', "motor de arranque", ARR[0] - 150, ARR[1] + 66, '#ff8a9a')):
        a = 1.0 if hl is None or hl == key else 0.5
        cr.set_source_rgba(*hexc(col, a)); cr.move_to(x, y); cr.show_text(txt)
    if hl == 'arr':
        cr.set_source_rgba(*hexc('#ffd166', 0.6 + 0.4 * math.sin(t * 6))); cr.set_line_width(5); rrect(cr, ARR[0] - 110, ARR[1] - 56, 250, 140, 20); cr.stroke()
    if hl == 'farol':
        cr.set_source_rgba(*hexc('#ffd166', 0.6 + 0.4 * math.sin(t * 6))); cr.set_line_width(5); rrect(cr, FAROL[0] - 70, FAROL[1] - 70, 150, 170, 20); cr.stroke()

# ---------- painel: voltímetro, amperímetro, luz da bateria ----------
def panel(cr, st, t):
    x, y = 70, 1175
    cr.set_source_rgba(*hexc('#0e0b1c', 0.8)); rrect(cr, x, y, 400, 110, 22); cr.fill()
    font(cr, 22); cr.set_source_rgba(*hexc('#9a94b8')); cr.move_to(x + 22, y + 34); cr.show_text("VOLTÍMETRO")
    v = st['volt'] + (0.05 * math.sin(t * 13) if st['eng'] else 0)
    col = '#7CF5C4' if v >= 13.5 else ('#ffd166' if v >= 12.3 else '#ff5d7a')
    font(cr, 58); cr.set_source_rgba(*hexc(col)); cr.move_to(x + 22, y + 94); cr.show_text(f"{v:.1f} V")
    if st['amp'] > 5:
        font(cr, 22); cr.set_source_rgba(*hexc('#9a94b8')); cr.move_to(x + 250, y + 34); cr.show_text("CORRENTE")
        font(cr, 46); cr.set_source_rgba(*hexc('#ff5d7a')); cr.move_to(x + 250, y + 90); cr.show_text(f"{int(st['amp'])} A")
    # luz da bateria
    on = st['light']
    lx, ly = 540, 1230
    cr.set_source_rgba(*hexc('#2a2540')); rrect(cr, lx - 46, ly - 40, 92, 80, 16); cr.fill()
    if on > 0.05:
        cr.set_source_rgba(1, 0.2, 0.2, 0.35 * on); cr.arc(lx, ly, 64, 0, 2 * PI); cr.fill()
    col = mix('#4a4560', '#ff3b3b', on * (0.75 + 0.25 * math.sin(t * 9)))
    cr.set_source_rgba(*col); cr.rectangle(lx - 28, ly - 14, 56, 32); cr.fill()
    cr.rectangle(lx - 20, ly - 22, 10, 8); cr.rectangle(lx + 10, ly - 22, 10, 8); cr.fill()
    cr.set_source_rgba(*hexc('#2a2540')); cr.set_line_width(4)
    cr.move_to(lx - 20, ly + 2); cr.line_to(lx - 8, ly + 2); cr.move_to(lx - 14, ly - 4); cr.line_to(lx - 14, ly + 8)
    cr.move_to(lx + 8, ly + 2); cr.line_to(lx + 20, ly + 2); cr.stroke()

def stage(cr, n, name, col, t):
    a = ease(t / 0.3); font(cr, 64)
    txt = f"{n}/4  {name}" if n else name
    e = cr.text_extents(txt); bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1680, bw, 100, 50); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1753); cr.show_text(txt)

def banner(cr, txt, col, fg, t, size=54):
    a = ease(t / 0.3)
    font(cr, size); e = cr.text_extents(txt); bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1680, bw, 100, 50); cr.fill()
    text_center(cr, txt, CX, 1750, size, hexc(fg, a))

def tag(cr, txt, col, x, y, a, size=34):
    font(cr, size); e = cr.text_extents(txt)
    if x is None: x = CX - e[4] / 2
    cr.set_source_rgba(*hexc('#0e0b1c', 0.8 * a)); rrect(cr, x - 14, y - size - 4, e[4] + 28, size + 22, 14); cr.fill()
    cr.set_source_rgba(*hexc(col, a)); cr.move_to(x, y); cr.show_text(txt)

BAT = (hexc('#ffffff'), hexc('#1d1a2e'), hexc('#2aa36b'))
ALT = (hexc('#ffffff'), hexc('#1d1a2e'), hexc('#7a5cff'))

SCENES = [
    dict(kind='hook', txt="Seu carro não pegou hoje? A culpa é DESSE alternador aí!"),
    dict(n=1, name='O ALTERNADOR', col='#b9a8ff', kind='s1', txt="A correia me gira e eu gero energia. Motor ligado? Quem banca tudo sou eu."),
    dict(n=2, name='A PARTIDA', col='#ff8a9a', kind='s2', txt="Eu guardo energia pra partida: o arranque puxa mais de 100 A de mim!"),
    dict(n=3, name='A RECARGA', col='#7CF5C4', kind='s3', txt="Eu te recarrego: alternada vira contínua e o regulador segura uns 14 V."),
    dict(n=4, name='O FAROL ACESO', col='#ffd166', kind='s4', txt="Farol aceso com o carro desligado: o alternador não gira e eu descarrego."),
    dict(kind='s5', txt="Bateria dura de 2 a 5 anos. Luz da bateria acesa? Confere a carga!"),
    dict(kind='end'),
]
for i, sc in enumerate(SCENES): sc['i'] = i; sc['d'] = D[i]

def moods(k, t):
    """(humor da bateria, humor do alternador)"""
    if k == 'hook':
        return ('bravo' if t > kw(0, 'E se') else 'tonto', 'susto' if t > kw(0, 'pode olhar') else 'calmo')
    if k == 's1':
        return ('marra', 'aperto' if t < kw(1, 'Eu sou') else ('feliz' if t < kw(1, 'Com o motor') else 'marra'))
    if k == 's2':
        if t < kw(2, 'O motor de arranque'): return ('marra', 'calmo')
        if t < kw(2, 'Isso ninguém'): return ('aperto', 'susto')
        return ('marra', 'calmo')
    if k == 's3':
        return ('calmo' if t < kw(3, 'Eu gero') else 'feliz', 'marra' if t < kw(3, 'Eu gero') else 'feliz')
    if k == 's4':
        if t < kw(4, 'Sem motor'): return ('bravo', 'susto')
        if t < kw(4, 'E eu fui'): return ('bravo', 'calmo')
        return ('tonto', 'susto')
    if k == 's5':
        return ('calmo', 'feliz' if t < kw(5, 'E se a luz') else 'bravo')
    return ('feliz', 'feliz')

def frame(cr, sc, t):
    k = sc['kind']; i = sc['i']; m = mouth_at(i, t); st = state(k, t)
    mB = m if SPK[i] == 'B' else 0.0; mA = m if SPK[i] == 'A' else 0.0
    moB, moA = moods(k, t)
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 560); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "A SUSPENSÃO", 0, 70, 112, hexc('#ffd166'))
        text_center(cr, "(a que aguenta cada buraco)", 0, 160, 40, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 920, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 992, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta qual peça", CX, 1170, 56, (1, 1, 1, a2))
        text_center(cr, "você quer ver depois", CX, 1240, 56, (1, 1, 1, a2))
        battery(cr, st, 'feliz', t, mB, x=CX - 220, y=1520, sc=0.8)
        alternator(cr, st, 'feliz', t, mA, x=CX + 220, y=1500, sc=0.8)
        return
    bg(cr)
    if st['night'] > 0:
        cr.set_source_rgba(0.02, 0.02, 0.08, 0.45 * st['night']); cr.paint()
        for j, (sx, sy) in enumerate(((120, 640), (980, 610), (680, 660), (60, 1120), (1010, 1180))):
            cr.set_source_rgba(1, 1, 0.9, 0.5 + 0.4 * math.sin(t * 3 + j)); cr.arc(sx, sy, 4, 0, 2 * PI); cr.fill()
    header(cr)
    hl_e = k in ('s1',) and t < kw(1, 'Com o motor') or (k == 's5' and t >= kw(5, 'confere'))
    hl_c = 'arr' if (k == 's2' and t >= kw(2, 'O motor de arranque') - 0.2 and t < kw(2, 'Isso ninguém')) else ('farol' if k == 's4' and t < kw(4, 'Sem motor') else None)
    circuit(cr, st, t, hl_c)
    engine_block(cr, st, t, hl=hl_e)
    panel(cr, st, t)
    battery(cr, st, moB, t, mB)
    alternator(cr, st, moA, t, mA)
    # etiquetas dos personagens
    font(cr, 30)
    e = cr.text_extents("BATERIA"); cr.set_source_rgba(*hexc('#7CF5C4', 0.9)); cr.move_to(BX - e[4] / 2, 1058); cr.show_text("BATERIA")
    cr.set_source_rgba(*hexc('#b9a8ff', 0.9)); cr.move_to(PX + PR + 22, PY + 12); cr.show_text("ALTERNADOR")
    TY = 1130
    if k == 'hook':
        if st['fail'] > 0: tag(cr, "rec... rec... tec.", '#ff5d7a', 560, 1290, 0.8 + 0.2 * math.sin(t * 10), 36)
        banner(cr, "O CARRO NÃO PEGOU!", '#ff5d7a', '#ffffff', t - 0.3, 56)
    elif k == 's1':
        if t > kw(1, 'A correia'): tag(cr, "a correia gira", '#ffd166', 885, 1250, ease((t - kw(1, 'A correia')) / 0.3), 26)
        stage(cr, sc['n'], sc['name'], sc['col'], t)
    elif k == 's2':
        if t > kw(2, 'O motor de arranque'): tag(cr, "a partida puxa mais de 100 A", '#ff8a9a', 520, 1290, ease((t - kw(2, 'O motor de arranque')) / 0.3), 30)
        stage(cr, sc['n'], sc['name'], sc['col'], t)
    elif k == 's3':
        if t > kw(3, 'Eu gero'): tag(cr, "alternada → diodos → contínua", '#7CF5C4', 560, 1290, ease((t - kw(3, 'Eu gero')) / 0.3), 28)
        stage(cr, sc['n'], sc['name'], sc['col'], t)
    elif k == 's4':
        if t > kw(4, 'Sem motor'): tag(cr, "motor desligado = alternador parado", '#ffd166', 560, 1290, ease((t - kw(4, 'Sem motor')) / 0.3), 26)
        stage(cr, sc['n'], sc['name'], sc['col'], t)
    elif k == 's5':
        if t < kw(5, 'e partida'): banner(cr, "DURA DE 2 A 5 ANOS", '#7CF5C4', '#0e2a22', t - 0.3, 56)
        elif t < kw(5, 'E se a luz'): banner(cr, "PARTIDA ARRASTADA = AVISO", '#ffd166', '#1d1a2e', t - kw(5, 'e partida'), 50)
        else: banner(cr, "LUZ ACESA? CONFERE A CARGA", '#ff3b3b', '#ffffff', t - kw(5, 'E se a luz'), 48)
        if t > kw(5, 'E se a luz'): tag(cr, "← luz da bateria", '#ff8a8a', 610, 1245, ease((t - kw(5, 'E se a luz')) / 0.3), 28)
    who = SPK[i]
    if who == 'B': bubble(cr, "BATERIA", sc['txt'], CX, 410, 900, *BAT, t - 0.5, tailx=BX - CX)
    else: bubble(cr, "ALTERNADOR", sc['txt'], CX, 410, 900, *ALT, t - 0.5, tailx=AX - CX)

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
        for j, (si, tt) in enumerate([(0, 1.5), (0, 5.0), (1, 3.0), (1, 7.0), (2, 2.0), (2, 5.5), (2, 8.0), (3, 6.0),
                                      (4, 2.0), (4, 8.5), (5, 2.0), (5, 10.0), (6, 2.5)]):
            render_scene(SCENES[si], f'{WORK}/still{j:02d}.png', only_t=tt)
    elif sys.argv[1] == 'scene':
        sc = SCENES[int(sys.argv[2])]; render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
    else:
        json.dump(D, open(f'{WORK}/D.json', 'w'))
        with open(f'{WORK}/list.txt', 'w') as f:
            for sc in SCENES:
                f.write(f"file 'scene{sc['i']}.mp4'\n")
