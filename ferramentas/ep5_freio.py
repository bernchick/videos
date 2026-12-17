"""Seu carro, se ele falasse - Ep. 5: o freio.
Uso: python3 ep5_freio.py stills|render|scene N|sim WORKDIR  (WORKDIR com v0..v6.wav da narração)"""
import cairocffi as cairo, math, subprocess, sys, os, json
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg)
from ep4_embreagem import face

CX = W / 2
WORK = sys.argv[-1] if len(sys.argv) > 2 else '/home/claude/freio'
FRE = (hexc('#ffffff'), hexc('#1d1a2e'), hexc('#ff5d7a'))
DX, DY, DR = CX - 40, 880, 180      # disco de frente (personagem)
WMAX = 8.0                           # giro da roda a 100% (rad/s)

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
    txt = "SEU CARRO, SE ELE FALASSE  •  EP. 5"
    e = cr.text_extents(txt)
    bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

def mix(c1, c2, u):
    u = max(0.0, min(1.0, u))
    a, b = hexc(c1), hexc(c2)
    return tuple(a[i] * (1 - u) + b[i] * u for i in range(3)) + (1,)

def disc_col(heat):
    if heat < 0.5: return mix('#b8b4c8', '#ff8a3d', heat / 0.5)
    return mix('#ff8a3d', '#ff3b1f', (heat - 0.5) / 0.5)

# ---------- simulação: pedal, velocidade, calor ----------
def ped(kind, t):
    if kind == 'hook': return ease((t - 2.7) / 0.15) * (1 - ease((t - 6.2) / 0.4))
    if kind == 's1': return 0.55 * ease((t - 1.4) / 0.8)
    if kind == 's2': return 0.85 * ease((t - 1.0) / 0.4)
    if kind == 's3': return 0.5 * ease(t / 0.5) * (1 - ease((t - 6.6) / 0.4))
    if kind == 's4': return 0.5 * ease((t - 1.0) / 0.4)
    if kind == 'fluido': return 0.3 * ease((t - 5.2) / 1.2)
    return 0.0

V0 = dict(hook=1.0, s1=0.9, s2=1.0, s3=0.7, s4=0.8, fluido=0.65, end=0.5)
H0 = dict(s3=0.15)

def mu(heat):   # atrito da pastilha cai quando superaquece (fading)
    return 1 - 0.8 * max(0.0, (heat - 0.55) / 0.45)

def simulate(kind, t):
    dt = 1 / 120; n = int(t / dt)
    v = V0.get(kind, 0.6); heat = H0.get(kind, 0.0); ang = 0.0
    K = {'hook': 0.75, 's1': 0.16, 's2': 0.12, 's3': 0.35, 's4': 0.06, 'fluido': 0.12}.get(kind, 0.0)
    C = {'hook': 1.5, 's1': 0.12, 's2': 0.24, 's3': 1.0, 's4': 0.15, 'fluido': 0.3}.get(kind, 0.0)
    for k in range(n):
        tt = k * dt; p = ped(kind, tt); m = mu(heat)
        acc = -K * p * m * (1 if v > 0 else 0)
        cool = 0.05
        if kind == 's3':
            acc += 0.12                                   # ladeira empurra
            if tt > 6.6: acc += -0.9 * (v - 0.62); cool = 0.25   # marcha baixa: motor segura
        heat += (C * p * m * v - cool * heat) * dt
        v = max(0.0, min(1.0, v + acc * dt)); ang += v * WMAX * dt
    p = ped(kind, t)
    return dict(p=p, v=v, heat=max(0, min(1, heat)), ang=ang, mu=mu(heat))

# ---------- o disco de frente (personagem) ----------
def disc_front(cr, ang, mood, t, mouth, heat=0.0, p=0.0, groove=0.0, x=DX, y=DY, r=DR, caliper=True):
    cr.save(); cr.translate(x, y)
    if heat > 0.05:
        cr.set_source_rgba(1, 0.35, 0.1, 0.4 * heat); cr.arc(0, 0, r + 26 + 8 * math.sin(t * 9), 0, 2 * PI); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.35); cr.arc(8, 14, r, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*disc_col(heat)); cr.arc(0, 0, r, 0, 2 * PI); cr.fill()
    if groove > 0:   # riscos do ferro raspando
        cr.set_source_rgba(*hexc('#4a4560', 0.8 * groove)); cr.set_line_width(3)
        for rr in (0.7, 0.76, 0.81, 0.88, 0.93):
            cr.arc(0, 0, r * rr, 0, 2 * PI); cr.stroke()
    cr.set_source_rgba(*hexc('#1d1a2e', 0.75))
    for ring, nh in ((0.7, 12), (0.8, 14), (0.9, 16)):   # furos que giram com o disco
        for k in range(nh):
            b = ang + k * 2 * PI / nh + ring * 3
            cr.arc(r * ring * math.cos(b), r * ring * math.sin(b), 5.5, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#8e88a6')); cr.arc(0, 0, r * 0.6, 0, 2 * PI); cr.fill()   # chapéu / cubo
    cr.set_source_rgba(*hexc('#a9a3c0')); cr.arc(0, 0, r * 0.57, 0, 2 * PI); cr.fill()
    for k in range(5):   # parafusos da roda
        b = ang + k * 2 * PI / 5
        cr.set_source_rgba(*hexc('#4a4560')); cr.arc(r * 0.5 * math.cos(b), r * 0.5 * math.sin(b), 8, 0, 2 * PI); cr.fill()
    face(cr, 0, 6, mood, t, mouth, s=1.25)
    if caliper:   # pinça abraçando a borda (não gira)
        cr.save(); cr.rotate(-0.62); cr.translate(r - 14, 0)
        sq = 1 - 0.1 * p
        cr.scale(sq, 1)
        cr.set_source_rgba(0, 0, 0, 0.3); rrect(cr, -48, -78, 110, 168, 30); cr.fill()
        cr.set_source_rgba(*hexc('#ff5d7a')); rrect(cr, -54, -86, 110, 168, 30); cr.fill()
        cr.set_source_rgba(*hexc('#c43a58')); rrect(cr, -36, -60, 22, 116, 10); cr.fill()
        font(cr, 22); cr.set_source_rgba(1, 1, 1, 0.9); cr.move_to(-18, 6); cr.show_text("")
        if p > 0.2:   # linhas de pressão
            cr.set_source_rgba(1, 1, 1, 0.6 * p); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            for j in (-1, 0, 1):
                cr.move_to(70, j * 40); cr.line_to(92 + 8 * math.sin(t * 20 + j), j * 46); cr.stroke()
        cr.restore()
    cr.restore()

def sparks(cr, x, y, t, a, spread=1.0, n=10):
    if a <= 0.02: return
    cr.set_line_width(4); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(n):
        ph = (t * 3 + j * 0.37) % 1
        ang = -0.4 + spread * ((j * 0.618) % 1) * 1.6
        ln = 30 + 70 * ph
        cr.set_source_rgba(*hexc('#ffd166', a * (1 - ph)))
        x0 = x + math.cos(ang) * ln * 0.6; y0 = y + math.sin(ang) * ln * 0.6 + 120 * ph * ph
        cr.move_to(x0, y0); cr.line_to(x0 + math.cos(ang) * 20, y0 + math.sin(ang) * 20 + 10); cr.stroke()

def smoke(cr, t, a, x=DX, y=DY - DR):
    for j in range(9):
        ph = (t * 0.6 + j / 9) % 1
        xx = x + math.sin(j * 2.1 + t * 1.5) * 50 * ph + (j - 4) * 24
        yy = y - 220 * ph
        cr.set_source_rgba(0.75, 0.72, 0.8, 0.45 * a * (1 - ph)); cr.arc(xx, yy, 18 + 40 * ph, 0, 2 * PI); cr.fill()

# ---------- corte do sistema hidráulico ----------
GY = 1440
def hydraulic(cr, st, t, wear=0.0, squeal=0.0, show_force=0.0, drops=0.0, labs=1.0):
    p = st['p']; heat = st['heat']
    cr.save(); cr.translate(CX, GY); cr.scale(0.92, 0.92); cr.translate(-CX, -GY)
    ly = GY - 90                                     # altura da linha de fluido
    FL = '#6ec6ff'
    # pedal: pivô em cima, sapata embaixo
    pvx, pvy = 120, GY - 190
    a = 0.15 + 0.45 * p
    px, py = pvx + 250 * math.sin(a), pvy + 250 * math.cos(a)
    cr.set_source_rgba(*hexc('#5b5577')); cr.set_line_width(18); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(pvx, pvy); cr.line_to(px, py); cr.stroke()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.arc(pvx, pvy, 12, 0, 2 * PI); cr.fill()
    cr.save(); cr.translate(px, py); cr.rotate(-a)
    cr.set_source_rgba(*hexc('#8e88a6')); rrect(cr, -16, -50, 32, 100, 12); cr.fill(); cr.restore()
    # haste até o cilindro mestre
    hx, hy = pvx + 100 * math.sin(a), pvy + 100 * math.cos(a)
    mx0, mx1 = 300, 470
    pist = mx0 + 18 + 70 * p
    cr.set_source_rgba(*hexc('#c9c4d8')); cr.set_line_width(8)
    cr.move_to(hx, hy); cr.line_to(pist, ly); cr.stroke()
    # cilindro mestre + reservatório
    cr.set_source_rgba(*hexc('#3a3550')); rrect(cr, mx0, ly - 34, mx1 - mx0, 68, 12); cr.fill()
    cr.set_source_rgba(*hexc(FL)); cr.rectangle(pist + 16, ly - 20, mx1 - pist - 16, 40); cr.fill()
    cr.set_source_rgba(*hexc('#e9e6f2')); rrect(cr, pist, ly - 22, 16, 44, 5); cr.fill()
    rx0 = 360
    cr.set_source_rgba(*hexc('#e9e6f2', 0.5)); rrect(cr, rx0, ly - 120, 90, 80, 12); cr.fill()
    lvl = 0.6
    cr.set_source_rgba(*hexc(FL, 0.9)); cr.rectangle(rx0 + 6, ly - 46 - 64 * lvl, 78, 64 * lvl); cr.fill()
    cr.set_source_rgba(*hexc('#3a3550')); cr.rectangle(rx0 + 35, ly - 42, 20, 10); cr.fill()
    if drops > 0:   # umidade do ar entrando no fluido
        for j in range(5):
            ph = (t * 0.7 + j / 5) % 1
            xx = rx0 + 10 + j * 17; yy = ly - 260 + 140 * ph
            cr.set_source_rgba(*hexc('#ffffff', drops * (1 - ph * 0.5)))
            cr.move_to(xx, yy - 14); cr.curve_to(xx + 9, yy, xx + 9, yy + 8, xx, yy + 8)
            cr.curve_to(xx - 9, yy + 8, xx - 9, yy, xx, yy - 14); cr.fill()
    # cano de freio
    cx0, cx1 = mx1, 760
    cr.set_source_rgba(*hexc('#3a3550')); rrect(cr, cx0, ly - 15, cx1 - cx0 + 20, 30, 10); cr.fill()
    cr.set_source_rgba(*hexc(FL)); cr.rectangle(cx0, ly - 8, cx1 - cx0 + 20, 16); cr.fill()
    # pulsos de pressão andando no fluido
    if p > 0.05:
        for j in range(6):
            ph = (t * 1.6 + j / 6) % 1
            xx = cx0 + (cx1 - cx0) * ph
            cr.set_source_rgba(1, 1, 1, 0.8 * min(1, p * 2) * math.sin(PI * ph)); cr.arc(xx, ly, 6, 0, 2 * PI); cr.fill()
    # disco de lado (vertical) com faixas girando
    dx, dw, dt_, db = 880, 34, GY - 220, GY + 150
    cr.set_source_rgba(*disc_col(heat)); rrect(cr, dx - dw / 2, dt_, dw, db - dt_, 8); cr.fill()
    for k in range(14):
        phi = st['ang'] * 0.9 + k * 2 * PI / 14
        if math.cos(phi) <= 0: continue
        yy = (dt_ + db) / 2 + (db - dt_) / 2 * math.sin(phi)
        cr.set_source_rgba(*hexc('#1d1a2e', 0.15 + 0.4 * math.cos(phi))); cr.set_line_width(4)
        cr.move_to(dx - dw / 2 + 3, yy); cr.line_to(dx + dw / 2 - 3, yy); cr.stroke()
    if heat > 0.05:
        cr.set_source_rgba(1, 0.35, 0.1, 0.35 * heat); rrect(cr, dx - dw / 2 - 14, dt_ - 10, dw + 28, db - dt_ + 20, 18); cr.fill()
    cr.set_source_rgba(*hexc('#8e88a6')); rrect(cr, dx - 60, GY + 20, 120, 56, 14); cr.fill()   # cubo
    # pinça (corte): corpo em U por cima do disco
    gap = 16 * (1 - min(1, p * 2.5))
    pt = 30 - 20 * wear                                   # espessura da pastilha
    cr.set_source_rgba(*hexc('#ff5d7a')); cr.set_line_width(0)
    rrect(cr, 760, ly - 80, 60, 160, 16); cr.fill()      # lado do pistão
    rrect(cr, 940, ly - 80, 50, 160, 16); cr.fill()      # lado de fora
    rrect(cr, 760, ly - 110, 230, 44, 16); cr.fill()     # ponte
    # pistão da pinça (grande)
    pxr = dx - dw / 2 - gap - pt - 16                     # face do pistão
    cr.set_source_rgba(*hexc(FL)); cr.rectangle(780, ly - 50, max(4, pxr - 790), 100); cr.fill()
    cr.set_source_rgba(*hexc('#e9e6f2')); rrect(cr, pxr - 26, ly - 54, 26, 108, 6); cr.fill()
    # pastilhas
    for side in (-1, 1):
        if side < 0: x0 = dx - dw / 2 - gap - pt
        else: x0 = dx + dw / 2 + gap
        cr.set_source_rgba(*hexc('#4a4560')); cr.rectangle(x0 - 6 if side < 0 else x0 + pt, ly - 56, 6, 112); cr.fill()
        cr.set_source_rgba(*mix('#6b5a48', '#ff6a2a', heat)); cr.rectangle(x0, ly - 52, pt, 104); cr.fill()
    if wear > 0.5:   # lingueta de aviso encostando no disco
        tx = dx - dw / 2 - 2
        cr.set_source_rgba(*hexc('#e9e6f2')); cr.set_line_width(4)
        cr.move_to(tx - pt - 6, ly + 56); cr.line_to(tx, ly + 70); cr.stroke()
    if squeal > 0:
        cr.set_source_rgba(*hexc('#ffd166', squeal)); cr.set_line_width(4)
        for j in range(3):
            rr = 20 + j * 22 + 10 * math.sin(t * 30 + j)
            cr.new_sub_path(); cr.arc(dx - 40, ly + 70, rr, 2.2, 3.6); cr.stroke()
        font(cr, 34); cr.set_source_rgba(*hexc('#ffd166', squeal)); cr.move_to(620, ly + 150); cr.show_text("iiiiiiiii")
    if show_force > 0:   # força pequena no pedal, grande no pistão
        cr.set_source_rgba(*hexc('#ffd166', show_force)); cr.set_line_width(6)
        x0 = px - 90; cr.move_to(x0, py); cr.line_to(px - 30, py); cr.stroke()
        cr.move_to(px - 22, py); cr.line_to(px - 40, py - 12); cr.line_to(px - 40, py + 12); cr.close_path(); cr.fill()
        cr.set_line_width(20)
        cr.move_to(pxr - 150, ly + 130); cr.line_to(pxr - 30, ly + 130); cr.stroke()
        cr.move_to(pxr - 4, ly + 130); cr.line_to(pxr - 44, ly + 104); cr.line_to(pxr - 44, ly + 156); cr.close_path(); cr.fill()
        font(cr, 28)
        cr.move_to(px - 120, py + 50); cr.show_text("força")
        cr.move_to(pxr - 250, ly + 200); cr.show_text("força multiplicada")
    # rótulos
    font(cr, 30)
    for txt, x, y, col in (("pedal", 60, GY + 150, '#8e88a6'), ("cilindro mestre", 280, ly + 75, '#e9e6f2'),
                           ("fluido", 560, ly - 30, FL), ("pinça", 800, ly - 125, '#ff5d7a'),
                           ("disco (eu)", 820, db + 38, '#ff8a3d')):
        cr.set_source_rgba(*hexc(col, labs)); cr.move_to(x, y); cr.show_text(txt)
    cr.restore()

def meters(cr, st, a=1.0):
    font(cr, 28)
    temp = int(20 + st['heat'] * 480)
    hc = disc_col(st['heat'])
    rows = (("VELOCIDADE", st['v'], hexc('#7CF5C4', a)), ("TEMPERATURA", st['heat'], hc[:3] + (a,)))
    for k, (lab, v, col) in enumerate(rows):
        y = 1105 + k * 46
        cr.set_source_rgba(*col); cr.move_to(90, y + 24); cr.show_text(lab)
        cr.set_source_rgba(1, 1, 1, 0.12 * a); rrect(cr, 330, y, 420, 30, 15); cr.fill()
        cr.set_source_rgba(*col); rrect(cr, 330, y, max(30, 420 * max(0, min(1, v))), 30, 15); cr.fill()
    cr.set_source_rgba(*hc[:3], a); cr.move_to(770, 1105 + 46 + 25); cr.show_text(f"{temp} °C")

def stage(cr, n, name, col, t):
    a = ease(t / 0.3)
    font(cr, 64)
    txt = f"{n}/4  {name}" if n else name
    e = cr.text_extents(txt)
    bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1640, bw, 100, 50); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1713); cr.show_text(txt)

def banner(cr, txt, col, fg, t, size=54):
    a = ease(t / 0.3)
    font(cr, size); e = cr.text_extents(txt); bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1640, bw, 100, 50); cr.fill()
    text_center(cr, txt, CX, 1710, size, hexc(fg, a))

def tag(cr, txt, col, x, y, a, size=38):
    font(cr, size); cr.set_source_rgba(*hexc(col, a)); cr.move_to(x, y); cr.show_text(txt)

SCENES = [
    dict(kind='hook'),
    dict(n=1, name='O PEDAL', col='#6ec6ff', kind='s1',
         txt="Pisou: o fluido leva a força até a roda, multiplicada."),
    dict(n=2, name='A PASTILHA', col='#ff8a3d', kind='s2',
         txt="A pinça aperta as pastilhas em mim: movimento vira calor."),
    dict(n=3, name='A DESCIDA', col='#ff5d7a', kind='s3',
         txt="Pé no freio a serra toda? Eu superaqueço. Usa marcha baixa!"),
    dict(n=4, name='O CHIADO', col='#ffd166', kind='s4',
         txt="Chiado fino de metal = pastilha no fim. Troca logo!"),
    dict(kind='fluido'),
    dict(kind='end'),
]
for i, sc in enumerate(SCENES): sc['i'] = i; sc['d'] = D[i]

def frame(cr, sc, t):
    k = sc['kind']; i = sc['i']; m = mouth_at(i, t)
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 640); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "O RADIADOR", 0, 70, 120, hexc('#ffd166'))
        text_center(cr, "(fervendo com quem abre a tampa quente)", 0, 160, 40, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 1000, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 1072, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta qual peça", CX, 1260, 56, (1, 1, 1, a2))
        text_center(cr, "você quer ver depois", CX, 1330, 56, (1, 1, 1, a2))
        disc_front(cr, t * 3, 'feliz', t, m, x=CX, y=1580, r=120, caliper=False)
        return
    st = simulate(k, t); p = st['p']; heat = st['heat']
    if k == 'hook':
        bg(cr, 0.3 * heat); header(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 350); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "A embreagem me dedurou:", 0, -40, 58, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "você freia em cima da hora.", 0, 46, 64, (1, 1, 1, 1))
        cr.restore()
        ts = 3.4
        if t > ts:
            s2 = ease_out_back((t - ts) / 0.45)
            cr.save(); cr.translate(CX, 545); cr.scale(max(s2, .001), max(s2, .001))
            text_center(cr, "QUEM PAGA SOU EU.", 0, 0, 72, hexc('#ffd166', ease((t - ts) / 0.3)))
            cr.restore()
        mood = 'calmo' if t < 2.6 else ('susto' if t < 4.6 else 'bravo')
        disc_front(cr, st['ang'], mood, t, m, heat=heat, p=p)
        if p > 0.5 and st['v'] > 0.05:
            sparks(cr, DX + DR * 0.82, DY - DR * 0.55, t, 1.0)
            font(cr, 64); cr.set_source_rgba(*hexc('#ff5d7a')); cr.move_to(DX - 400, DY + 40); cr.show_text("ÍÍÍNC!")
        hydraulic(cr, st, t)
        meters(cr, st)
        if t > 6.3:
            banner(cr, "SEM MIM, O CARRO NÃO PARA", '#ff5d7a', '#ffffff', t - 6.3, 50)
        return
    if k in ('s1', 's2', 's3', 's4'):
        bg(cr, 0.35 * heat); header(cr)
        wear = 1.0 if k == 's4' else 0.0
        if k == 's1': mood = 'aperto' if p > 0.3 else 'calmo'
        elif k == 's2': mood = 'susto' if heat > 0.45 else ('aperto' if p > 0.3 else 'calmo')
        elif k == 's3': mood = 'tonto' if heat > 0.6 and t < 7.2 else ('feliz' if t > 7.6 else 'susto')
        else: mood = 'bravo' if t > 5.2 else ('susto' if p > 0.3 else 'calmo')
        groove = ease((t - 5.2) / 1.5) if k == 's4' else 0.0
        disc_front(cr, st['ang'], mood, t, m, heat=heat, p=p, groove=groove)
        if k == 's3' and heat > 0.55 and t < 7.4: smoke(cr, t, min(1, (heat - 0.55) * 3) * (1 - ease((t - 6.8) / 0.6)))
        squeal = (0.6 + 0.4 * math.sin(t * 25)) * ease((t - 1.3) / 0.3) if k == 's4' else 0.0
        if k == 's4' and t > 5.2:
            sparks(cr, DX + DR * 0.82, DY - DR * 0.55, t, ease((t - 5.2) / 0.3))
        hydraulic(cr, st, t, wear=wear, squeal=squeal, show_force=ease((t - 2.2) / 0.4) if k == 's1' else 0.0)
        meters(cr, st)
        if k == 's2' and heat > 0.6:
            tag(cr, "300 °C+", '#ff5d7a', 780, 1060, 0.7 + 0.3 * math.sin(t * 8), 44)
        if k == 's3':
            if t < 6.6:
                if st['mu'] < 0.8: tag(cr, "FREIO FRACO!", '#ff5d7a', 700, 1060, 0.7 + 0.3 * math.sin(t * 10), 42)
                else: tag(cr, "SERRA ABAIXO ↘", '#ffffff', 700, 1060, 0.85, 38)
            else:
                tag(cr, "MARCHA BAIXA ✓", '#7CF5C4', 700, 1060, ease((t - 6.6) / 0.3), 40)
        if k == 's4' and t > 5.2:
            tag(cr, "FERRO NO DISCO!", '#ff5d7a', 680, 1060, ease((t - 5.2) / 0.3), 40)
        if k == 's3' and t > 8.2:
            banner(cr, "DESCIDA = MARCHA BAIXA", '#7CF5C4', '#0e2a22', t - 8.2, 52)
        elif k == 's4' and t > 7.0:
            banner(cr, "CHIOU? TROCA A PASTILHA", '#ffd166', '#1d1a2e', t - 7.0, 52)
        else:
            stage(cr, sc['n'], sc['name'], sc['col'], t)
        bubble(cr, "FREIO", sc['txt'], CX, 420, 900, *FRE, t - 0.5, tailx=-60)
        return
    if k == 'fluido':
        bg(cr); header(cr)
        disc_front(cr, st['ang'], 'feliz' if t > 5.5 else 'calmo', t, m, heat=heat, p=p)
        hydraulic(cr, st, t, drops=ease((t - 0.6) / 0.4) * (1 - ease((t - 5.0) / 0.4)))
        if t < 5.2:
            tag(cr, "umidade do ar", '#ffffff', 470, 1135, ease((t - 0.8) / 0.4) * (1 - ease((t - 5.0) / 0.3)), 34)
            banner(cr, "FLUIDO: TROCA A CADA ~2 ANOS", '#6ec6ff', '#1d1a2e', t - 0.4, 46)
        else:
            banner(cr, "FREIA ANTES, COM CALMA", '#7CF5C4', '#0e2a22', t - 5.2, 52)
        bubble(cr, "FREIO", "Fluido novo a cada 2 anos. E freia antes, com calma!", CX, 420, 900, *FRE, t - 0.5, tailx=-60)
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
    if sys.argv[1] == 'sim':
        for sc in SCENES[:6]:
            print(sc['kind'], sc['d'], [(round(tt, 1), round(simulate(sc['kind'], tt)['v'], 2), round(simulate(sc['kind'], tt)['heat'], 2)) for tt in np.arange(0, sc['d'], 1.0)])
    elif sys.argv[1] == 'stills':
        for j, (si, tt) in enumerate([(0, 1.5), (0, 3.5), (0, 7.5), (1, 4.0), (2, 7.0), (3, 5.0), (3, 9.0), (4, 3.0), (4, 7.5), (5, 2.5), (5, 7.0), (6, 2.5)]):
            render_scene(SCENES[si], f'{WORK}/still{j}.png', only_t=tt)
    elif sys.argv[1] == 'scene':
        sc = SCENES[int(sys.argv[2])]; render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
    else:
        json.dump(D, open(f'{WORK}/D.json', 'w'))
        with open(f'{WORK}/list.txt', 'w') as f:
            for sc in SCENES:
                f.write(f"file 'scene{sc['i']}.mp4'\n")
