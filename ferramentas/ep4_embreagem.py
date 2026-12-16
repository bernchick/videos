"""Seu carro, se ele falasse - Ep. 4: a embreagem.
Uso: python3 ep4_embreagem.py stills|render|scene N WORKDIR  (WORKDIR com v0..v6.wav da narração)"""
import cairocffi as cairo, math, subprocess, sys, os, json
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg)

CX = W / 2
WORK = sys.argv[-1] if len(sys.argv) > 2 else '/home/claude/embreagem'
EMB = (hexc('#ffffff'), hexc('#1d1a2e'), hexc('#ff8a3d'))
DX, DY, DR = CX - 60, 830, 165      # disco de frente (personagem)
GY = 1340                            # eixo do corte lateral
WM = 7.0                             # giro do motor (rad/s)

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
    txt = "SEU CARRO, SE ELE FALASSE  •  EP. 4"
    e = cr.text_extents(txt)
    bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

# ---------- rosto com boca sincronizada (mesmo do Ep. 3) ----------
def face(cr, cx, cy, mood, t, mouth, s=1.3):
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
        elif mood == 'aperto':
            cr.move_to(sg * ex - 12, ey - 8); cr.line_to(sg * ex + 10 * sg * -1 + 2 * sg, ey); cr.line_to(sg * ex - 12, ey + 8); cr.stroke()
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
    elif mood in ('susto', 'aperto'):
        cr.set_source_rgba(*ink); cr.arc(0, my, 10, 0, 2 * PI); cr.fill()
    elif mood == 'bravo':
        cr.set_source_rgba(*ink); cr.new_sub_path(); cr.arc(0, my + 14, 20, 1.2 * PI, 1.8 * PI); cr.stroke()
    else:
        cr.set_source_rgba(*ink); cr.new_sub_path(); cr.arc(0, my - 14, 22, 0.2 * PI, 0.8 * PI); cr.stroke()
    cr.restore()

def mix(c1, c2, u):
    a, b = hexc(c1), hexc(c2)
    return tuple(a[i] * (1 - u) + b[i] * u for i in range(3)) + (1,)

# ---------- o disco de frente (personagem) ----------
def disc_front(cr, ang, mood, t, mouth, heat=0.0, squash=0.0, x=DX, y=DY, r=DR):
    cr.save(); cr.translate(x, y); cr.scale(1 + 0.12 * squash, 1 - 0.12 * squash)
    if heat > 0.05:
        cr.set_source_rgba(1, 0.3, 0.1, 0.35 * heat); cr.arc(0, 0, r + 30 + 6 * math.sin(t * 9), 0, 2 * PI); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.35); cr.arc(8, 14, r, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*mix('#ff8a3d', '#e8341c', heat)); cr.arc(0, 0, r, 0, 2 * PI); cr.fill()   # lona de atrito
    cr.set_source_rgba(*mix('#c9561f', '#8a1a0c', heat)); cr.set_line_width(4)
    for k in range(18):   # rasgos da lona, giram com o disco
        b = ang + k * 2 * PI / 18
        cr.move_to(r * 0.68 * math.cos(b), r * 0.68 * math.sin(b)); cr.line_to(r * math.cos(b), r * math.sin(b)); cr.stroke()
    for k in range(12):   # rebites
        b = ang + (k + 0.5) * 2 * PI / 12
        cr.set_source_rgba(*hexc('#e9e6f2')); cr.arc(r * 0.84 * math.cos(b), r * 0.84 * math.sin(b), 5, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#c9c4d8')); cr.arc(0, 0, r * 0.66, 0, 2 * PI); cr.fill()   # chapa
    for k in range(4):   # molas amortecedoras
        b = ang + k * PI / 2 + PI / 4
        cr.save(); cr.rotate(b); cr.translate(r * 0.5, 0)
        cr.set_source_rgba(*hexc('#8e88a6')); rrect(cr, -12, -26, 24, 52, 10); cr.fill()
        cr.set_source_rgba(*hexc('#e9e6f2')); cr.set_line_width(3)
        for j in range(4):
            cr.move_to(-10, -20 + j * 13); cr.line_to(10, -14 + j * 13); cr.stroke()
        cr.restore()
    face(cr, 0, 0, mood, t, mouth)
    cr.restore()

# ---------- corte lateral do conjunto ----------
def stripes(cr, x, w, R, ang, col, n=10):
    for k in range(n):
        phi = ang + k * 2 * PI / n
        if math.cos(phi) <= 0: continue
        y = GY + R * math.sin(phi)
        cr.set_source_rgba(*hexc(col, 0.25 + 0.5 * math.cos(phi))); cr.set_line_width(4)
        cr.move_to(x + 3, y); cr.line_to(x + w - 3, y); cr.stroke()

def assembly(cr, st, t, heat=0.0, wear=0.0, show_force=0.0, labs=1.0):
    p = st['p']; am, ad = st['am'], st['ad']
    cr.save(); cr.translate(CX, GY); cr.scale(0.88, 0.88); cr.translate(-CX, -GY)
    gap = 34 * min(1, p * 1.3)                    # folga criada pelo pedal
    xf = 250; wf = 56                             # volante
    xd = xf + wf + 4 + gap * 0.35                 # disco
    xp = xd + 30 + gap                            # platô
    xb = 560 - 70 * p                             # rolamento
    # virabrequim
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, 100, GY - 18, xf - 90, 36, 10); cr.fill()
    font(cr, 26); cr.set_source_rgba(*hexc('#ffd166', 0.85 * labs)); cr.move_to(100, GY - 40); cr.show_text("motor")
    # eixo do câmbio
    cr.set_source_rgba(*hexc('#6ec6ff')); rrect(cr, xd + 10, GY - 14, 800 - xd, 28, 10); cr.fill()
    stripes(cr, 640, 140, 14, ad, '#1a1630', 6)
    cr.set_source_rgba(*hexc('#3d6fb0')); rrect(cr, 800, GY - 130, 170, 260, 30); cr.fill()
    font(cr, 30); cr.set_source_rgba(*hexc('#ffffff')); cr.move_to(828, GY + 10); cr.show_text("câmbio")
    # volante
    cr.set_source_rgba(*hexc('#e0b84f')); rrect(cr, xf, GY - 230, wf, 460, 14); cr.fill()
    stripes(cr, xf, wf, 230, am, '#7a5a10', 14)
    # tampa do platô, presa no volante (gira com o motor)
    cr.set_source_rgba(*hexc('#8e88a6')); cr.set_line_width(14); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for sg in (-1, 1):
        cr.move_to(xf + wf, GY + sg * 222); cr.line_to(470, GY + sg * 222); cr.line_to(470, GY + sg * 140); cr.stroke()
    # disco (lona + chapa + cubo)
    lc = mix('#ff8a3d', '#e8341c', heat)
    cr.set_source_rgba(*hexc('#c9c4d8')); cr.rectangle(xd + 6, GY - 200, 8, 400); cr.fill()
    for sg in (-1, 1):
        cr.set_source_rgba(*lc); cr.rectangle(xd - 4, GY + sg * 130 - (70 if sg > 0 else 0), 28, 70); cr.fill()
    cr.set_source_rgba(*hexc('#c9c4d8')); rrect(cr, xd - 6, GY - 44, 44, 88, 10); cr.fill()
    stripes(cr, xd - 4, 28, 200, ad, '#5a2a10', 12)
    # platô (placa de pressão)
    cr.set_source_rgba(*hexc('#b3adc6')); rrect(cr, xp, GY - 200, 36, 400, 10); cr.fill()
    stripes(cr, xp, 36, 200, am, '#4a4560', 12)
    # mola diafragma: apoio na tampa, ponta no rolamento
    tip = xb
    cr.set_source_rgba(*hexc('#7CF5C4')); cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for sg in (-1, 1):
        cr.move_to(xp + 36, GY + sg * 175); cr.line_to(462, GY + sg * 140); cr.line_to(tip, GY + sg * 48); cr.stroke()
    # rolamento
    cr.set_source_rgba(*hexc('#ff5d7a')); rrect(cr, xb, GY - 46, 40, 92, 12); cr.fill()
    cr.set_source_rgba(*hexc('#1a1630', 0.5)); cr.arc(xb + 20, GY - 30, 7, 0, 2 * PI); cr.fill(); cr.arc(xb + 20, GY + 30, 7, 0, 2 * PI); cr.fill()
    # garfo
    cr.set_source_rgba(*hexc('#c9c4d8')); cr.set_line_width(12)
    pvx, pvy = 600, GY - 120
    cr.move_to(xb + 30, GY - 46); cr.line_to(pvx, pvy); cr.line_to(pvx + 40 + 30 * p, pvy - 110); cr.stroke()
    cr.set_source_rgba(*hexc('#1a1630')); cr.arc(pvx, pvy, 8, 0, 2 * PI); cr.fill()
    # cabo até o pedal
    cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(4); cr.set_dash([10, 8])
    ex_, ey_ = cr.device_to_user(PED[0] - 20, PED[1] + 200)
    cr.move_to(pvx + 40 + 30 * p, pvy - 110); cr.curve_to(pvx + 120, pvy - 200, ex_, ey_ + 150, ex_, ey_); cr.stroke(); cr.set_dash([])
    if wear > 0.05:   # faísca de desgaste no rolamento
        for j in range(7):
            ang = j * 0.9 + t * 25; ln = 18 + 16 * ((j * 7) % 5) / 5
            cr.set_source_rgba(*hexc('#ffd166', wear)); cr.set_line_width(4)
            cr.move_to(tip, GY - 48); cr.line_to(tip + ln * math.cos(ang), GY - 48 + ln * math.sin(ang)); cr.stroke()
    if show_force > 0:   # setas da força da mola
        for sg in (-1, 1):
            yy = GY + sg * 95; x0 = xp + 110
            cr.set_source_rgba(*hexc('#ff5d7a', show_force)); cr.set_line_width(10)
            cr.move_to(x0, yy); cr.line_to(xp + 50, yy); cr.stroke()
            cr.move_to(xp + 46, yy); cr.line_to(xp + 70, yy - 16); cr.line_to(xp + 70, yy + 16); cr.close_path(); cr.fill()
    # rótulos
    font(cr, 32)
    for txt, x, y, col in (("volante", xf - 30, GY + 270, '#e0b84f'), ("disco (eu)", xd - 30, GY - 250, '#ff8a3d'),
                           ("platô", xp + 10, GY + 270, '#b3adc6'), ("mola", 520, GY - 250, '#7CF5C4'),
                           ("rolamento", 540, GY + 110, '#ff5d7a')):
        cr.set_source_rgba(*hexc(col, labs)); cr.move_to(x, y); cr.show_text(txt)
    cr.restore()
    return xd

# ---------- pedal ----------
PED = (880, 640)
def pedal(cr, p, foot=0.0, stomp=0.0):
    x, y = PED
    a = 0.25 + 0.55 * p                   # ângulo do braço
    L = 290
    px, py = x + L * math.sin(-a) * -1 * 0.25, y + L * math.cos(a)
    px = x - L * math.sin(a) * 0.35; py = y + L * math.cos(a * 0.6)
    cr.set_source_rgba(*hexc('#3a3550')); cr.set_line_width(20); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x, y); cr.line_to(px, py); cr.stroke()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.arc(x, y, 16, 0, 2 * PI); cr.fill()
    cr.save(); cr.translate(px, py); cr.rotate(-0.3 + 0.4 * p)
    cr.set_source_rgba(*hexc('#5b5577')); rrect(cr, -70, -22, 140, 44, 14); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', 0.5)); cr.set_line_width(4)
    for k in range(4):
        cr.move_to(-50 + k * 33, -12); cr.line_to(-50 + k * 33, 12); cr.stroke()
    if foot > 0:   # pé (sapato)
        cr.translate(0, -30 - 220 * (1 - foot))
        cr.set_source_rgba(*hexc('#f4f2fa')); rrect(cr, -80, -48, 170, 56, 26); cr.fill()
        rrect(cr, 30, -150, 60, 120, 24); cr.fill()
        cr.set_source_rgba(*hexc('#1d1a2e', 0.35)); cr.rectangle(-80, -2, 170, 10); cr.fill()
    cr.restore()
    font(cr, 26); cr.set_source_rgba(1, 1, 1, 0.7); cr.move_to(x - 60, py + 70); cr.show_text("pedal")

# ---------- estado mecânico por cena ----------
def ped_hook(t):   # pisões repetidos
    v = 0.0
    for t0 in (1.6, 2.6, 3.6, 5.2):
        u = t - t0
        if 0 < u < 0.8: v = max(v, math.sin(PI * u / 0.8))
    return v

def ped(kind, t):
    if kind == 'hook': return ped_hook(t)
    if kind == 's1': return 0.0
    if kind == 's2': return ease((t - 1.4) / 0.7)
    if kind == 's3': return 1 - max(0, min(1, (t - 1.2) / 5.5)) if t > 1.2 else 1.0
    if kind == 's4': return 0.55 if t > 0.6 else 0.55 * t / 0.6
    if kind == 'pe': return 0.12 * ease((t - 1.2) / 0.5)
    return 0.0

def engage(p):     # força de aperto: 1 = colado, 0 = solto
    return max(0.0, min(1.0, (0.7 - p) / 0.5))

def simulate(kind, t):
    """Integra os giros: motor (am) e disco (ad), mais calor da patinação."""
    dt = 1 / 120; n = int(t / dt)
    am = ad = 0.0; wd = WM if kind not in ('s3',) else 0.0; heat = 0.0
    load = {'s2': 2.5, 's3': 1.0, 's4': 1.0}.get(kind, 0.0)
    wm = WM
    for k in range(n):
        tt = k * dt; p = ped(kind, tt); e = engage(p)
        if kind == 's4': wm = WM * 1.25
        if kind == 's4':
            target = WM * 0.25    # subida segura o carro: disco não acompanha
            wd += (6 * e * (wm - wd) - 6 * (wd - target) * 0.9) * dt
        else:
            wd += (14 * e * e * (wm - wd) - load * (1 - e) * wd) * dt
            if kind == 's3' and e < 0.98: wd = min(wd, wm)
        slip = e * abs(wm - wd) / WM
        heat += (2.0 * slip if kind == 's4' else 0.15 * slip) * dt - 0.02 * heat * dt
        am += wm * dt; ad += wd * dt
    p = ped(kind, t)
    return dict(p=p, e=engage(p), am=am, ad=ad, wm=wm, wd=wd, heat=min(1, heat))

def rpm_meter(cr, st, a=1.0):
    font(cr, 28)
    for k, (lab, v, col) in enumerate((("MOTOR", st['wm'] / (WM * 1.3), '#ffd166'), ("EU (DISCO)", st['wd'] / (WM * 1.3), '#ff8a3d'))):
        y = 1018 + k * 44
        cr.set_source_rgba(*hexc(col, a)); cr.move_to(100, y + 24); cr.show_text(lab)
        cr.set_source_rgba(1, 1, 1, 0.12 * a); rrect(cr, 290, y, 420, 30, 15); cr.fill()
        cr.set_source_rgba(*hexc(col, a)); rrect(cr, 290, y, max(30, 420 * max(0, min(1, v))), 30, 15); cr.fill()

def stage(cr, n, name, col, t):
    a = ease(t / 0.3)
    font(cr, 64)
    txt = f"{n}/4  {name}" if n else name
    e = cr.text_extents(txt)
    bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1620, bw, 100, 50); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1693); cr.show_text(txt)

def banner(cr, txt, col, fg, t, size=54):
    a = ease(t / 0.3)
    font(cr, size); e = cr.text_extents(txt); bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1620, bw, 100, 50); cr.fill()
    text_center(cr, txt, CX, 1690, size, hexc(fg, a))

def smoke(cr, t, heat, x=DX, y=DY - DR):
    for j in range(9):
        ph = (t * 0.6 + j / 9) % 1
        xx = x + math.sin(j * 2.1 + t * 1.5) * 50 * ph + (j - 4) * 22
        yy = y - 250 * ph
        cr.set_source_rgba(0.75, 0.72, 0.8, 0.45 * heat * (1 - ph)); cr.arc(xx, yy, 18 + 40 * ph, 0, 2 * PI); cr.fill()

SCENES = [
    dict(kind='hook'),
    dict(n=1, name='O DISCO', col='#ff8a3d', kind='s1',
         txt="A mola me aperta no volante: giro junto com o motor."),
    dict(n=2, name='O PEDAL', col='#ff5d7a', kind='s2',
         txt="Pisou: o rolamento empurra a mola e o platô me solta."),
    dict(n=3, name='O PONTO', col='#7CF5C4', kind='s3',
         txt="Soltando devagar, eu patino até girar junto."),
    dict(n=4, name='MEIO PEDAL', col='#ffd166', kind='s4',
         txt="Segurar o carro no meio pedal me esquenta e me gasta."),
    dict(kind='pe'),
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
        text_center(cr, "O FREIO", 0, 70, 120, hexc('#ffd166'))
        text_center(cr, "(cansado de você frear em cima da hora)", 0, 160, 42, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 1000, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 1072, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta qual peça", CX, 1260, 56, (1, 1, 1, a2))
        text_center(cr, "você quer ver depois", CX, 1330, 56, (1, 1, 1, a2))
        disc_front(cr, t * 2, 'feliz', t, m, x=CX, y=1580, r=110)
        return
    st = simulate(k, t)
    if k == 'hook':
        bg(cr); header(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 360); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "O câmbio me chamou", 0, -40, 62, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "de coitada.", 0, 46, 74, (1, 1, 1, 1))
        cr.restore()
        ts = 2.6
        if t > ts:
            s2 = ease_out_back((t - ts) / 0.45)
            cr.save(); cr.translate(CX, 540); cr.scale(max(s2, .001), max(s2, .001))
            text_center(cr, "E COM RAZÃO.", 0, 0, 76, hexc('#ffd166', ease((t - ts) / 0.3)))
            cr.restore()
        p = st['p']
        mood = 'aperto' if p > 0.4 else ('bravo' if 1.5 < t < 6 else 'calmo')
        disc_front(cr, st['ad'], mood, t, m, squash=p)
        pedal(cr, p, foot=1.0 if 1.2 < t < 6.2 else ease((t - 0.9) / 0.3) if t < 6.2 else 1 - ease((t - 6.2) / 0.3))
        assembly(cr, st, t)
        rpm_meter(cr, st)
        if p > 0.5:
            font(cr, 56); cr.set_source_rgba(*hexc('#ff5d7a')); cr.move_to(DX + 120, DY - 150); cr.show_text("AI!")
        if t > 6.0:
            banner(cr, "SEM MIM, NÃO SAI DO LUGAR", '#ff8a3d', '#1d1a2e', t - 6.0, 50)
        return
    if k in ('s1', 's2', 's3', 's4'):
        bg(cr, 0.3 * st['heat'] if k == 's4' else 0); header(cr)
        p = st['p']; e = st['e']
        slip = e > 0.05 and abs(st['wm'] - st['wd']) > 0.4 and k in ('s3', 's4')
        heat = st['heat'] if k == 's4' else 0.0
        if k == 's4': mood = 'tonto' if heat > 0.6 else 'susto'
        elif k == 's2': mood = 'feliz' if p > 0.9 else 'calmo'
        elif k == 's3': mood = 'aperto' if slip else ('marra' if t > 6 else 'calmo')
        else: mood = 'marra'
        disc_front(cr, st['ad'], mood, t, m, heat=heat)
        if k == 's4' and heat > 0.3: smoke(cr, t, min(1, (heat - 0.3) * 2))
        pedal(cr, p, foot=1.0 if k != 's1' else 0.0)
        assembly(cr, st, t, heat=heat, show_force=ease((t - 1.0) / 0.4) if k == 's1' else 0)
        rpm_meter(cr, st)
        if slip:
            font(cr, 38); cr.set_source_rgba(*hexc('#ffd166', 0.6 + 0.4 * math.sin(t * 12)))
            cr.move_to(750, 1050); cr.show_text("PATINANDO")
        if k == 's3' and t > 6.9:
            font(cr, 38); cr.set_source_rgba(*hexc('#7CF5C4')); cr.move_to(750, 1050); cr.show_text("COLOU!")
        if k == 's2' and p > 0.9:
            font(cr, 38); cr.set_source_rgba(*hexc('#7CF5C4')); cr.move_to(750, 1050); cr.show_text("LIVRE!")
        if k == 's4' and t > 5.4:
            banner(cr, "CHEIRO DE QUEIMADO = EU", '#ff5d7a', '#ffffff', t - 5.4, 52)
        else:
            stage(cr, sc['n'], sc['name'], sc['col'], t)
        bubble(cr, "EMBREAGEM", sc['txt'], CX, 420, 900, *EMB, t - 0.5, tailx=-60)
        return
    if k == 'pe':
        bg(cr, 0.2); header(cr)
        p = st['p']; wear = ease((t - 1.8) / 0.5) * (0.6 + 0.4 * math.sin(t * 20))
        disc_front(cr, st['ad'], 'bravo' if t > 1.6 else 'calmo', t, m)
        pedal(cr, p, foot=ease((t - 0.5) / 0.7))
        assembly(cr, st, t, wear=wear)
        rpm_meter(cr, st)
        a = ease((t - 2.0) / 0.3)
        font(cr, 30); cr.set_source_rgba(*hexc('#ffd166', a)); cr.move_to(640, GY - 170); cr.show_text("gastando à toa")
        banner(cr, "PEDAL ≠ DESCANSO DE PÉ", '#ffd166', '#1d1a2e', t - 0.3, 52)
        bubble(cr, "EMBREAGEM", "Pé apoiado no pedal já encosta o rolamento. Tira o pé!", CX, 420, 900, *EMB, t - 0.5, tailx=-60)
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
        for j, (si, tt) in enumerate([(0, 2.0), (0, 7.0), (1, 3.0), (2, 1.0), (2, 4.0), (3, 4.0), (3, 8.5), (4, 3.0), (4, 7.5), (5, 3.0), (6, 2.5)]):
            render_scene(SCENES[si], f'{WORK}/still{j}.png', only_t=tt)
    elif sys.argv[1] == 'scene':
        sc = SCENES[int(sys.argv[2])]; render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
    else:
        json.dump(D, open(f'{WORK}/D.json', 'w'))
        with open(f'{WORK}/list.txt', 'w') as f:
            for sc in SCENES:
                f.write(f"file 'scene{sc['i']}.mp4'\n")
