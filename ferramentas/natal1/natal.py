# Especial de Natal: "O carro na viagem de Natal da família" — POV curto, estilo adesivo.
# Uso: python3 natal.py stills|full
import cairocffi as cairo, math, subprocess, sys, os, json
import numpy as np, soundfile as sf

W, H, FPS = 1080, 1920, 30
PI = math.pi
D = os.path.dirname(os.path.abspath(__file__))
FALAS = [l.strip() for l in open(f'{D}/falas.txt', encoding='utf-8') if l.strip()]
LEAD, TAIL = 0.3, 0.5
VD = []
ENV = []
for i in range(len(FALAS)):
    s, r = sf.read(f'{D}/f{i+1}.wav')
    if s.ndim > 1: s = s.mean(axis=1)
    VD.append(len(s) / r)
    hop = r // FPS
    e = np.array([np.sqrt(np.mean(s[j:j+hop] ** 2)) for j in range(0, len(s), hop)])
    e = np.convolve(e, [0.25, 0.5, 0.25], 'same'); e = np.clip(e / (np.percentile(e, 95) + 1e-6), 0, 1)
    ENV.append(e)
DUR = [LEAD + v + TAIL for v in VD] + [2.6]
ST = list(np.cumsum([0] + DUR[:-1]))
TOT = sum(DUR)
json.dump({'DUR': DUR, 'ST': [float(x) for x in ST], 'VD': VD}, open(f'{D}/timing.json', 'w'))

SW = json.load(open(f'{D}/script_words.json', encoding='utf-8'))
def kw(i, w, end=False):
    for (s, a, b) in SW[i]:
        if s.strip('.,!?:').lower() == w.lower(): return ST[i] + LEAD + (b if end else a)
    raise KeyError(w)

def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def back(x):
    x = max(0, min(1, x)); c = 1.9; return max(0.01, 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2)
def hexc(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def rrect(cr, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -PI / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, PI / 2)
    cr.arc(x + r, y + h - r, r, PI / 2, PI); cr.arc(x + r, y + r, r, PI, 3 * PI / 2); cr.close_path()

def speaking(t):
    for i in range(len(FALAS)):
        a = ST[i] + LEAD
        if a <= t < a + VD[i]:
            k = int((t - a) * FPS); return float(ENV[i][min(k, len(ENV[i]) - 1)])
    return 0.0

def scene_of(t):
    for i in range(len(DUR)):
        if t < ST[i] + DUR[i]: return i
    return len(DUR) - 1

# ------------------------------------------------------------ cenário
rng = np.random.default_rng(7)
SNOW = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(50, 130), rng.uniform(3, 9), rng.uniform(0, 6)) for _ in range(140)]
GROUND = 1500
HOUSES = []
x = -40
while x < W + 40:
    w = rng.uniform(120, 200); h = rng.uniform(110, 210); HOUSES.append((x, w, h, rng.integers(0, 3))); x += w + rng.uniform(-10, 30)

def background(cr, t):
    g = cairo.LinearGradient(0, 0, 0, GROUND)
    g.add_color_stop_rgba(0, *hexc('#120d33')); g.add_color_stop_rgba(1, *hexc('#3b2a78'))
    cr.set_source(g); cr.paint()
    for (hx, hw, hh, kind) in HOUSES:   # casinhas ao fundo
        cr.set_source_rgba(*hexc('#1d1650'))
        cr.rectangle(hx, GROUND - hh, hw, hh); cr.fill()
        cr.move_to(hx - 14, GROUND - hh); cr.line_to(hx + hw / 2, GROUND - hh - hw * 0.45); cr.line_to(hx + hw + 14, GROUND - hh); cr.close_path(); cr.fill()
        cr.set_source_rgba(*hexc('#ffd166', 0.85))
        for k in range(2):
            cr.rectangle(hx + hw * (0.2 + 0.4 * k), GROUND - hh * 0.7, hw * 0.2, hh * 0.22); cr.fill()
        # pisca-pisca no beiral
        for k in range(6):
            on = (int(t * 3) + k + kind) % 3 == 0
            col = ['#ff5a5f', '#2ec4b6', '#ffd166'][(k + kind) % 3]
            cr.set_source_rgba(*hexc(col, 1.0 if on else 0.35))
            cr.arc(hx + hw * (k + 0.5) / 6, GROUND - hh + 6, 5, 0, 2 * PI); cr.fill()
    g2 = cairo.LinearGradient(0, GROUND, 0, H)   # chão de neve
    g2.add_color_stop_rgba(0, *hexc('#e9effa')); g2.add_color_stop_rgba(1, *hexc('#b9c6e3'))
    cr.set_source(g2); cr.rectangle(0, GROUND, W, H - GROUND); cr.fill()
    cr.set_source_rgba(*hexc('#ffffff')); cr.rectangle(0, GROUND, W, 8); cr.fill()

def snow(cr, t):
    for (sx, sy, sp, r, ph) in SNOW:
        y = (sy + sp * t) % (H + 40) - 20
        xx = sx + 18 * math.sin(t * 1.3 + ph)
        if y > GROUND - 5: continue
        cr.set_source_rgba(1, 1, 1, 0.85); cr.arc(xx, y, r, 0, 2 * PI); cr.fill()

# ------------------------------------------------------------ desenho com efeito adesivo
LW = 10
def shp(cr, P, fill, lw=LW):
    if P == 'shadow':
        cr.set_source_rgba(0, 0, 0, 0.3); cr.fill_preserve(); cr.set_line_width(lw + 28); cr.stroke()
    elif P == 'border':
        cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); cr.set_line_width(lw + 28); cr.stroke()
    else:
        cr.set_source_rgba(*hexc(fill)); cr.fill_preserve(); cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(lw); cr.stroke()

def car_state(t):
    sc = scene_of(t)
    sink = 0.0
    for (tl, w) in LANDS:
        dt = t - tl
        if dt >= 0: sink += w * (1 + 0.8 * math.exp(-6 * dt) * math.cos(22 * dt))
    infl = 0.0
    if t > ST[4] + 1.4: infl = ease((t - (ST[4] + 1.4)) / 1.6)
    sink -= 22 * infl
    bulge = max(0, sink - 30) / 30 * (1 - infl)
    xoff = 0.0
    if t > ST[5] + 1.0: xoff = 1150 * ease((t - (ST[5] + 1.0)) / 2.0) ** 1.6
    pop = max(0.01, back((t - 0.05) / 0.45)) * 0.9
    talk = speaking(t)
    bob = 4 * math.sin(t * 9) * talk
    return sink, bulge, xoff, pop, talk, bob, sc

def wheel(cr, P, cx, top, bulge):
    w, h = 118, 112
    bot = GROUND
    bw = w + 34 * bulge
    cr.new_path()
    cr.move_to(cx - w / 2 + 18, top)
    cr.line_to(cx + w / 2 - 18, top)
    cr.curve_to(cx + w / 2 + 2, top, cx + w / 2, top + 20, cx + w / 2, top + 40)
    cr.curve_to(cx + w / 2, bot - 40, cx + bw / 2, bot - 30, cx + bw / 2, bot - 14)
    cr.curve_to(cx + bw / 2, bot, cx + bw / 2 - 8, bot, cx + bw / 2 - 20, bot)
    cr.line_to(cx - bw / 2 + 20, bot)
    cr.curve_to(cx - bw / 2 + 8, bot, cx - bw / 2, bot, cx - bw / 2, bot - 14)
    cr.curve_to(cx - bw / 2, bot - 30, cx - w / 2, bot - 40, cx - w / 2, top + 40)
    cr.curve_to(cx - w / 2, top + 20, cx - w / 2 - 2, top, cx - w / 2 + 18, top)
    cr.close_path()
    shp(cr, P, '#2b2b33')
    if P == 'main':
        cr.set_source_rgba(1, 1, 1, 0.18); cr.set_line_width(6)
        for k in range(3):
            yy = top + 30 + k * 26
            cr.move_to(cx - w / 2 + 22, yy); cr.line_to(cx + w / 2 - 22, yy); cr.stroke()

EXPR = ['happy', 'worried', 'shocked', 'strained', 'serious', 'tired', 'tired']

def eye(cr, ex, ey, expr, look, blink):
    rx, ry = 66, 78
    if expr == 'shocked': rx, ry = 74, 90
    if expr == 'strained':
        cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        s = 1 if ex > W / 2 else -1
        cr.move_to(ex + s * 40, ey - 34); cr.line_to(ex - s * 30, ey); cr.line_to(ex + s * 40, ey + 34); cr.stroke(); return
    cr.save(); cr.translate(ex, ey); cr.scale(rx, ry); cr.arc(0, 0, 1, 0, 2 * PI); cr.restore()
    cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(8); cr.stroke()
    pr = 16 if expr == 'shocked' else 30
    px, py = ex + look[0] * 22, ey + look[1] * 26
    cr.set_source_rgba(*hexc('#111111')); cr.arc(px, py, pr, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(1, 1, 1, 1); cr.arc(px - pr * 0.35, py - pr * 0.4, pr * 0.32, 0, 2 * PI); cr.fill()
    lid = blink
    if expr in ('serious',): lid = max(lid, 0.32)
    if expr == 'tired': lid = max(lid, 0.52)
    if lid > 0:
        cr.save(); cr.translate(ex, ey); cr.scale(rx, ry); cr.arc(0, 0, 1, 0, 2 * PI); cr.restore()
        cr.save(); cr.clip()
        cr.set_source_rgba(*hexc('#f2b700')); cr.rectangle(ex - rx - 5, ey - ry - 5, 2 * rx + 10, (2 * ry + 10) * lid); cr.fill()
        cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(8)
        cr.move_to(ex - rx, ey - ry - 5 + (2 * ry + 10) * lid); cr.line_to(ex + rx, ey - ry - 5 + (2 * ry + 10) * lid); cr.stroke()
        cr.restore()

def brows(cr, cx, ey, expr):
    cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for s in (-1, 1):
        ex = cx + s * 92
        if expr == 'happy': a, b = (ex - 40, ey - 100), (ex + 40, ey - 104); mid = -14
        elif expr == 'worried': a, b = (ex - s * 40, ey - 92), (ex + s * 40, ey - 118); mid = -4
        elif expr == 'shocked': a, b = (ex - 42, ey - 128), (ex + 42, ey - 128); mid = -14
        elif expr == 'strained': a, b = (ex - s * 40, ey - 70), (ex + s * 40, ey - 52); mid = 0
        elif expr == 'serious': a, b = (ex - s * 42, ey - 84) if s < 0 else (ex - s * 42, ey - 84), (ex + s * 42, ey - (96 if s > 0 else 84)); mid = 0
        else: a, b = (ex - 40, ey - 72), (ex + 40, ey - 72); mid = 0
        cr.move_to(*a); cr.curve_to(a[0] + (b[0] - a[0]) / 3, a[1] + mid, a[0] + 2 * (b[0] - a[0]) / 3, b[1] + mid, *b); cr.stroke()

def mouth(cr, mx, my, expr, talk):
    o = talk
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    if expr == 'strained':
        w, h = 150, 46 + 30 * o
        rrect(cr, mx - w / 2, my - h / 2, w, h, 16)
        cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(8); cr.stroke()
        cr.set_line_width(5)
        cr.move_to(mx - w / 2, my); cr.line_to(mx + w / 2, my); cr.stroke()
        for k in range(1, 5):
            xx = mx - w / 2 + w * k / 5; cr.move_to(xx, my - h / 2); cr.line_to(xx, my + h / 2); cr.stroke()
        return
    w = {'happy': 170, 'worried': 120, 'shocked': 100, 'serious': 130, 'tired': 120}[expr]
    smile = {'happy': 34, 'worried': -6, 'shocked': 0, 'serious': 4, 'tired': -2}[expr]
    op = 10 + 70 * o
    if expr == 'shocked': op = 60 + 40 * o
    cr.new_path()
    cr.move_to(mx - w / 2, my - smile * 0.3)
    cr.curve_to(mx - w / 4, my + smile * 0.2, mx + w / 4, my + smile * 0.2, mx + w / 2, my - smile * 0.3)
    cr.curve_to(mx + w / 2 - 8, my + op * 0.9 + smile * 0.5, mx - w / 2 + 8, my + op * 0.9 + smile * 0.5, mx - w / 2, my - smile * 0.3)
    cr.close_path()
    cr.set_source_rgba(*hexc('#5a1020')); cr.fill_preserve()
    cr.save(); cr.clip()
    cr.set_source_rgba(*hexc('#ff6b81')); cr.arc(mx, my + op * 0.9 + smile * 0.4, w * 0.28, 0, 2 * PI); cr.fill()
    cr.restore()
    cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(9); cr.stroke()

def car(cr, P, t, st):
    sink, bulge, xoff, pop, talk, bob, sc = st
    expr = EXPR[sc]
    cx = W / 2 + xoff
    cr.save()
    cr.translate(cx, GROUND); cr.scale(pop, pop); cr.translate(-cx, -GROUND)
    wtop = GROUND - 112
    for s in (-1, 1): wheel(cr, P, cx + s * 232, wtop + min(sink, 40) * 0.25, bulge)
    sq = sink
    btop = GROUND - 92 - 235 + sq + bob
    bh = 235 - sq * 0.15
    # espelhos (orelhas)
    for s in (-1, 1):
        rrect(cr, cx + s * 300 - 48 + s * 20, btop - 40, 96, 62, 24); shp(cr, P, '#ffc928')
    # cabine
    ctop = btop - 205
    cr.new_path()
    cr.move_to(cx - 270, btop + 10); cr.line_to(cx - 205, ctop + 18)
    cr.curve_to(cx - 198, ctop, cx - 190, ctop, cx - 170, ctop)
    cr.line_to(cx + 170, ctop); cr.curve_to(cx + 190, ctop, cx + 198, ctop, cx + 205, ctop + 18)
    cr.line_to(cx + 270, btop + 10); cr.close_path()
    shp(cr, P, '#ffc928')
    # rack do teto
    rrect(cr, cx - 215, ctop - 22, 430, 26, 12); shp(cr, P, '#5b5f73', 8)
    # carroceria
    rrect(cr, cx - 330, btop, 660, bh, 70); shp(cr, P, '#ffc928')
    if P == 'main':
        # para-brisa
        cr.new_path()
        cr.move_to(cx - 232, btop + 2); cr.line_to(cx - 180, ctop + 30); cr.line_to(cx + 180, ctop + 30); cr.line_to(cx + 232, btop + 2); cr.close_path()
        cr.set_source_rgba(*hexc('#a9e4ff')); cr.fill_preserve(); cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(8); cr.stroke()
        cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(14)
        cr.move_to(cx - 150, ctop + 60); cr.line_to(cx - 195, btop - 20); cr.stroke()
        # faixa e farol
        cr.set_source_rgba(*hexc('#f2a900')); rrect(cr, cx - 318, btop + bh - 70, 636, 58, 40); cr.fill()
        for s in (-1, 1):
            hx = cx + s * 225
            cr.arc(hx, btop + 82, 44, 0, 2 * PI); cr.set_source_rgba(*hexc('#fff6c8')); cr.fill_preserve()
            cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(8); cr.stroke()
            cr.set_source_rgba(1, 1, 1, 0.9); cr.arc(hx - 12, btop + 70, 12, 0, 2 * PI); cr.fill()
        # placa
        rrect(cr, cx - 90, btop + bh - 62, 180, 46, 10); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve()
        cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(6); cr.stroke()
        cr.select_font_face('Anton'); cr.set_font_size(36); e = cr.text_extents('NATAL'); cr.move_to(cx - e[4] / 2, btop + bh - 24); cr.show_text('NATAL')
        # rosto
        ey = ctop + 118 + (sq * 0.1)
        blink = 1.0 if (t % 3.7) < 0.12 else 0.0
        look = {'happy': (0, 0), 'worried': (0, -0.8), 'shocked': (0, -0.6), 'serious': (0.6, 0.1), 'tired': (0, 0.6)}.get(expr, (0, 0))
        cr.new_path()
        for s in (-1, 1): cr.new_path(); eye(cr, cx + s * 92, ey, expr, look, blink)
        brows(cr, cx, ey, expr)
        mouth(cr, cx, btop + 92, expr, talk)
        # bochechas
        cr.set_source_rgba(*hexc('#ff7aa2', 0.45))
        for s in (-1, 1): cr.arc(cx + s * 135, btop + 118, 26, 0, 2 * PI); cr.fill()
        if expr == 'strained':   # suor
            for k, (dx, dy) in enumerate([(-250, -150), (255, -120), (-280, -60)]):
                ph = (t * 1.6 + k * 0.33) % 1
                yy = ctop + 60 + dy + ph * 90 + 150
                cr.set_source_rgba(*hexc('#5ec8ff', 1 - ph))
                cr.move_to(cx + dx, yy - 26); cr.curve_to(cx + dx + 18, yy, cx + dx + 14, yy + 16, cx + dx, yy + 16)
                cr.curve_to(cx + dx - 14, yy + 16, cx + dx - 18, yy, cx + dx, yy - 26); cr.fill()
    cr.restore()
    return ctop - 22 + 0, cx, pop

# ------------------------------------------------------------ bagagem no teto
def suitcase(cr, P, x, y, w, h, col, ang):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    rrect(cr, -w / 2 + w * 0.3, -h - 26, w * 0.4, 40, 14); shp(cr, P, '#3d3d4a', 8)
    rrect(cr, -w / 2, -h, w, h, 22); shp(cr, P, col)
    if P == 'main':
        cr.set_source_rgba(0, 0, 0, 0.25); cr.set_line_width(8)
        for k in (0.33, 0.66):
            cr.move_to(-w / 2 + w * k, -h + 10); cr.line_to(-w / 2 + w * k, -10); cr.stroke()
        cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, w * 0.15, -h * 0.75, w * 0.22, h * 0.35, 8); cr.fill()
    cr.restore()

def tree(cr, P, x, y, ang):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    # árvore deitada: tronco à esquerda, ponta (estrela) à direita
    rrect(cr, -300, -62, 70, 40, 10); shp(cr, P, '#8a5a3b', 8)
    for k, (x0, hh) in enumerate([(-240, 120), (-110, 100), (10, 80)]):
        cr.new_path(); cr.move_to(x0, -42 - hh / 2); cr.line_to(x0 + 200, -42); cr.line_to(x0, -42 + hh / 2); cr.close_path()
        shp(cr, P, '#2bb673')
    cr.save(); cr.translate(222, -42); cr.rotate(0.3)
    star(cr)
    shp(cr, P, '#ffd23f', 8)
    cr.restore()
    if P == 'main':
        cols = ['#ff5a5f', '#ffd23f', '#5ec8ff', '#ff9f1c']
        for k, (bx, by) in enumerate([(-200, -60), (-150, -20), (-60, -60), (-30, -26), (50, -52), (110, -36), (-210, -18)]):
            cr.set_source_rgba(*hexc(cols[k % 4])); cr.arc(bx, by, 11, 0, 2 * PI); cr.fill_preserve()
            cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(4); cr.stroke()
    cr.restore()

def h_ofs(hh): return 42 + hh / 2

def star(cr, r=44):
    cr.new_path()
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45
        a = -PI / 2 + k * PI / 5
        (cr.move_to if k == 0 else cr.line_to)(rr * math.cos(a), rr * math.sin(a))
    cr.close_path()

def turkey(cr, P, x, y, ang):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    cr.save(); cr.scale(170, 26); cr.arc(0, -1, 1, 0, PI); cr.restore()   # travessa
    cr.new_path(); cr.save(); cr.translate(0, -16); cr.scale(170, 24); cr.arc(0, 0, 1, 0, 2 * PI); cr.restore(); shp(cr, P, '#dfe7f5', 8)
    for s in (-1, 1):   # coxas
        cr.new_path(); cr.save(); cr.translate(s * 105, -70); cr.rotate(s * 0.7); cr.scale(46, 30); cr.arc(0, 0, 1, 0, 2 * PI); cr.restore(); shp(cr, P, '#b5651d', 8)
        cr.new_path(); cr.arc(s * 150, -108, 15, 0, 2 * PI); shp(cr, P, '#ffffff', 7)
    cr.new_path(); cr.save(); cr.translate(0, -70); cr.scale(118, 70); cr.arc(0, 0, 1, PI, 2 * PI); cr.restore(); cr.close_path(); shp(cr, P, '#c8742a')
    if P == 'main':
        cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(10); cr.arc(-30, -70, 70, PI * 1.15, PI * 1.45); cr.stroke()
        # vapor
        cr.set_source_rgba(1, 1, 1, 0.6); cr.set_line_width(6)
        for k in (-40, 0, 40):
            ph = (t_global * 1.5 + k) % 1
            cr.move_to(k, -150 - ph * 30); cr.curve_to(k + 14, -170 - ph * 30, k - 14, -190 - ph * 30, k, -210 - ph * 30); cr.stroke()
    cr.restore()

t_global = 0.0
ITEMS = []   # (tipo, t_pousa, altura, dx, ang, args)
def build_items():
    ITEMS.clear()
    a1 = ST[1]
    ITEMS.append(('mala', a1 + 0.42, 100, -34, -0.04, (300, 100, '#3a86ff')))
    ITEMS.append(('mala', kw(1, 'quantas', True), 90, 28, 0.06, (250, 90, '#ff5a5f')))
    ITEMS.append(('mala', kw(1, 'malas', True), 82, -12, -0.08, (210, 82, '#8b5cf6')))
    ITEMS.append(('arvore', kw(2, 'árvore', True), 122, 30, -0.05, ()))
    ITEMS.append(('peru', kw(3, 'peru', True) + 0.05, 150, -10, 0.07, ()))
build_items()
LANDS = [(it[1], w) for it, w in zip(ITEMS, [10, 8, 8, 13, 22])]

def stack(cr, P, t, roof, cx):
    yb = roof
    for (kind, tl, hgt, dx, ang, args) in ITEMS:
        fall = 0.38
        if t < tl - fall: yb -= hgt; continue
        if t < tl:
            p = (t - (tl - fall)) / fall; yy = yb - (1 - p * p) * 1100
        else:
            dt = t - tl; yy = yb - 14 * math.exp(-7 * dt) * abs(math.sin(dt * 16))
        wob = ang + (0.05 * math.sin(t * 6 + tl) if scene_of(t) >= 3 else 0)
        if kind == 'mala': suitcase(cr, P, cx + dx, yy, args[0], args[1], args[2], wob)
        elif kind == 'arvore': tree(cr, P, cx + dx, yy - 20, wob)
        else: turkey(cr, P, cx + dx, yy, wob)
        yb -= hgt

# ------------------------------------------------------------ textos
def outlined(cr, txt, x, y, size, fill='#ffffff', stroke=16, family='Anton'):
    cr.select_font_face(family, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    cr.move_to(x, y); cr.text_path(txt)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(stroke); cr.stroke_preserve()
    cr.set_source_rgba(*hexc(fill)); cr.fill()

def width(cr, txt, size, family='Anton'):
    cr.select_font_face(family, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    return cr.text_extents(txt)[4]

def hook(cr, t):
    a = back((t - 0.0) / 0.4)
    if t < 0.0: return
    cr.save(); cr.translate(W / 2, 230); cr.scale(a, a); cr.translate(-W / 2, -230)
    lines = [[('POV: ', '#111111'), ('o carro na viagem', '#111111')], [('de ', '#111111'), ('Natal', '#e63946'), (' da família', '#111111')]]
    fam = 'Poppins'
    size = 64
    bw = 940; bh = 210
    rrect(cr, W / 2 - bw / 2 + 8, 128 + 10, bw, bh, 36); cr.set_source_rgba(0, 0, 0, 0.35); cr.fill()
    rrect(cr, W / 2 - bw / 2, 128, bw, bh, 36); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve()
    cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(8); cr.stroke()
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    for li, parts in enumerate(lines):
        tw = sum(cr.text_extents(p)[4] for p, _ in parts)
        x = W / 2 - tw / 2; y = 214 + li * 84
        for p, c in parts:
            cr.set_source_rgba(*hexc(c)); cr.move_to(x, y); cr.show_text(p); x += cr.text_extents(p)[4]
    # selo da série
    txt = 'SEU CARRO, SE ELE FALASSE  •  ESPECIAL DE NATAL'
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(28)
    e = cr.text_extents(txt); pw = e[4] + 50
    rrect(cr, W / 2 - pw / 2, 360, pw, 56, 28); cr.set_source_rgba(*hexc('#ffd23f')); cr.fill_preserve()
    cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(6); cr.stroke()
    cr.move_to(W / 2 - e[4] / 2, 398); cr.show_text(txt)
    cr.restore()

HIGHLIGHT = {'Bora,': 1, 'malas': 1, 'árvore': 1, 'teto?': 1, 'peru': 1, 'mudança!': 1, 'pressão': 1, 'carga.': 1, 'porta': 1, 'manual.': 1, 'motor,': 1, 'Natal...': 1}
CHUNKS = []
def build_chunks():
    # blocos de 2-3 palavras no tempo real de cada palavra; quebra na pontuação e em pausas >= 0,3 s
    for i, ws in enumerate(SW):
        groups = []; cur = []
        for k, (s, a, b) in enumerate(ws):
            cur.append((s, a, b))
            nxt = ws[k + 1] if k + 1 < len(ws) else None
            gap = (nxt[1] - b) if nxt else 9
            FUNC = {'a', 'o', 'de', 'da', 'do', 'no', 'na', 'é', 'com', 'pro', 'meu', 'ou', 'e', 'que'}
            punct = s[-1] in '.,!?:' and (len(cur) >= 2 or (b - cur[0][1]) >= 0.25)
            full = len(cur) >= 3 and not (s.lower() in FUNC and len(cur) < 4)
            if punct or gap >= 0.3 or full:
                groups.append(cur); cur = []
        if cur:
            if groups and len(cur) == 1 and len(cur[0][0]) <= 4: groups[-1] += cur
            else: groups.append(cur)
        base = ST[i] + LEAD
        for gi, g in enumerate(groups):
            t0 = base + g[0][1] - 0.03
            t1 = base + groups[gi + 1][0][1] - 0.03 if gi + 1 < len(groups) else ST[i] + DUR[i] - 0.02
            CHUNKS.append((t0, t1, [w for w, _, _ in g]))
build_chunks()

def captions(cr, t):
    for (t0, t1, g) in CHUNKS:
        if t0 <= t < t1:
            size = 104
            sp = width(cr, ' ', size)
            # quebra em no máx. 2 linhas
            lines = [g] if width(cr, ' '.join(g), size) < 940 else [g[:math.ceil(len(g) / 2)], g[math.ceil(len(g) / 2):]]
            k = back((t - t0) / 0.14) * 0.15 + 0.85
            cr.save(); cr.translate(W / 2, 1780); cr.scale(k, k); cr.translate(-W / 2, -1780)
            for li, ln in enumerate(lines):
                tw = sum(width(cr, w, size) for w in ln) + sp * (len(ln) - 1)
                x = W / 2 - tw / 2; y = 1780 + (li - (len(lines) - 1) / 2) * 118 + 40
                for w in ln:
                    outlined(cr, w.upper(), x, y, size, '#ffd23f' if HIGHLIGHT.get(w) else '#ffffff', 18)
                    x += width(cr, w.upper(), size) + sp
            cr.restore()
            return

def dica(cr, t):
    a0 = ST[4]
    if not (a0 <= t < a0 + DUR[4]): return
    a = back((t - a0 - 0.05) / 0.35)
    cr.save(); cr.translate(W / 2, 1552); cr.rotate(-0.04); cr.scale(a, a)
    txt = 'DICA SÉRIA'
    w = width(cr, txt, 58, 'Anton') + 70
    rrect(cr, -w / 2 + 6, -44 + 8, w, 88, 44); cr.set_source_rgba(0, 0, 0, 0.3); cr.fill()
    rrect(cr, -w / 2, -44, w, 88, 44); cr.set_source_rgba(*hexc('#e63946')); cr.fill_preserve()
    cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(7); cr.stroke()
    cr.select_font_face('Anton'); cr.set_font_size(58); e = cr.text_extents(txt)
    cr.set_source_rgba(1, 1, 1, 1); cr.move_to(-e[4] / 2, 22); cr.show_text(txt)
    cr.restore()
    # calibrador ao lado do pneu
    g = ease((t - a0 - 0.8) / 0.4)
    if g > 0:
        gx = W - 100 + (1 - g) * 300; gy = 1330
        cr.save(); cr.translate(gx, gy); cr.scale(0.82, 0.82)
        cr.new_path(); cr.arc(0, 0, 82, 0, 2 * PI); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(9); cr.stroke()
        for k in range(9):
            an = PI * 0.8 + k * PI * 1.4 / 8
            cr.set_line_width(5); cr.move_to(62 * math.cos(an), 62 * math.sin(an)); cr.line_to(74 * math.cos(an), 74 * math.sin(an)); cr.stroke()
        cr.set_source_rgba(*hexc('#2bb673')); cr.set_line_width(10); cr.arc(0, 0, 50, PI * 1.85, PI * 2.2); cr.stroke()
        p = ease((t - a0 - 1.4) / 1.6)
        an = PI * 0.85 + (0.55 + 0.7 * p) * PI
        cr.set_source_rgba(*hexc('#e63946')); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(0, 0); cr.line_to(58 * math.cos(an), 58 * math.sin(an)); cr.stroke()
        cr.set_source_rgba(*hexc('#111111')); cr.arc(0, 0, 10, 0, 2 * PI); cr.fill()
        cr.restore()

def puffs(cr, t, cx):
    a0 = ST[5] + 0.9
    if t < a0: return
    for k in range(10):
        b = a0 + k * 0.25
        if t < b: continue
        dt = t - b
        if dt > 1.4: continue
        r = 26 + dt * 50
        cr.set_source_rgba(0.85, 0.87, 0.95, max(0, 0.75 - dt * 0.55))
        x0 = cx_at(b) - 360 - dt * 90
        cr.arc(x0, GROUND - 40 - dt * 70, r, 0, 2 * PI); cr.fill()

def cx_at(t):
    xoff = 0.0
    if t > ST[5] + 1.0: xoff = 1150 * ease((t - (ST[5] + 1.0)) / 2.0) ** 1.6
    return W / 2 + xoff

def endcard(cr, t):
    a0 = ST[6]
    if t < a0: return
    a = back((t - a0) / 0.4)
    cr.save(); cr.translate(W / 2, 900); cr.scale(a, a); cr.translate(-W / 2, -900)
    for txt, y, size, col in [('SEGUE O', 820, 120, '#ffffff'), ('@BERNCHICK', 960, 150, '#ffd23f')]:
        w = width(cr, txt, size)
        outlined(cr, txt, W / 2 - w / 2, y, size, col, 22)
    cr.restore()
    b = back((t - a0 - 0.35) / 0.4)
    if b > 0:
        cr.save(); cr.translate(W / 2, 1180); cr.scale(b, b)
        bw, bh = 900, 190
        rrect(cr, -bw / 2 + 8, -bh / 2 + 10, bw, bh, 36); cr.set_source_rgba(0, 0, 0, 0.35); cr.fill()
        rrect(cr, -bw / 2, -bh / 2, bw, bh, 36); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve()
        cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(8); cr.stroke()
        cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(54)
        for li, s in enumerate(['Comenta: o que sua família', 'leva na viagem?']):
            e = cr.text_extents(s); cr.set_source_rgba(*hexc('#111111')); cr.move_to(-e[4] / 2, -16 + li * 70); cr.show_text(s)
        cr.restore()

# ------------------------------------------------------------ frame
def frame(t):
    global t_global
    t_global = t
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cr = cairo.Context(surf)
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    background(cr, t)
    st = car_state(t)
    cx = W / 2 + st[2]
    # sombra no chão
    cr.save(); cr.translate(cx, GROUND + 18); cr.scale(380 * st[3] + 1, 34 * st[3] + 1); cr.arc(0, 0, 1, 0, 2 * PI); cr.restore()
    cr.set_source_rgba(0.2, 0.2, 0.4, 0.25); cr.fill()
    puffs(cr, t, cx)
    if t < ST[6] + 0.1:
        for P in ('shadow', 'border', 'main'):
            cr.save()
            if P == 'shadow': cr.translate(10, 14)
            roof, cx2, pop = car(cr, P, t, st)
            cr.translate(cx2, GROUND); cr.scale(pop, pop); cr.translate(-cx2, -GROUND)
            stack(cr, P, t, roof, cx2)
            cr.restore()
    snow(cr, t)
    if t < ST[6]: hook(cr, t)
    dica(cr, t)
    captions(cr, t)
    endcard(cr, t)
    return surf

def render_scene(i, out):
    tmp = out[:-4] + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    n = int(round(DUR[i] * FPS))
    for k in range(n):
        p.stdin.write(bytes(frame(ST[i] + k / FPS).get_data()))
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, out)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        for t in [float(x) for x in sys.argv[2:]]:
            frame(t).write_to_png(f'{D}/still_{t:05.2f}.png')
    else:
        idx = [int(x) for x in sys.argv[2:]] or range(len(DUR))
        for i in idx: render_scene(i, f'{D}/scene{i}.mp4')
        print('total', TOT)
