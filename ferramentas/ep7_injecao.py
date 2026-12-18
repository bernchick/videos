"""Seu carro, se ele falasse - Ep. 7: a injeção eletrônica (o bico injetor).
Uso: python3 ep7_injecao.py stills|render|scene N WORKDIR  (WORKDIR com v0..v6.wav da narração)"""
import cairocffi as cairo, math, subprocess, sys, os, json
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg)
from ep4_embreagem import face

CX = W / 2
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = sys.argv[-1] if len(sys.argv) > 2 else '/home/claude/inj'
INJ = (hexc('#ffffff'), hexc('#1d1a2e'), hexc('#ffb36b'))
FALAS = [l.strip() for l in open(f'{HERE}/ep7_falas.txt', encoding='utf-8') if l.strip()]
IX, IY = CX, 760          # centro do corpo do bico (personagem)
TIPY = 945                # ponta do bico
PD = 0.62                 # período visual de um ciclo de injeção (s)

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

def kw(i, word):
    """instante aproximado (s, dentro da cena) em que a palavra é falada"""
    txt = FALAS[i]; p = txt.find(word)
    if p < 0: raise ValueError(word)
    return 0.3 + VOICE[i] * p / len(txt)

def mouth_at(i, t):
    f = int((t - 0.3) * FPS)
    if f < 0 or f >= len(ENV[i]): return 0.0
    return float(ENV[i][f])

def header(cr):
    font(cr, 38)
    txt = "SEU CARRO, SE ELE FALASSE  •  EP. 7"
    e = cr.text_extents(txt)
    bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

def mix(c1, c2, u, a=1.0):
    u = max(0.0, min(1.0, u))
    x, y = hexc(c1), hexc(c2)
    return tuple(x[i] * (1 - u) + y[i] * u for i in range(3)) + (a,)

def fuelc(st, a=1.0): return mix('#ffe9a8', '#8a6a3a', st['murky'], a)

# ---------- estado de cada cena ----------
def state(k, t):
    st = dict(pw=3.0, lam=1.0, rpm=1.0, dirt=0.0, murky=0.0, crook=0.0, drip=0.0, shake=0.0,
              sens=-1, lamsig=0.0, mil=0.0, press=1.0, hot=0.0)
    if k == 'hook':
        b = kw(0, 'batizado')
        u = ease((t - b) / 0.6)
        st.update(murky=u, dirt=u, crook=u, drip=u, shake=0.6 * u, lam=1.0 + 0.1 * u * math.sin(t * 5))
    elif k == 's1':
        st.update(pw=2.6 + 0.6 * ease((t - kw(1, 'milésimos')) / 1.0))
    elif k == 's2':
        u = ease((t - kw(2, 'calcula')) / 1.2)
        st['sens'] = (0 if t >= kw(2, 'quanto ar') else -1) + (t >= kw(2, 'temperatura')) + (t >= kw(2, 'rotação'))
        if t >= kw(2, 'quanto ar'): st['sens'] = 0 + (t >= kw(2, 'temperatura')) + (t >= kw(2, 'rotação'))
        if t >= kw(2, 'calcula'): st['sens'] = 3
        st.update(rpm=1.0 + 1.1 * u, pw=3.0 + 2.6 * u)
    elif k == 's3':
        tp, tr = kw(3, 'Mistura pobre'), kw(3, 'Mistura rica')
        st['lamsig'] = ease((t - kw(3, 'sonda')) / 0.4)
        lam, pw = 1.0 + 0.015 * math.sin(t * 6), 3.0
        if tp - 0.3 <= t < tr - 0.3:
            v = t - (tp - 0.3)
            lam = 1.0 + 0.13 * ease(v / 0.4) * (1 - ease((v - 1.4) / 1.0))
            pw = 3.0 + 1.0 * ease((v - 0.8) / 0.8)
        elif t >= tr - 0.3:
            v = t - (tr - 0.3)
            lam = 1.0 - 0.13 * ease(v / 0.4) * (1 - ease((v - 1.4) / 1.0))
            pw = 4.0 - 1.6 * ease((v - 0.8) / 0.8) + 0.6 * ease((v - 2.4) / 0.8)
        st.update(lam=lam, pw=pw)
    elif k == 's4':
        st['murky'] = ease((t - kw(4, 'O batizado')) / 0.8)
        st['dirt'] = ease((t - kw(4, 'sujeira')) / 1.4)
        st['crook'] = ease((t - kw(4, 'torto')) / 0.5)
        st['drip'] = ease((t - kw(4, 'pingando')) / 0.4)
        st['shake'] = ease((t - kw(4, 'engasga')) / 0.4)
        st['lam'] = 1.0 + 0.14 * st['crook'] * math.sin(t * 7.3) * math.sin(t * 2.1 + 1)
    elif k == 's5':
        st['mil'] = ease((t - kw(5, 'a luz')) / 0.3)
    return st

def is_open(t, pw, rpm=1.0):
    per = PD / rpm
    return (t % per) < per * min(0.85, pw / 8.0)

# ---------- spray ----------
def spray(cr, x, y, t, st, scale=1.0, n=70, ang0=PI / 2, cone=0.33):
    """gotinhas saindo da ponta (x, y): só nascem enquanto o bico está aberto"""
    life = 0.42
    col = fuelc(st)
    for j in range(n):
        ph = ((t / life) + j / n) % 1
        tb = t - ph * life
        if not is_open(tb, st['pw'], st['rpm']): continue
        r1 = ((j * 0.618034) % 1) - 0.5
        r2 = (j * 0.3819) % 1
        a = ang0 + r1 * 2 * cone + st['crook'] * 0.55 * (1 if j % 3 else -0.4)
        sp = (115 + 50 * r2) * scale
        big = st['crook'] > 0.3 and j % 5 == 0
        xx = x + math.cos(a) * sp * ph
        yy = y + math.sin(a) * sp * ph + (120 * ph * ph * scale if big else 0)
        rad = (2.2 + 4.5 * ph) * scale * (2.2 if big else 1.0)
        cr.set_source_rgba(col[0], col[1], col[2], 0.85 * (1 - ph) ** 0.7)
        cr.arc(xx, yy, rad, 0, 2 * PI); cr.fill()
    if st['drip'] > 0.05:   # pingo escorrendo da ponta suja
        ph = (t * 0.9) % 1
        cr.set_source_rgba(*mix('#ffe9a8', '#8a6a3a', st['murky'], st['drip']))
        cr.save(); cr.translate(x + 4 * scale, y + 6 * scale + 90 * scale * ph * ph)
        cr.scale(1, 1.35); cr.arc(0, 0, (5 + 4 * min(1, ph * 3)) * scale, 0, 2 * PI); cr.restore(); cr.fill()

# ---------- o bico injetor (personagem) ----------
def injector(cr, st, mood, t, mouth, x=IX, y=IY, sc=1.0, face_on=True, spray_on=True):
    cr.save()
    sh = 5 * st['shake'] * math.sin(t * 37) * (1 if (t * 3) % 1 < 0.5 else 0)
    cr.translate(x + sh, y); cr.scale(sc, sc)
    op = is_open(t, st['pw'], st['rpm'])
    bw, top, bot = 190, -150, 130
    # sombra
    cr.set_source_rgba(0, 0, 0, 0.35); rrect(cr, -bw / 2 + 10, top - 30, bw, bot - top + 60, 40); cr.fill()
    # entrada de combustível + anel de vedação
    cr.set_source_rgba(*hexc('#c9c4d8')); rrect(cr, -40, top - 70, 80, 80, 14); cr.fill()
    cr.set_source_rgba(*hexc('#2a8a5a')); rrect(cr, -50, top - 52, 100, 18, 9); cr.fill()
    cr.set_source_rgba(*fuelc(st, 0.9)); cr.rectangle(-18, top - 70, 36, 70); cr.fill()
    if st['press'] > 0:   # combustível descendo pela entrada
        for j in range(4):
            ph = (t * 2.2 + j / 4) % 1
            cr.set_source_rgba(1, 1, 1, 0.6 * math.sin(PI * ph)); cr.arc(0, top - 66 + 66 * ph, 6, 0, 2 * PI); cr.fill()
    # conector elétrico (pisca quando a central manda abrir)
    cr.set_source_rgba(*hexc('#7a5cff')); rrect(cr, bw / 2 - 10, top + 20, 80, 64, 12); cr.fill()
    cr.set_source_rgba(*hexc('#ffd166' if op else '#4a3a9a')); rrect(cr, bw / 2 + 40, top + 34, 22, 36, 6); cr.fill()
    if op:
        cr.set_source_rgba(1, 0.85, 0.3, 0.5); cr.set_line_width(4)
        for k in (-1, 1):
            cr.move_to(bw / 2 + 70, top + 52 + 14 * k); cr.line_to(bw / 2 + 92, top + 52 + 24 * k); cr.stroke()
    # corpo
    g = cairo.LinearGradient(-bw / 2, 0, bw / 2, 0)
    g.add_color_stop_rgba(0, *hexc('#3a3550')); g.add_color_stop_rgba(0.35, *hexc('#8a84a8'))
    g.add_color_stop_rgba(0.6, *hexc('#6a6488')); g.add_color_stop_rgba(1, *hexc('#2a2540'))
    cr.set_source(g); rrect(cr, -bw / 2, top, bw, bot - top, 44); cr.fill()
    # faixas da bobina (cobre)
    cr.set_source_rgba(*hexc('#e8873a', 0.85))
    for yy in (top + 14, bot - 34):
        rrect(cr, -bw / 2 + 6, yy, bw - 12, 18, 9); cr.fill()
    # bico (afunila até a ponta)
    cr.set_source_rgba(*hexc('#b8b4c8'))
    cr.move_to(-48, bot - 6); cr.line_to(48, bot - 6); cr.line_to(18, TIPY - IY - 6); cr.line_to(-18, TIPY - IY - 6); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc('#2a2540')); rrect(cr, -20, TIPY - IY - 12, 40, 14, 5); cr.fill()
    # agulha visível numa janelinha: sobe quando abre
    lift = 7 if op else 0
    cr.set_source_rgba(*hexc('#1d1a2e', 0.6)); rrect(cr, -12, bot + 6, 24, 50, 6); cr.fill()
    cr.set_source_rgba(*hexc('#e9e6f2')); rrect(cr, -5, bot + 6 - lift, 10, 46, 4); cr.fill()
    # sujeira / verniz na ponta
    if st['dirt'] > 0.02:
        cr.set_source_rgba(*hexc('#3a2410', 0.9 * st['dirt']))
        for k, (dx, dy, r) in enumerate(((-14, 2, 9), (10, 5, 11), (0, 9, 8), (-22, -8, 7), (20, -6, 6))):
            cr.arc(dx, TIPY - IY + dy - 4, r * (0.4 + 0.6 * st['dirt']), 0, 2 * PI); cr.fill()
    if face_on:
        face(cr, 0, -30, mood, t, mouth, s=1.12)
    if spray_on:
        spray(cr, 0, TIPY - IY + 4, t, st)
    cr.restore()

# ---------- diagrama do sistema (embaixo) ----------
ECU = (60, 1330, 250, 150)
SENS = [("AR", 80), ("TEMP", 170), ("RPM", 260)]
SENSY = 1245
MIX_ = (465, 1255)                     # bico pequeno no coletor
CYL = (590, 750)                       # paredes do cilindro
HEADY = 1340
LAMX, LAMY = 905, 1250
PIPEY0, PIPEY1 = 1300, 1340

def poly_pt(pts, u):
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    s = u * sum(L)
    for i, l in enumerate(L):
        if s <= l: f = s / l; return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
        s -= l
    return pts[-1]

def wire(cr, pts, col, w=5):
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(*col); cr.set_line_width(w); cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.stroke()

def signal(cr, pts, t, col, a, speed=0.9, n=4):
    if a <= 0.02: return
    for j in range(n):
        u = (t * speed + j / n) % 1
        xx, yy = poly_pt(pts, u)
        cr.set_source_rgba(*hexc(col, a)); cr.arc(xx, yy, 8, 0, 2 * PI); cr.fill()

W_INJ = [(ECU[0] + ECU[2], 1360), (400, 1360), (400, 1225), (MIX_[0], 1225), (MIX_[0], MIX_[1] - 18)]
W_LAM = [(LAMX, LAMY - 30), (LAMX, 1215), (1010, 1215), (1010, 1658), (165, 1658), (165, ECU[1] + ECU[2] * 0 + 150)]

def diagram(cr, st, t, hl=None):
    th = t * 2 * PI * 0.8 * st['rpm']
    sh = 4 * st['shake'] * math.sin(t * 31) * (1 if (t * 3) % 1 < 0.5 else 0)
    op = is_open(t, st['pw'], st['rpm'])
    # fios (fundo)
    wire(cr, W_INJ, hexc('#4a4560'), 6)
    wire(cr, W_LAM, hexc('#4a4560'), 6)
    for k, (nm, sx) in enumerate(SENS):
        wire(cr, [(sx + 30, SENSY + 30), (sx + 30, ECU[1])], hexc('#4a4560'), 5)
    # sinais
    signal(cr, W_INJ, t, '#ffd166', 1.0 if op else 0.15, 1.6)
    signal(cr, W_LAM, t, '#7CF5C4', st['lamsig'], 0.5, 7)
    for k, (nm, sx) in enumerate(SENS):
        on = st['sens'] >= k
        if on:
            for j in range(2):
                ph = (t * 1.6 + j / 2 + k * 0.2) % 1
                cr.set_source_rgba(*hexc('#6ec6ff', 0.95)); cr.arc(sx + 30, SENSY + 30 + (ECU[1] - SENSY - 30) * ph, 7, 0, 2 * PI); cr.fill()
    # sensores
    font(cr, 22)
    for k, (nm, sx) in enumerate(SENS):
        on = st['sens'] >= k
        cr.set_source_rgba(*hexc('#6ec6ff' if on else '#3a3550')); rrect(cr, sx, SENSY - 30, 60, 60, 14); cr.fill()
        e = cr.text_extents(nm)
        cr.set_source_rgba(*hexc('#0e0b1c' if on else '#9a94b8')); cr.move_to(sx + 30 - e[4] / 2, SENSY + 8); cr.show_text(nm)
    # central (ECU)
    ex, ey, ew, eh = ECU
    cr.set_source_rgba(*hexc('#2a2540')); rrect(cr, ex, ey, ew, eh, 18); cr.fill()
    cr.set_source_rgba(*hexc('#7a5cff')); rrect(cr, ex + 60, ey + 30, ew - 120, eh - 60, 10); cr.fill()
    cr.set_source_rgba(*hexc('#c9c4d8')); cr.set_line_width(4)
    for k in range(5):
        xx = ex + 72 + k * (ew - 144) / 4
        cr.move_to(xx, ey + 18); cr.line_to(xx, ey + 30); cr.stroke(); cr.move_to(xx, ey + eh - 30); cr.line_to(xx, ey + eh - 18); cr.stroke()
    blink = 0.5 + 0.5 * math.sin(t * 12)
    cr.set_source_rgba(*hexc('#7CF5C4', 0.4 + 0.6 * blink)); cr.arc(ex + ew - 28, ey + 26, 8, 0, 2 * PI); cr.fill()
    if st['sens'] >= 3:   # pensando
        for k in range(3):
            a = 0.3 + 0.7 * ((math.sin(t * 8 - k) + 1) / 2)
            cr.set_source_rgba(1, 1, 1, a); cr.arc(ex + ew / 2 - 24 + k * 24, ey + eh / 2, 7, 0, 2 * PI); cr.fill()
    # coletor de admissão + ar entrando
    cr.set_source_rgba(*hexc('#3a3550')); cr.rectangle(400 + 30, PIPEY0, CYL[0] - 430, PIPEY1 - PIPEY0); cr.fill()
    cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(3):
        ph = (t * 1.2 * st['rpm'] + j / 3) % 1
        xx = 430 + (CYL[0] - 450) * ph
        cr.set_source_rgba(*hexc('#6ec6ff', 0.8 * math.sin(PI * ph))); cr.move_to(xx, 1320); cr.line_to(xx + 26, 1320); cr.stroke()
    # bico pequeno no coletor
    mx, my = MIX_
    cr.set_source_rgba(*hexc('#8a84a8')); rrect(cr, mx - 14, my - 40, 28, 44, 8); cr.fill()
    cr.set_source_rgba(*hexc('#b8b4c8')); cr.move_to(mx - 10, my + 4); cr.line_to(mx + 10, my + 4); cr.line_to(mx + 4, PIPEY0 + 2); cr.line_to(mx - 4, PIPEY0 + 2); cr.close_path(); cr.fill()
    spray(cr, mx, PIPEY0 + 4, t, st, scale=0.32, n=30, ang0=PI / 2 - 0.5, cone=0.3)
    # cabeçote e cilindro
    cx0, cx1 = CYL
    cr.save(); cr.translate(sh, 0)
    cr.set_source_rgba(*hexc('#4a4560')); rrect(cr, cx0 - 30, 1270, cx1 - cx0 + 60, 80, 14); cr.fill()
    cr.set_source_rgba(*hexc('#4a4560')); cr.rectangle(cx0 - 22, HEADY, 22, 260); cr.fill(); cr.rectangle(cx1, HEADY, 22, 260); cr.fill()
    py = 1440 + 70 * math.cos(th)
    # mistura dentro do cilindro / chama
    phase = (th % (4 * PI)) / (4 * PI)     # 0-0.25 admissão, .25-.5 compressão, .5-.75 explosão, .75-1 escape
    lam = st['lam']
    if phase < 0.5:
        cr.set_source_rgba(*fuelc(st, 0.25 + 0.3 * phase)); cr.rectangle(cx0, HEADY, cx1 - cx0, py - HEADY); cr.fill()
    elif phase < 0.75:
        fl = 1 - (phase - 0.5) / 0.25
        weak = st['shake'] * (1 if (t * 2.3) % 1 < 0.5 else 0)
        cr.set_source_rgba(*mix('#ffd166', '#ff5d2a', 1 - fl, 0.85 * fl * (1 - 0.8 * weak))); cr.rectangle(cx0, HEADY, cx1 - cx0, py - HEADY); cr.fill()
    else:
        cr.set_source_rgba(0.6, 0.6, 0.65, 0.35); cr.rectangle(cx0, HEADY, cx1 - cx0, py - HEADY); cr.fill()
    cr.set_source_rgba(*hexc('#c9c4d8')); rrect(cr, cx0 + 4, py, cx1 - cx0 - 8, 62, 8); cr.fill()
    cr.set_source_rgba(*hexc('#8a84a8'))
    for k in range(2): cr.rectangle(cx0 + 4, py + 12 + k * 14, cx1 - cx0 - 8, 5); cr.fill()
    # biela até sair de cena
    cr.set_source_rgba(*hexc('#8a84a8')); cr.set_line_width(14)
    cr.move_to((cx0 + cx1) / 2, py + 40); cr.line_to((cx0 + cx1) / 2 + 40 * math.sin(th), 1600); cr.stroke()
    # vela
    cr.set_source_rgba(*hexc('#e9e6f2')); rrect(cr, (cx0 + cx1) / 2 - 10, 1248, 20, 40, 5); cr.fill()
    if 0.5 <= phase < 0.53:
        cr.set_source_rgba(1, 1, 0.6, 1); cr.arc((cx0 + cx1) / 2, HEADY + 8, 14, 0, 2 * PI); cr.fill()
    cr.restore()
    # escapamento + sonda
    cr.set_source_rgba(*hexc('#3a3550')); cr.rectangle(cx1 + 22, PIPEY0, 1000 - cx1 - 22, PIPEY1 - PIPEY0); cr.fill()
    gascol = mix('#9a94b8', '#3a3530', max(0, (1 - lam) / 0.14), 0.8) if lam <= 1 else mix('#9a94b8', '#ff8a5a', (lam - 1) / 0.14, 0.8)
    for j in range(6):
        ph = (t * 0.8 * st['rpm'] + j / 6) % 1
        xx = cx1 + 30 + (1000 - cx1 - 40) * ph
        cr.set_source_rgba(*gascol[:3], 0.8 * math.sin(PI * ph)); cr.arc(xx, 1320 + 5 * math.sin(t * 5 + j), 12, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#e9e6f2')); rrect(cr, LAMX - 14, LAMY - 30, 28, 82, 8); cr.fill()
    cr.set_source_rgba(*hexc('#7CF5C4')); rrect(cr, LAMX - 20, LAMY + 10, 40, 16, 6); cr.fill()
    # rótulos
    font(cr, 28)
    for key, txt, x, y, col in (('central', "central", ECU[0] + 70, ECU[1] + ECU[3] + 40, '#b9a8ff'),
                                ('bico', "bico", MIX_[0] - 28, 1395, '#ffb36b'),
                                ('motor', "cilindro", CYL[0] + 15, 1632, '#e9e6f2'),
                                ('sonda', "sonda lambda", LAMX - 100, 1195, '#7CF5C4'),
                                ('sens', "sensores", 105, 1192, '#6ec6ff')):
        a = 1.0 if hl is None or key == hl else 0.45
        cr.set_source_rgba(*hexc(col, a)); cr.move_to(x, y); cr.show_text(txt)
    if hl:
        box = dict(central=(ECU[0] - 12, ECU[1] - 12, ECU[2] + 24, ECU[3] + 24), bico=(MIX_[0] - 40, MIX_[1] - 56, 80, 120),
                   sonda=(LAMX - 44, LAMY - 50, 88, 120), sens=(66, SENSY - 44, 270, 88), motor=(CYL[0] - 44, 1258, CYL[1] - CYL[0] + 88, 360))[hl]
        cr.set_source_rgba(*hexc('#ffd166', 0.6 + 0.4 * math.sin(t * 6))); cr.set_line_width(5); rrect(cr, *box, 18); cr.stroke()

def meters(cr, st, t, a=1.0):
    font(cr, 28)
    y = 1068
    cr.set_source_rgba(*hexc('#ffd166', a)); cr.move_to(90, y + 24); cr.show_text("PULSO")
    cr.set_source_rgba(1, 1, 1, 0.12 * a); rrect(cr, 300, y, 420, 30, 15); cr.fill()
    cr.set_source_rgba(*hexc('#ffd166', a)); rrect(cr, 300, y, max(30, 420 * min(1, st['pw'] / 7)), 30, 15); cr.fill()
    cr.move_to(740, y + 25); cr.show_text(f"{st['pw']:.1f} ms")
    y = 1116
    lam = st['lam']
    cr.set_source_rgba(*hexc('#7CF5C4', a)); cr.move_to(90, y + 24); cr.show_text("MISTURA")
    g = cairo.LinearGradient(300, 0, 720, 0)
    g.add_color_stop_rgba(0, *hexc('#ff8a5a', 0.6 * a)); g.add_color_stop_rgba(0.5, *hexc('#7CF5C4', 0.6 * a)); g.add_color_stop_rgba(1, *hexc('#8a84a8', 0.6 * a))
    cr.set_source(g); rrect(cr, 300, y, 420, 30, 15); cr.fill()
    font(cr, 20); cr.set_source_rgba(1, 1, 1, 0.8 * a)
    cr.move_to(308, y + 22); cr.show_text("POBRE"); cr.move_to(650, y + 22); cr.show_text("RICA")
    nx = 510 - (lam - 1) / 0.15 * 200
    cr.set_source_rgba(1, 1, 1, a); rrect(cr, nx - 5, y - 8, 10, 46, 5); cr.fill()
    font(cr, 28); cr.set_source_rgba(*hexc('#7CF5C4', a)); cr.move_to(740, y + 25); cr.show_text(f"λ {lam:.2f}")
    # luz da injeção no painel
    on = st['mil']
    cx, cy = 960, 1112
    cr.set_source_rgba(*hexc('#2a2540')); rrect(cr, cx - 52, cy - 44, 104, 88, 18); cr.fill()
    col = mix('#4a4560', '#ffb020', on * (0.75 + 0.25 * math.sin(t * 9)))
    if on > 0.05:
        cr.set_source_rgba(1, 0.7, 0.1, 0.35 * on); cr.arc(cx, cy, 70, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*col)   # motorzinho estilizado
    cr.rectangle(cx - 28, cy - 14, 50, 30); cr.fill()
    cr.rectangle(cx - 14, cy - 24, 22, 10); cr.fill()
    cr.rectangle(cx - 40, cy - 6, 12, 14); cr.fill()
    cr.rectangle(cx + 22, cy - 10, 10, 8); cr.rectangle(cx + 30, cy - 18, 8, 24); cr.fill()

def stage(cr, n, name, col, t):
    a = ease(t / 0.3)
    font(cr, 64)
    txt = f"{n}/4  {name}" if n else name
    e = cr.text_extents(txt)
    bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1680, bw, 100, 50); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1753); cr.show_text(txt)

def banner(cr, txt, col, fg, t, size=54):
    a = ease(t / 0.3)
    font(cr, size); e = cr.text_extents(txt); bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1680, bw, 100, 50); cr.fill()
    text_center(cr, txt, CX, 1750, size, hexc(fg, a))

def tag(cr, txt, col, x, y, a, size=36):
    font(cr, size); e = cr.text_extents(txt)
    if x is None: x = CX - e[4] / 2
    cr.set_source_rgba(*hexc('#0e0b1c', 0.75 * a)); rrect(cr, x - 14, y - size - 4, e[4] + 28, size + 22, 14); cr.fill()
    cr.set_source_rgba(*hexc(col, a)); cr.move_to(x, y); cr.show_text(txt)

SCENES = [
    dict(kind='hook'),
    dict(n=1, name='O JATO', col='#ffb36b', kind='s1', hl='bico',
         txt="A central mandou: eu abro uns milésimos e borrifo névoa."),
    dict(n=2, name='A CENTRAL', col='#b9a8ff', kind='s2', hl='central',
         txt="A central lê ar, temperatura e rotação e calcula a dose de cada ciclo."),
    dict(n=3, name='A SONDA', col='#7CF5C4', kind='s3', hl='sonda',
         txt="A sonda lambda cheira o escape. Pobre? Abro mais. Rica? Fecho antes."),
    dict(n=4, name='O COMBUSTÍVEL', col='#ff8a5a', kind='s4', hl=None,
         txt="Batizado suja meu furinho: jato torto, pingando. Engasga!"),
    dict(kind='s5', hl=None, txt="Posto de confiança, filtro no prazo. Luz acesa? Scanner!"),
    dict(kind='end'),
]
for i, sc in enumerate(SCENES): sc['i'] = i; sc['d'] = D[i]

def frame(cr, sc, t):
    k = sc['kind']; i = sc['i']; m = mouth_at(i, t); st = state(k, t)
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 560); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "O ALTERNADOR", 0, 70, 112, hexc('#ffd166'))
        text_center(cr, "(e a bateria, brigando com ele)", 0, 160, 40, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 920, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 992, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta qual peça", CX, 1170, 56, (1, 1, 1, a2))
        text_center(cr, "você quer ver depois", CX, 1240, 56, (1, 1, 1, a2))
        injector(cr, st, 'feliz', t, m, x=CX, y=1500, sc=0.85)
        return
    bg(cr, 0.25 * st['shake']); header(cr)
    if k == 'hook':
        b = kw(0, 'A primeira')
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 335); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Eu sou o BICO INJETOR.", 0, -40, 62, (1, 1, 1, 1))
        text_center(cr, "(o radiador me chamou)", 0, 36, 44, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        if t > b:
            s2 = ease_out_back((t - b) / 0.45)
            cr.save(); cr.translate(CX, 470); cr.scale(max(s2, .001), max(s2, .001))
            text_center(cr, "EU PERCEBO O", 0, -30, 58, hexc('#ffd166', ease((t - b) / 0.3)))
            text_center(cr, "COMBUSTÍVEL BATIZADO!", 0, 40, 58, hexc('#ffd166', ease((t - b) / 0.3)))
            cr.restore()
        mood = 'feliz' if t < kw(0, 'O radiador') else ('marra' if t < kw(0, 'batizado') else 'bravo')
        injector(cr, st, mood, t, m)
        diagram(cr, st, t)
        meters(cr, st, t)
        if t > kw(0, 'A primeira'): banner(cr, "SEM MIM, O MOTOR NEM PEGA", '#ff5d7a', '#ffffff', t - kw(0, 'A primeira'), 50)
        return
    hl = sc.get('hl')
    if k == 's1':
        mood = 'calmo' if t < kw(1, 'milésimos') else 'feliz'
        if t < kw(1, 'bomba') + 0.2: hl = None
    elif k == 's2':
        mood = 'calmo' if t < kw(2, 'calcula') else 'marra'
        if kw(2, 'Ela lê') <= t < kw(2, 'calcula'): hl = 'sens'
    elif k == 's3':
        mood = 'feliz'
        if t >= kw(3, 'Mistura pobre') - 0.3: mood = 'aperto' if t < kw(3, 'Eu abro') else 'feliz'
        if t >= kw(3, 'Mistura rica') - 0.3: mood = 'susto' if t < kw(3, 'Eu fecho') else 'marra'
    elif k == 's4':
        mood = 'calmo' if t < kw(4, 'sujeira') else ('susto' if t < kw(4, 'torto') else ('tonto' if t < kw(4, 'engasga') else 'bravo'))
        if t >= kw(4, 'engasga'): hl = 'motor'
    else:
        mood = 'calmo' if t < kw(5, 'a luz') else ('susto' if t < kw(5, 'Ela não') else 'bravo')
    injector(cr, st, mood, t, m)
    diagram(cr, st, t, hl=hl)
    meters(cr, st, t)
    TY = 1000
    if k == 's1':
        if t > kw(1, 'pressão'): tag(cr, "combustível sob pressão ↓", '#ffe9a8', 70, 640, ease((t - kw(1, 'pressão')) / 0.3), 32)
        if t > kw(1, 'milésimos'): tag(cr, "abre por milésimos de segundo", '#ffd166', 90, TY, ease((t - kw(1, 'milésimos')) / 0.3), 34)
    if k == 's2':
        if t > kw(2, 'calcula'): tag(cr, "acelerou: mais ar → mais combustível", '#b9a8ff', 70, TY, ease((t - kw(2, 'calcula')) / 0.3), 34)
    if k == 's3':
        if kw(3, 'Mistura pobre') - 0.3 < t < kw(3, 'Mistura rica') - 0.3:
            tag(cr, "POBRE: sobrou oxigênio → abro mais", '#ff8a5a', 80, TY, ease((t - kw(3, 'Mistura pobre') + 0.3) / 0.3), 34)
        elif t >= kw(3, 'Mistura rica') - 0.3:
            tag(cr, "RICA: faltou oxigênio → fecho antes", '#c9c4d8', 80, TY, ease((t - kw(3, 'Mistura rica') + 0.3) / 0.3), 34)
    if k == 's4':
        if kw(4, 'sujeira') < t < kw(4, 'torto'): tag(cr, "sujeira e verniz na ponta", '#ff8a5a', 600, 900, ease((t - kw(4, 'sujeira')) / 0.3), 32)
        elif kw(4, 'torto') <= t < kw(4, 'engasga'): tag(cr, "JATO TORTO + PINGANDO", '#ff8a5a', 610, 900, ease((t - kw(4, 'torto')) / 0.3), 32)
        elif t >= kw(4, 'engasga'): tag(cr, "FALHA NA LENTA!", '#ff5d7a', 640, 900, 0.75 + 0.25 * math.sin(t * 10), 36)
    # faixa de baixo
    if k == 's5':
        if t < kw(5, 'troca'): banner(cr, "POSTO DE CONFIANÇA", '#7CF5C4', '#0e2a22', t - 0.3, 56)
        elif t < kw(5, 'E se a luz'): banner(cr, "FILTRO NO PRAZO", '#ffd166', '#1d1a2e', t - kw(5, 'troca'), 56)
        else: banner(cr, "LUZ ACESA? SCANNER!", '#ffb020', '#1d1a2e', t - kw(5, 'E se a luz'), 56)
        if t > kw(5, 'a luz'): tag(cr, "luz da injeção ↑", '#ffb020', 800, 1210, ease((t - kw(5, 'a luz')) / 0.3), 30)
    else:
        stage(cr, sc['n'], sc['name'], sc['col'], t)
    bubble(cr, "BICO INJETOR", sc['txt'], CX, 405, 900, *INJ, t - 0.5, tailx=-60)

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
        for j, (si, tt) in enumerate([(0, 1.5), (0, 8.0), (1, 2.0), (1, 6.0), (2, 4.5), (2, 9.0), (3, 5.0), (3, 6.8), (3, 8.8),
                                      (4, 4.0), (4, 7.5), (5, 3.0), (5, 9.5), (6, 2.5)]):
            render_scene(SCENES[si], f'{WORK}/still{j:02d}.png', only_t=tt)
    elif sys.argv[1] == 'scene':
        sc = SCENES[int(sys.argv[2])]; render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
    else:
        json.dump(D, open(f'{WORK}/D.json', 'w'))
        with open(f'{WORK}/list.txt', 'w') as f:
            for sc in SCENES:
                f.write(f"file 'scene{sc['i']}.mp4'\n")
