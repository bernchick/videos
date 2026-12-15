# Série "O parafuso que sobrou" — renderizador (cairocffi). Uso: python3 parafuso.py EP stills|full WORKDIR
import cairocffi as cairo, math, subprocess, sys, os, json
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble
from parafuso_eps import EPS

CX = W / 2
FLOOR = 1450
LEAD, TAIL = 0.3, 0.8

def mix(a, b, f):
    return tuple(a[i] * (1 - f) + b[i] * f for i in range(3)) + (1,)

# ---------------------------------------------------------------- fundo
def bg(cr, warm=0.0, floor=True):
    g = cairo.LinearGradient(0, 0, 0, H)
    top = mix(hexc('#1d2c48'), hexc('#5a1e22'), warm)
    g.add_color_stop_rgba(0, *top); g.add_color_stop_rgba(1, *hexc('#0b0f1c'))
    cr.set_source(g); cr.paint()
    cr.set_source_rgba(1, 1, 1, 0.05)
    for yy in range(280, 1400, 60):
        for xx in range(30, W, 60):
            cr.arc(xx, yy, 4, 0, 2 * PI); cr.fill()
    rg = cairo.RadialGradient(170, 40, 10, 170, 40, 1000)
    rg.add_color_stop_rgba(0, 1, 0.78, 0.45, 0.32); rg.add_color_stop_rgba(1, 1, 0.7, 0.4, 0.0)
    cr.set_source(rg); cr.paint()
    if floor:
        g2 = cairo.LinearGradient(0, FLOOR, 0, H)
        g2.add_color_stop_rgba(0, *hexc('#7a5236')); g2.add_color_stop_rgba(1, *hexc('#3a2618'))
        cr.set_source(g2); cr.rectangle(0, FLOOR, W, H - FLOOR); cr.fill()
        cr.set_source_rgba(*hexc('#a8754c')); cr.rectangle(0, FLOOR, W, 10); cr.fill()
        cr.set_source_rgba(0, 0, 0, 0.12); cr.set_line_width(3)
        for yy in (1530, 1640, 1760):
            cr.move_to(0, yy); cr.line_to(W, yy); cr.stroke()

def header(cr, ep):
    font(cr, 38)
    txt = f"O PARAFUSO QUE SOBROU  •  EP. {ep}"
    e = cr.text_extents(txt); bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffb454')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*hexc('#2a1606')); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

def stage(cr, st, t):
    n, name, col = st
    a = ease(t / 0.3)
    font(cr, 60)
    txt = f"{n}/3  {name}" if n else name
    e = cr.text_extents(txt); bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1585, bw, 100, 50); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1656); cr.show_text(txt)

def label(cr, txt, x, y, col='#ffffff', size=30, a=0.85):
    font(cr, size); cr.set_source_rgba(*hexc(col, a)); cr.move_to(x, y); cr.show_text(txt)

# ---------------------------------------------------------------- personagem
def metal(cr, x0, x1, hot=0.0, shock=0.0):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    stops = [(0, '#6b7385'), (0.22, '#eef1f7'), (0.5, '#b6bdcb'), (0.82, '#858da0'), (1, '#596071')]
    for p, c in stops:
        col = hexc(c)
        if hot: col = mix(col, hexc('#ff5a36'), hot * 0.6)
        if shock: col = mix(col, hexc('#fff06a'), shock * 0.7)
        g.add_color_stop_rgba(p, *col)
    return g

def bolt(cr, x, y, s, mood, t, amp=0.0, tilt=0.0, arms='down', look=(0, 0), hot=0.0, shock=0.0, spin=0.0, shadow=True):
    """Parafusinho. (x, y) = pés."""
    cr.save(); cr.translate(x, y)
    if shadow:
        cr.set_source_rgba(0, 0, 0, 0.3); cr.save(); cr.scale(1, 0.22); cr.arc(0, 0, 95 * s, 0, 2 * PI); cr.fill(); cr.restore()
    bounce = 1 + 0.025 * math.sin(t * 3.2) + 0.05 * amp
    cr.rotate(tilt); cr.scale(s, s * bounce)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    # pés
    cr.set_source_rgba(*hexc('#474d5c'))
    for sx in (-1, 1):
        cr.save(); cr.translate(sx * 30, -8); cr.scale(1, 0.5); cr.arc(0, 0, 28, 0, 2 * PI); cr.fill(); cr.restore()
    # braços (atrás do corpo não; na frente das laterais)
    cr.set_source_rgba(*hexc('#7d8597')); cr.set_line_width(13)
    for sx in (-1, 1):
        sh = (sx * 36, -140)
        if arms == 'up': hand = (sx * 92, -250 + 8 * math.sin(t * 8 + sx))
        elif arms == 'fist': hand = (sx * 78, -200)
        elif arms == 'wave' and sx == 1: hand = (98, -230 + 14 * math.sin(t * 9))
        elif arms == 'point' and sx == 1: hand = (118, -170)
        elif arms == 'bindle' and sx == 1: hand = (80, -150)
        elif arms == 'face': hand = (sx * 70, -255)
        else: hand = (sx * 70, -88)
        cr.move_to(*sh); cr.curve_to(sh[0] + sx * 30, sh[1], hand[0], hand[1] + 20, *hand); cr.stroke()
        cr.set_source_rgba(*hexc('#e9ecf2')); cr.arc(hand[0], hand[1], 15, 0, 2 * PI); cr.fill()
        cr.set_source_rgba(*hexc('#7d8597'))
    if arms == 'bindle':
        cr.set_source_rgba(*hexc('#8a5a34')); cr.set_line_width(9)
        cr.move_to(70, -140); cr.line_to(30, -330); cr.stroke()
        cr.set_source_rgba(*hexc('#d0453c')); cr.arc(20, -340, 34, 0, 2 * PI); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.7)
        for a_ in range(5): cr.arc(20 + 18 * math.cos(a_ * 1.3), -340 + 18 * math.sin(a_ * 1.3), 4, 0, 2 * PI); cr.fill()
    # corpo rosqueado
    cr.set_source(metal(cr, -38, 38, hot, shock)); rrect(cr, -38, -190, 76, 178, 20); cr.fill()
    cr.save(); rrect(cr, -38, -190, 76, 178, 20); cr.clip()
    off = (spin * 22) % 22
    for k in range(-1, 10):
        yy = -186 + k * 22 + off
        cr.set_source_rgba(0.25, 0.27, 0.33, 0.55); cr.set_line_width(5)
        cr.move_to(-40, yy + 9); cr.line_to(40, yy - 9); cr.stroke()
        cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(3)
        cr.move_to(-40, yy + 15); cr.line_to(40, yy - 3); cr.stroke()
    cr.restore()
    # arruela
    cr.set_source(metal(cr, -92, 92, hot, shock)); rrect(cr, -92, -212, 184, 26, 12); cr.fill()
    # cabeça sextavada
    cr.set_source(metal(cr, -118, 118, hot, shock)); rrect(cr, -118, -372, 236, 166, 34); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.25); rrect(cr, -110, -366, 220, 26, 13); cr.fill()
    cr.set_source_rgba(0.2, 0.22, 0.3, 0.22); cr.set_line_width(4)
    for fx in (-62, 62):
        cr.move_to(fx, -360); cr.line_to(fx, -214); cr.stroke()
    # bochechas
    cr.set_source_rgba(1, 0.45, 0.5, 0.35 + 0.3 * hot)
    for sx in (-1, 1):
        cr.save(); cr.translate(sx * 78, -240); cr.scale(1, 0.6); cr.arc(0, 0, 20, 0, 2 * PI); cr.fill(); cr.restore()
    # olhos
    blink = (t % 3.3) < 0.12 and mood not in ('choque',)
    lx, ly = look
    for sx in (-1, 1):
        ex, ey = sx * 48, -290
        if mood == 'choque':
            cr.set_source_rgba(*hexc('#1d1a2e')); cr.set_line_width(6)
            for k in range(3):
                cr.new_sub_path(); cr.arc(ex, ey, 6 + k * 9, t * 10 * sx, t * 10 * sx + 4.8); cr.stroke()
            continue
        sy = 0.12 if blink else (1.15 if mood == 'susto' else 1.0)
        cr.save(); cr.translate(ex, ey); cr.scale(1, sy)
        cr.set_source_rgba(1, 1, 1, 1); cr.save(); cr.scale(0.86, 1); cr.arc(0, 0, 40, 0, 2 * PI); cr.fill(); cr.restore()
        if not blink:
            ir = 17 if mood == 'susto' else 23
            cr.set_source_rgba(*hexc('#3d7fd1')); cr.arc(lx * 9, ly * 9 + 4, ir, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*hexc('#0f1528')); cr.arc(lx * 9, ly * 9 + 4, ir * 0.55, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(1, 1, 1, 0.95); cr.arc(lx * 9 - 8, ly * 9 - 6, 7, 0, 2 * PI); cr.fill()
            cr.arc(lx * 9 + 7, ly * 9 + 11, 3, 0, 2 * PI); cr.fill()
        cr.restore()
        # pálpebra triste
        if mood == 'triste' and not blink:
            cr.set_source(metal(cr, -118, 118, hot, shock))
            cr.move_to(ex - sx * 44, ey - 46); cr.line_to(ex + sx * 44, ey - 46); cr.line_to(ex + sx * 44, ey - 10)
            cr.line_to(ex - sx * 44, ey - 34); cr.close_path(); cr.fill()
    # sobrancelhas
    cr.set_source_rgba(*hexc('#2a2f3d')); cr.set_line_width(9)
    for sx in (-1, 1):
        if mood == 'triste': a_, b_ = (sx * 22, -350), (sx * 70, -336)
        elif mood in ('determinado', 'quente'): a_, b_ = (sx * 22, -336), (sx * 72, -352)
        elif mood == 'susto': a_, b_ = (sx * 24, -362), (sx * 68, -364)
        elif mood == 'choque': continue
        else: a_, b_ = (sx * 26, -348), (sx * 68, -352)
        cr.move_to(*a_); cr.line_to(*b_); cr.stroke()
    # boca
    my = -228
    o = max(0.0, min(1.0, amp))
    if o > 0.08 or mood in ('susto', 'choque'):
        h_ = 8 + 30 * o if mood not in ('susto', 'choque') else 22 + 10 * o
        w_ = 26 + 6 * o
        cr.set_source_rgba(*hexc('#3a1820')); cr.save(); cr.translate(0, my); cr.scale(1, h_ / w_)
        cr.arc(0, 0, w_, 0, 2 * PI); cr.fill(); cr.restore()
        cr.set_source_rgba(*hexc('#e86a7a')); cr.save(); cr.translate(0, my + h_ * 0.55); cr.scale(1, 0.45)
        cr.arc(0, 0, w_ * 0.6, 0, 2 * PI); cr.fill(); cr.restore()
    else:
        cr.set_source_rgba(*hexc('#3a1820')); cr.set_line_width(7)
        if mood == 'triste': cr.arc(0, my + 18, 20, 1.2 * PI, 1.8 * PI)
        elif mood == 'determinado': cr.move_to(-18, my); cr.line_to(18, my)
        else: cr.arc(0, my - 10, 24, 0.15 * PI, 0.85 * PI)
        cr.stroke()
    if hot > 0.2:
        cr.set_source_rgba(*hexc('#8fd3ff', hot))
        for k, (dx, ph) in enumerate(((-128, 0), (124, 1.7))):
            dy = -330 + ((t * 120 + ph * 50) % 120)
            cr.move_to(dx, dy - 22); cr.curve_to(dx + 12, dy, dx + 12, dy + 12, dx, dy + 12)
            cr.curve_to(dx - 12, dy + 12, dx - 12, dy, dx, dy - 22); cr.fill()
    if shock > 0.1:
        cr.set_source_rgba(*hexc('#fff06a', shock)); cr.set_line_width(7)
        for k in range(6):
            a_ = k * PI / 3 + t * 3
            r0 = 200 + 20 * math.sin(t * 30 + k)
            px, py = r0 * math.cos(a_), -190 + r0 * math.sin(a_)
            cr.move_to(px, py); cr.line_to(px * 1.15 + 15, py * 1.0 - 15 - 190 * 0.15); cr.line_to(px * 1.25, py * 1.0 + 10 - 190 * 0.25); cr.stroke()
    cr.restore()

# ---------------------------------------------------------------- peças
def engine_block(cr, x, y, w, h, shake=0.0, t=0, hot=0.0):
    sx = math.sin(t * 55) * shake * 9; sy = math.cos(t * 47) * shake * 6
    cr.save(); cr.translate(sx, sy)
    col = mix(hexc('#55607a'), hexc('#a8452f'), hot)
    cr.set_source_rgba(*col); rrect(cr, x, y + 70, w, h - 70, 26); cr.fill()
    cr.set_source_rgba(*mix(hexc('#c0453a'), hexc('#ff6a3d'), hot)); rrect(cr, x + 20, y, w - 40, 90, 24); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.18); cr.set_line_width(6)
    for k in range(4):
        cr.move_to(x + 50 + k * (w - 100) / 3, y + 20); cr.line_to(x + 50 + k * (w - 100) / 3, y + 70); cr.stroke()
    cr.set_source_rgba(0, 0, 0, 0.18)
    for k in range(5):
        cr.rectangle(x + 24, y + 120 + k * (h - 170) / 5, w - 48, 12); cr.fill()
    cr.restore()

def wrench(cr, x, y, ang):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    cr.set_source_rgba(*hexc('#9aa3b5')); rrect(cr, -120, -14, 240, 28, 14); cr.fill()
    cr.arc(130, 0, 38, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#7a5236')); cr.rectangle(120, -14, 60, 28); cr.fill()
    cr.restore()

def car(cr, x, y, s, t, wheel_rot=0.0, body='#3d8bd9'):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.set_source_rgba(*hexc(body))
    cr.move_to(-300, 0); cr.line_to(-300, -70); cr.curve_to(-290, -110, -240, -110, -200, -112)
    cr.line_to(-120, -190); cr.curve_to(-100, -205, 80, -205, 110, -190); cr.line_to(190, -115)
    cr.curve_to(260, -110, 300, -100, 305, -60); cr.line_to(305, 0); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc('#bfe3ff', 0.85))
    cr.move_to(-100, -120); cr.line_to(-60, -178); cr.line_to(0, -178); cr.line_to(0, -120); cr.close_path(); cr.fill()
    cr.move_to(20, -120); cr.line_to(20, -178); cr.line_to(90, -178); cr.line_to(150, -120); cr.close_path(); cr.fill()
    cr.set_source_rgba(1, 0.9, 0.5, 1); cr.arc(290, -70, 12, 0, 2 * PI); cr.fill()
    for wx in (-190, 190):
        cr.set_source_rgba(*hexc('#1b1e27')); cr.arc(wx, 0, 62, 0, 2 * PI); cr.fill()
        cr.set_source_rgba(*hexc('#aab2c2')); cr.arc(wx, 0, 32, 0, 2 * PI); cr.fill()
        cr.set_source_rgba(*hexc('#5b6273')); cr.set_line_width(7)
        for k in range(5):
            a = wheel_rot + k * 2 * PI / 5
            cr.move_to(wx, 0); cr.line_to(wx + 30 * math.cos(a), 30 * math.sin(a)); cr.stroke()
    cr.restore()

def oil_icon(cr, x, y, s, col):
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.set_source_rgba(*col)
    cr.move_to(-70, -10); cr.line_to(30, -10); cr.line_to(80, -45); cr.line_to(90, -38); cr.line_to(45, 25)
    cr.line_to(-70, 25); cr.close_path(); cr.fill()
    rrect(cr, -40, -32, 40, 24, 6); cr.fill()
    cr.move_to(-70, -5); cr.line_to(-105, -25); cr.line_to(-110, -15); cr.line_to(-70, 10); cr.fill()
    cr.move_to(100, -5); cr.curve_to(110, 12, 110, 22, 100, 24); cr.curve_to(90, 22, 90, 12, 100, -5); cr.fill()
    cr.restore()

def drop(cr, x, y, r, col):
    cr.set_source_rgba(*col)
    cr.move_to(x, y - 2 * r); cr.curve_to(x + r, y - r * 0.6, x + r, y + r, x, y + r)
    cr.curve_to(x - r, y + r, x - r, y - r * 0.6, x, y - 2 * r); cr.fill()

def along(pts, u):
    segs = [(pts[i], pts[i + 1], math.dist(pts[i], pts[i + 1])) for i in range(len(pts) - 1)]
    tot = sum(s[2] for s in segs); d = (u % 1.0) * tot
    for a, b, l in segs:
        if d <= l:
            f = d / l if l else 0
            return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        d -= l
    return pts[-1]

def poly(cr, pts, col, w=40):
    cr.set_source_rgba(*col); cr.set_line_width(w)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.stroke()

def dots(cr, pts, t, n, r, colfn, speed=0.3, a=1.0):
    for i in range(n):
        u = (t * speed + i / n) % 1.0
        x, y = along(pts, u)
        cr.set_source_rgba(*colfn(u)[:3], a); cr.arc(x, y, r, 0, 2 * PI); cr.fill()

def lightning(cr, x0, y0, x1, y1, t, col, w=6, seg=7):
    rnd = np.random.default_rng(int(t * 30))
    cr.set_source_rgba(*col); cr.set_line_width(w); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(x0, y0)
    for k in range(1, seg):
        f = k / seg
        cr.line_to(x0 + (x1 - x0) * f + rnd.uniform(-14, 14), y0 + (y1 - y0) * f + rnd.uniform(-6, 6))
    cr.line_to(x1, y1); cr.stroke()

def big_word(cr, txt, x, y, size, col, t, rot=-0.08):
    s = ease_out_back(t / 0.35)
    if s <= 0: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    font(cr, size); e = cr.text_extents(txt)
    cr.set_source_rgba(0, 0, 0, 0.45); cr.move_to(-e[4] / 2 + 6, 8); cr.show_text(txt)
    cr.set_source_rgba(*col); cr.move_to(-e[4] / 2, 0); cr.show_text(txt)
    cr.restore()

# ---------------------------------------------------------------- cenas
WHITE, INK, LAB = hexc('#ffffff'), hexc('#1d1a2e'), hexc('#e08a1e')

def scene(cr, ep, sc, t, amp, d):
    k = sc['k']; mood, arms, bx, by, bs, look = 'feliz', 'down', 760, FLOOR, 0.95, (0, 0)
    hot = shock = spin = tilt = 0.0; shadow = True; draw_bolt = True
    warm = 0.0
    if k == 'end':
        return end_card(cr, ep, t, amp)
    # ---- EP1
    if k == 'sobrou':
        bg(cr); header(cr, ep)
        engine_block(cr, 70, 860, 420, 590, t=t)
        wrench(cr, 380, 1430, 0.05)
        cone = cairo.RadialGradient(780, 1300, 20, 780, 1300, 420)
        cone.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.35); cone.add_color_stop_rgba(1, 1, 0.95, 0.7, 0)
        cr.set_source(cone); cr.arc(780, 1300, 420, 0, 2 * PI); cr.fill()
        bs = 0.95 * ease_out_back((t - 0.2) / 0.5); mood = 'susto' if t < 1.6 else 'triste'
        look = (-0.6, 0.2)
        a = ease((t - 1.2) / 0.3)
        if a > 0: big_word(cr, "SOBROU 1", 760, 820, 84, hexc('#ffb454', a), t - 1.2)
    elif k == 'lugares':
        bg(cr); header(cr, ep)
        engine_block(cr, 70, 860, 420, 590, t=t)
        for i, (nm, yy) in enumerate((("pistão", 960), ("vela", 1090), ("correia", 1220))):
            a = ease((t - 0.4 - i * 0.7) / 0.3)
            if a <= 0: continue
            cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, 120, yy - 52, 320, 74, 37); cr.fill()
            label(cr, f"✓ {nm}", 150, yy, '#0e2a22', 42, a)
        mood = 'triste'; look = (-0.8, 0); arms = 'down'
        if t > 3.0:
            a = ease((t - 3.0) / 0.3)
            big_word(cr, "E EU?", 760, 860, 90, hexc('#ffb454', a), t - 3.0)
    elif k == 'vrum':
        bg(cr); header(cr, ep)
        sh = 0.6 if t > 0.8 else 0
        engine_block(cr, 70, 860, 420, 590, shake=sh, t=t)
        if t > 0.8:
            for i in range(5):
                u = ((t - 0.8) * 0.8 + i / 5) % 1
                cr.set_source_rgba(0.75, 0.75, 0.8, 0.5 * (1 - u)); cr.arc(60 - u * 40, 820 - u * 300, 30 + u * 60, 0, 2 * PI); cr.fill()
            big_word(cr, "VRUMMM!", 300, 760, 110, hexc('#ff7a45'), t - 0.8, rot=-0.12)
        bx = 800 + (math.sin(t * 50) * 6 if t > 0.8 else 0); mood = 'susto' if t < 2.2 else 'triste'
        look = (-1, 0)
    elif k == 'decide':
        bg(cr); header(cr, ep)
        for i in range(14):
            a_ = i / 14 * 2 * PI + t * 0.3
            cr.set_source_rgba(1, 0.75, 0.35, 0.08); cr.move_to(CX, 1100)
            cr.arc(CX, 1100, 900, a_, a_ + 0.12); cr.close_path(); cr.fill()
        bx, bs, mood, arms = CX, 1.25, 'triste' if t < 1.4 else 'determinado', 'down' if t < 1.4 else 'fist'
    elif k == 'jornada':
        bg(cr); header(cr, ep)
        car(cr, 600, 1250, 1.15, t)
        stops = [((600 - 190 * 1.15, 1250), "freio"), ((600 + 330, 1120), "radiador"), ((640, 1060), "vela"), ((560, 1300), "?")]
        cr.set_source_rgba(1, 1, 1, 0.6); cr.set_line_width(6); cr.set_dash([4, 18]); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(150, 1420)
        for (p, _) in stops: cr.line_to(*p)
        cr.stroke(); cr.set_dash([])
        for i, (p, nm) in enumerate(stops):
            a = ease((t - 0.6 - i * 0.6) / 0.3)
            if a <= 0: continue
            cr.set_source_rgba(*hexc('#ffb454', a)); cr.arc(p[0], p[1], 20, 0, 2 * PI); cr.fill()
            font(cr, 38); e = cr.text_extents(nm)
            ly = p[1] - 50 if nm != '?' else p[1] + 95
            cr.set_source_rgba(*hexc('#1d1a2e', 0.8 * a)); rrect(cr, p[0] - e[4] / 2 - 18, ly - 40, e[4] + 36, 56, 28); cr.fill()
            cr.set_source_rgba(1, 1, 1, a); cr.move_to(p[0] - e[4] / 2, ly); cr.show_text(nm)
        bx, bs, mood, arms = 140 + 30 * ease(t / 3), 0.75, 'determinado', 'bindle'
        tilt = 0.06 * math.sin(t * 7)
    # ---- EP2 freio (vista de cima)
    elif k.startswith('f_'):
        clamp = {'f_chega': 0, 'f_pedal': ease((t - 0.8) / 1.0) * 0.3, 'f_aperta': 0.3 + 0.7 * ease((t - 0.6) / 0.8),
                 'f_calor': 1, 'f_ai': 1}[k]
        heat = {'f_calor': ease((t - 0.5) / 2.5), 'f_ai': 1.0}.get(k, 0.0)
        warm = 0.45 * heat
        bg(cr, warm); header(cr, ep)
        fluid = 1.0 if k in ('f_pedal', 'f_aperta', 'f_calor', 'f_ai') and (k != 'f_pedal' or t > 0.6) else 0.0
        brake(cr, t, clamp, heat, fluid, k)
        bx, bs = 900, 0.72; look = (-1, 0)
        if k == 'f_chega': mood = 'feliz'; arms = 'wave'
        elif k == 'f_calor': mood = 'susto' if heat > 0.6 else 'feliz'; hot = 0.5 * heat
        elif k == 'f_ai':
            mood = 'quente'; hot = 1.0; by = FLOOR - abs(math.sin(t * 9)) * 70; bx = 900 + 10 * math.sin(t * 30); arms = 'up'
    # ---- EP3 radiador
    elif k.startswith('r_'):
        bg(cr, 0.15 if k == 'r_quente' else 0); header(cr, ep)
        thermo = ease((t - 0.8) / 0.6) if k == 'r_radiador' else (1.0 if k in ('r_tampa', 'r_nao') else 0.0)
        cooling(cr, t, k, thermo)
        bx, bs = 1000, 0.6; look = (-1, -0.3)
        if k == 'r_chega': mood, arms = 'feliz', 'wave'
        elif k == 'r_quente': mood, hot = 'susto', 0.3
        elif k == 'r_bomba':
            draw_bolt = False
            loop = [(470, 870), (720, 870), (720, 1230), (470, 1230), (150, 1230), (150, 880), (470, 870)]
            px, py = along(loop, t * 0.18)
            bolt(cr, px, py + 40, 0.3, 'feliz', t, amp, tilt=t * 2, arms='up', shadow=False)
        elif k == 'r_tampa': mood, arms = 'susto', 'face'
        elif k == 'r_nao': mood, look = 'triste', (math.sin(t * 1.5), 0)
    # ---- EP4 vela
    elif k.startswith('v_'):
        bg(cr); header(cr, ep)
        ignition(cr, t, k)
        bx, bs = 900, 0.62; look = (-1, -0.4)
        if k == 'v_chega': mood, arms = 'susto', 'down'
        elif k == 'v_bum': mood = 'susto' if 1.5 < t < 2.4 else 'feliz'
        elif k == 'v_choque':
            bx, by, bs = 940, FLOOR, 0.68
            sh = max(0.0, 1 - t / 2.2)
            mood = 'choque' if sh > 0.05 else 'triste'; shock = sh; bx += math.sin(t * 60) * 12 * sh; arms = 'up' if sh > 0.05 else 'down'
            lightning(cr, 716, 1000, bx - 60, by - 280 * bs, t, hexc('#fff06a', sh), 8)
    # ---- EP5 final
    elif k.startswith('o_'):
        bg(cr, floor=k not in ('o_estrada',)); header(cr, ep)
        r = oil(cr, t, k, amp)
        if r is None: draw_bolt = False
        else:
            bx, by, bs, mood, arms, look, spin, shadow = r
    if draw_bolt:
        bolt(cr, bx, by, bs, mood, t, amp, tilt=tilt, arms=arms, look=look, hot=hot, shock=shock, spin=spin, shadow=shadow)
    if sc.get('st'): stage(cr, sc['st'], t)
    if sc.get('txt'):
        bubble(cr, "PARAFUSINHO", sc['txt'], CX, 450, 940, WHITE, INK, LAB, t - 0.25,
               tailx=max(-380, min(380, (bx - CX) * 0.8)))

def brake(cr, t, clamp, heat, fluid, k):
    DX, DW, DY0, DY1 = 540, 46, 760, 1340
    # linha de fluido do pedal até a pinça
    line = [(170, 1330), (170, 1040), (395, 1040)]
    poly(cr, line, hexc('#3a3550'), 22)
    if fluid: dots(cr, line, t, 6, 8, lambda u: hexc('#6ec6ff'), speed=0.5 if clamp < 1 else 0.05)
    # pedal
    press = clamp if k != 'f_chega' else 0
    cr.save(); cr.translate(170, 1330); cr.rotate(0.5 * press)
    cr.set_source_rgba(*hexc('#9aa3b5')); cr.rectangle(-8, 0, 16, 100); cr.fill()
    rrect(cr, -50, 90, 100, 30, 12); cr.fill(); cr.restore()
    label(cr, "pedal", 120, 1500 - 20, '#ffffff', 30, 0.8)
    label(cr, "fluido", 190, 1010, '#6ec6ff', 30)
    # disco (de cima) com riscos girando
    dc = mix(hexc('#9aa3b5'), hexc('#ff5a2a'), heat)
    if heat > 0:
        g = cairo.RadialGradient(DX, 1050, 20, DX, 1050, 420)
        g.add_color_stop_rgba(0, 1, 0.4, 0.1, 0.55 * heat); g.add_color_stop_rgba(1, 1, 0.3, 0.1, 0)
        cr.set_source(g); cr.arc(DX, 1050, 420, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*dc); rrect(cr, DX - DW / 2, DY0, DW, DY1 - DY0, 10); cr.fill()
    speed = 900 * (1 - 0.85 * clamp) if k != 'f_ai' else 60
    cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(4)
    for i in range(14):
        yy = DY0 + ((t * speed + i * 45) % (DY1 - DY0))
        cr.move_to(DX - DW / 2 + 6, yy); cr.line_to(DX + DW / 2 - 6, yy); cr.stroke()
    label(cr, "disco", DX - 40, DY1 + 50, '#ffffff', 32)
    # pinça
    gap = 70 * (1 - clamp)
    cr.set_source_rgba(*hexc('#d0453c')); rrect(cr, DX - 160, 870, 70, 340, 22); cr.fill()
    rrect(cr, DX + 90, 870, 70, 340, 22); cr.fill()
    rrect(cr, DX - 160, 830, 320, 60, 22); cr.fill()
    label(cr, "pinça", DX + 175, 860, '#ff8a80', 32)
    # pistões e pastilhas
    for sx in (-1, 1):
        px = DX + sx * (DW / 2 + 28 + gap)
        cr.set_source_rgba(*hexc('#c9cdd6'))
        x0 = DX + sx * 92; cr.rectangle(min(x0, px), 980, abs(x0 - px) + 1, 120); cr.fill()
        cr.set_source_rgba(*hexc('#2b2b33')); rrect(cr, px - 14, 930, 28, 220, 8); cr.fill()
        cr.set_source_rgba(*hexc('#ffd166')); cr.rectangle(px - 14 if sx > 0 else px + 6, 930, 8, 220); cr.fill()
    label(cr, "pastilha", DX - 330, 1190, '#ffd166', 30)
    cr.set_source_rgba(*hexc('#ffd166', 0.8)); cr.set_line_width(3); cr.move_to(DX - 210, 1180); cr.line_to(DX - DW / 2 - 40 - gap, 1120); cr.stroke()
    if k in ('f_calor', 'f_ai'):
        tv = int(40 + 300 * heat)
        cr.set_source_rgba(*hexc('#1d1a2e', 0.85)); rrect(cr, 720, 690, 300, 90, 45); cr.fill()
        text_center(cr, f"{tv} °C", 870, 752, 56, hexc('#ff7a45'))
        for i in range(4):
            u = (t * 0.7 + i / 4) % 1
            cr.set_source_rgba(1, 0.7, 0.4, 0.35 * heat * (1 - u)); cr.set_line_width(5)
            x0 = DX - 30 + i * 20; y0 = DY0 - u * 90
            cr.move_to(x0, y0); cr.curve_to(x0 + 15, y0 - 20, x0 - 15, y0 - 40, x0, y0 - 60); cr.stroke()

def cooling(cr, t, k, thermo):
    hot = hexc('#ff6a3d'); cold = hexc('#4fb6ff')
    eng_loop = [(150, 880), (470, 880), (470, 1230), (150, 1230), (150, 880)]
    top = [(470, 870), (720, 870)]
    rad = [(760, 880), (760, 1220)]
    bot = [(720, 1230), (470, 1230)]
    engine_block(cr, 90, 800, 420, 520, t=t, hot=0.35 if k == 'r_quente' else 0.15)
    poly(cr, [(510, 870), (720, 870)], hexc('#2d2f3c'), 44)
    poly(cr, [(720, 1230), (510, 1230)], hexc('#2d2f3c'), 44)
    # radiador
    cr.set_source_rgba(*hexc('#3a4a62')); rrect(cr, 700, 820, 260, 470, 18); cr.fill()
    g = cairo.LinearGradient(0, 840, 0, 1270)
    g.add_color_stop_rgba(0, *(hot[:3] + (0.55 * thermo,))); g.add_color_stop_rgba(1, *(cold[:3] + (0.55 * thermo,)))
    cr.set_source(g); rrect(cr, 712, 840, 236, 430, 12); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(4)
    for i in range(1, 14):
        cr.move_to(712 + i * 17, 845); cr.line_to(712 + i * 17, 1265); cr.stroke()
    label(cr, "radiador", 735, 1335, '#ffffff', 34)
    # ventoinha
    fa = t * (14 if thermo > 0.5 else 2)
    cr.set_source_rgba(1, 1, 1, 0.22)
    for b in range(5):
        a = fa + b * 2 * PI / 5
        cr.move_to(830, 1055); cr.arc(830, 1055, 120, a, a + 0.45); cr.close_path(); cr.fill()
    # vento
    if thermo > 0.5:
        for i in range(4):
            xx = 1080 - ((t * 300 + i * 70) % 160)
            cr.set_source_rgba(0.8, 0.9, 1, 0.5); cr.set_line_width(5)
            cr.move_to(xx, 900 + i * 90); cr.line_to(xx - 50, 900 + i * 90); cr.stroke()
    # fluxos
    cf = lambda u: hot if thermo < 0.5 else (hot if u < 0.5 else cold)
    dots(cr, eng_loop, t, 12, 11, lambda u: hot if u < 0.6 else mix(hot, cold, thermo * 0.8), speed=0.25)
    if thermo > 0:
        dots(cr, top, t, 4, 11, lambda u: hot, speed=0.8, a=thermo)
        dots(cr, rad, t, 6, 11, lambda u: mix(hot, cold, u), speed=0.5, a=thermo)
        dots(cr, bot, t, 4, 11, lambda u: cold, speed=0.8, a=thermo)
    # válvula termostática
    cr.save(); cr.translate(540, 870); cr.rotate(-PI / 2 * thermo)
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, -6, -24, 12, 48, 6); cr.fill(); cr.restore()
    label(cr, "válvula", 500, 820, '#ffd166', 28)
    # bomba
    pa = t * 6
    cr.set_source_rgba(*hexc('#3d7fd1')); cr.arc(470, 1230, 42, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(6)
    for b in range(4):
        a = pa + b * PI / 2
        cr.move_to(470, 1230); cr.line_to(470 + 32 * math.cos(a), 1230 + 32 * math.sin(a)); cr.stroke()
    label(cr, "bomba", 420, 1310, '#6ec6ff', 30)
    # temperatura
    cr.set_source_rgba(*hexc('#1d1a2e', 0.85)); rrect(cr, 150, 1080, 240, 80, 40); cr.fill()
    text_center(cr, "90 °C", 270, 1137, 50, hexc('#ff7a45'))
    if k == 'r_tampa':
        cr.set_source_rgba(*hexc('#c9cdd6')); rrect(cr, 790, 780, 80, 46, 14); cr.fill()
        for i in range(5):
            u = (t * 0.8 + i / 5) % 1
            cr.set_source_rgba(1, 1, 1, 0.5 * (1 - u)); cr.arc(830 + math.sin(u * 8 + i) * 30, 760 - u * 200, 18 + u * 40, 0, 2 * PI); cr.fill()
        a = 0.6 + 0.4 * math.sin(t * 8)
        cr.set_source_rgba(*hexc('#ff5d5d', a)); cr.move_to(620, 640); cr.line_to(700, 780); cr.line_to(540, 780); cr.close_path(); cr.fill()
        text_center(cr, "!", 620, 765, 90, hexc('#1d1a2e'))

def ignition(cr, t, k):
    # bateria
    cr.set_source_rgba(*hexc('#2d2f3c')); rrect(cr, 80, 1210, 240, 170, 18); cr.fill()
    cr.set_source_rgba(*hexc('#ff5d5d')); cr.rectangle(120, 1185, 40, 28); cr.fill()
    cr.set_source_rgba(*hexc('#9aa3b5')); cr.rectangle(240, 1185, 40, 28); cr.fill()
    text_center(cr, "12 V", 200, 1318, 60, hexc('#ffd166'))
    label(cr, "bateria", 140, 1430, '#ffffff', 30)
    # fios
    w1 = [(140, 1190), (140, 880), (430, 880)]
    w2 = [(530, 800), (700, 800), (700, 880)]
    poly(cr, w1, hexc('#3a3550'), 14); poly(cr, w2, hexc('#3a3550'), 18)
    # bobina
    cr.set_source_rgba(*hexc('#3d4f73')); rrect(cr, 420, 760, 130, 240, 26); cr.fill()
    cr.set_source_rgba(*hexc('#d28b3a')); cr.set_line_width(7)
    for i in range(9):
        cr.move_to(430, 790 + i * 22); cr.line_to(540, 798 + i * 22); cr.stroke()
    label(cr, "bobina", 425, 1050, '#ffffff', 30)
    # contador de volts
    if k == 'v_bobina':
        f = ease((t - 1.0) / 2.5); v = int(12 + f * (30000 - 12))
        txt = f"{v:,} V".replace(',', '.')
        cr.set_source_rgba(*hexc('#1d1a2e', 0.9)); rrect(cr, 340, 640, 400, 96, 48); cr.fill()
        text_center(cr, txt, 540, 708, 60, hexc('#ffd166'))
        dots(cr, w1, t, 6, 9, lambda u: hexc('#ffd166'), speed=0.7)
        if f > 0.2:
            dots(cr, w2, t, 5, 11, lambda u: hexc('#fff06a'), speed=1.2, a=f)
    # cilindro + pistão
    boom = 0.0
    if k == 'v_bum': boom = ease((t - 1.5) / 0.15) * (1 - ease((t - 2.2) / 1.2))
    py = 1260 + (60 * ease((t - 1.5) / 0.4) if k == 'v_bum' else 0)
    cr.set_source_rgba(*hexc('#2d2f3c')); cr.rectangle(560, 1120, 24, 330); cr.fill(); cr.rectangle(816, 1120, 24, 330); cr.fill()
    if k in ('v_faisca', 'v_bum'):
        cr.set_source_rgba(0.43, 0.78, 1, 0.25); cr.rectangle(584, 1140, 232, py - 1140); cr.fill()
    if boom > 0:
        cr.set_source_rgba(1, 0.55, 0.2, 0.85 * boom); cr.rectangle(584, 1140, 232, py - 1140); cr.fill()
    cr.set_source_rgba(*hexc('#9aa3b5')); rrect(cr, 590, py, 220, 120, 14); cr.fill()
    label(cr, "pistão", 650, py + 75, '#1d1a2e', 34, 0.9)
    cr.set_source_rgba(*hexc('#2d2f3c')); cr.rectangle(560, 1110, 280, 30); cr.fill()
    # vela
    cr.set_source_rgba(*hexc('#2b2b33')); rrect(cr, 684, 860, 32, 40, 8); cr.fill()
    cr.set_source_rgba(*hexc('#f2efe8')); rrect(cr, 674, 896, 52, 130, 20); cr.fill()
    cr.set_source_rgba(*hexc('#aab2c2')); rrect(cr, 664, 1020, 72, 50, 8); cr.fill()
    cr.set_source_rgba(*hexc('#8a92a3')); cr.rectangle(680, 1068, 40, 70); cr.fill()
    cr.set_source_rgba(*hexc('#c9cdd6')); cr.rectangle(694, 1136, 12, 22); cr.fill()
    cr.move_to(680, 1138); cr.line_to(680, 1180); cr.line_to(706, 1180); cr.line_to(706, 1172); cr.line_to(688, 1172); cr.line_to(688, 1138); cr.fill()
    label(cr, "vela", 740, 960, '#ffffff', 34)
    sp = 0.0
    if k == 'v_faisca': sp = 1.0 if (t % 0.9) < 0.35 and t > 0.8 else 0.0
    if k == 'v_bum': sp = 1.0 if 1.3 < t < 1.6 else 0.0
    if sp:
        g = cairo.RadialGradient(700, 1165, 4, 700, 1165, 160)
        g.add_color_stop_rgba(0, 1, 1, 0.7, 0.9); g.add_color_stop_rgba(1, 0.4, 0.8, 1, 0)
        cr.set_source(g); cr.arc(700, 1165, 160, 0, 2 * PI); cr.fill()
        lightning(cr, 700, 1158, 697, 1172, t, (1, 1, 1, 1), 5, 3)
    if k == 'v_bum' and t > 1.5:
        big_word(cr, "BUM!", 700, 1360 if False else 800 - 60, 120, hexc('#ff7a45'), t - 1.5)

def oil(cr, t, k, amp):
    if k == 'o_estrada':
        g = cairo.LinearGradient(0, 1300, 0, H)
        g.add_color_stop_rgba(0, *hexc('#2d2f3c')); g.add_color_stop_rgba(1, *hexc('#16171f'))
        cr.set_source(g); cr.rectangle(0, 1300, W, H - 1300); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.7)
        for i in range(6):
            xx = W - ((t * 900 + i * 240) % (W + 240))
            cr.rectangle(xx, 1520, 130, 16); cr.fill()
        for i in range(4):
            xx = W - ((t * 300 + i * 330) % (W + 300))
            cr.set_source_rgba(*hexc('#2f6b4f', 0.6)); cr.arc(xx, 860, 90, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*hexc('#4a3626', 0.6)); cr.rectangle(xx - 12, 860, 24, 440); cr.fill()
        yb = 1380 + math.sin(t * 20) * 3
        car(cr, 520, yb, 1.15, t, wheel_rot=t * 12)
        bolt(cr, 520, yb - 228, 0.32, 'feliz' if t < 2.6 else 'susto', t, amp, arms='wave' if t < 2.6 else 'down', shadow=False)
        if t > 2.6:
            a = 0.5 + 0.5 * math.sin(t * 10)
            oil_icon(cr, 880, 760, 1.0, hexc('#ff4d3d', a))
        return None
    if k == 'o_luz':
        cr.set_source_rgba(*hexc('#121522')); rrect(cr, 120, 640, 840, 520, 60); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.15); cr.set_line_width(10); cr.arc(360, 900, 170, 0.8 * PI, 2.2 * PI); cr.stroke()
        cr.arc(720, 900, 170, 0.8 * PI, 2.2 * PI); cr.stroke()
        a = 0.45 + 0.55 * (1 if (t % 0.8) < 0.45 else 0)
        g = cairo.RadialGradient(540, 1040, 10, 540, 1040, 200)
        g.add_color_stop_rgba(0, 1, 0.3, 0.2, 0.5 * a); g.add_color_stop_rgba(1, 1, 0.3, 0.2, 0)
        cr.set_source(g); cr.arc(540, 1040, 200, 0, 2 * PI); cr.fill()
        oil_icon(cr, 540, 1040, 1.4, hexc('#ff4d3d', a))
        for i in range(7):
            xx = 140 + i * 120 + 30 * math.sin(i * 2.1)
            drop(cr, xx, 1400 + 8 * math.sin(i), 18, hexc('#121212', ease((t - 1.6 - i * 0.12) / 0.3)))
        return (900, FLOOR + 40, 0.55, 'susto', 'face', (-0.5, 0.3), 0, True)
    # motor com cárter
    plug = 0.0; level = 1.0; leak = True
    if k == 'o_bujao': level = 1 - 0.75 * ease(t / 4)
    if k == 'o_encaixa':
        plug = ease((t - 0.3) / 2.0); leak = plug < 0.98; level = 0.25 + 0.75 * ease((t - 2.6) / 1.6)
    if k == 'o_dica': plug = 1.0; leak = False
    if k == 'o_carter': level = 0.6
    sk = 0.4 if (k == 'o_bujao' and t > 3) else 0.0
    engine_block(cr, 270, 680, 540, 470, shake=sk, t=t, hot=0.5 * sk)
    # cárter
    cr.set_source_rgba(*hexc('#3a4458')); cr.move_to(290, 1150); cr.line_to(790, 1150); cr.line_to(740, 1300)
    cr.line_to(340, 1300); cr.close_path(); cr.fill()
    cr.save(); cr.move_to(300, 1160); cr.line_to(780, 1160); cr.line_to(734, 1290); cr.line_to(346, 1290); cr.close_path(); cr.clip()
    ytop = 1290 - 130 * level
    cr.set_source_rgba(*hexc('#c48a1c', 0.9)); cr.rectangle(290, ytop, 500, 200); cr.fill()
    cr.restore()
    label(cr, "cárter", 830, 1240, '#ffffff', 34)
    if k == 'o_bujao' and t > 3:
        for i in range(4):
            lightning(cr, 400 + i * 90, 760, 430 + i * 90, 820, t + i, hexc('#fff06a', 0.8), 5, 4)
    # furo
    cr.set_source_rgba(*hexc('#0b0d14')); cr.rectangle(520, 1296, 40, 14); cr.fill()
    if k == 'o_carter':
        a = 0.5 + 0.5 * math.sin(t * 6)
        cr.set_source_rgba(*hexc('#ffb454', a)); cr.set_line_width(5); cr.arc(540, 1303, 46, 0, 2 * PI); cr.stroke()
        label(cr, "furo com rosca", 600, 1370, '#ffb454', 34)
    if leak and level > 0.05:
        for i in range(3):
            u = (t * 1.2 + i / 3) % 1
            drop(cr, 540, 1320 + u * 120, 12, hexc('#c48a1c', 1 - u))
    if k == 'o_carter':
        return (920, FLOOR + 120, 0.5, 'susto' if t < 2.5 else 'feliz', 'point', (-1, 0.4), 0, True)
    if k == 'o_bujao':
        return (860, FLOOR + 120, 0.5, 'determinado', 'fist', (-1, 0.3), 0, True)
    if k == 'o_encaixa':
        x0, y0 = 840, FLOOR + 120; x1, y1 = 540, 1292
        f = plug
        x = x0 + (x1 - x0) * min(1, f * 1.6); y = y0 + (y1 - y0) * f
        tilt = PI * ease((f - 0.35) / 0.3)
        bolt(cr, x, y, 0.5, 'feliz' if f > 0.95 else 'determinado', t, amp, tilt=tilt, arms='up' if f > 0.95 else 'down',
             spin=t * 6 if 0.6 < f < 0.98 else 0, shadow=f < 0.3)
        if f > 0.98:
            for i in range(6):
                a_ = i * PI / 3 + t
                cr.set_source_rgba(1, 0.9, 0.4, 0.8); cr.arc(540 + 90 * math.cos(a_), 1300 + 90 * math.sin(a_), 7, 0, 2 * PI); cr.fill()
        return None
    if k == 'o_dica':
        bolt(cr, 540, 1292, 0.5, 'feliz', t, amp, tilt=PI, arms='down', shadow=False)
        a = 0.5 + 0.5 * math.sin(t * 8)
        oil_icon(cr, 150, 1000, 0.75, hexc('#ff4d3d', a))
        return None
    return None

def end_card(cr, ep, t, amp):
    bg(cr); header(cr, ep)
    E = EPS[ep]
    s = ease_out_back(t / 0.45)
    cr.save(); cr.translate(CX, 600); cr.scale(max(s, 0.001), max(s, 0.001))
    if E['prox']:
        text_center(cr, "Próxima parada:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, E['prox'][0], 0, 70, 120, hexc('#ffb454'))
        text_center(cr, E['prox'][1], 0, 160, 46, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
    else:
        text_center(cr, "Ninguém sobra.", 0, -20, 96, hexc('#ffb454'))
        text_center(cr, "Todo mundo tem seu lugar.", 0, 90, 64, (1, 1, 1, 0.95))
    cr.restore()
    a = ease((t - 0.6) / 0.4)
    cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 330, 900, 660, 110, 55); cr.fill()
    text_center(cr, "Segue pra ver a jornada" if E['prox'] else "Segue o @bernchick", CX, 972, 50, hexc('#0e2a22', a))
    a2 = ease((t - 1.1) / 0.4)
    q = ("Comenta: de onde", "você acha que eu sou?") if ep < 5 else ("Comenta qual peça", "eu visito agora")
    text_center(cr, q[0], CX, 1080, 54, (1, 1, 1, a2)); text_center(cr, q[1], CX, 1150, 54, (1, 1, 1, a2))
    bolt(cr, CX, FLOOR + 10, 0.62, 'feliz', t, amp, arms='wave')

# ---------------------------------------------------------------- áudio e render
def load_voice(work, ep):
    E = EPS[ep]; parts = []; durs = []
    for i in range(len(E['cenas'])):
        v, sr = sf.read(f'{work}/ep{ep}/v{i}.wav'); durs.append(len(v) / sr)
        parts.append(v)
    D = [round(d + LEAD + TAIL, 2) for d in durs]
    tot = sum(D); track = np.zeros(int(tot * sr) + sr)
    t0 = 0
    for v, d in zip(parts, D):
        i = int((t0 + LEAD) * sr); track[i:i + len(v)] += v; t0 += d
    sf.write(f'{work}/ep{ep}/voz.wav', track[:int(tot * sr)], sr)
    hop = sr // FPS; n = int(tot * FPS)
    rms = np.array([np.sqrt(np.mean(track[j * hop:(j + 1) * hop] ** 2)) for j in range(n)])
    ref = np.percentile(rms[rms > 1e-4], 90) if np.any(rms > 1e-4) else 1
    amp = np.clip(rms / ref, 0, 1)
    amp = np.convolve(amp, [0.25, 0.5, 0.25], mode='same')
    return D, amp

def main():
    ep, mode, work = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    E = EPS[ep]; D, amp = load_voice(work, ep)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    starts = np.cumsum([0] + D[:-1])
    if mode == 'stills':
        times = [float(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
        for i, sc in enumerate(E['cenas']):
            for j, tt in enumerate(times or [D[i] * 0.6]):
                tt = min(tt, D[i] - 0.05)
                fi = min(len(amp) - 1, int((starts[i] + tt) * FPS))
                scene(cr, ep, sc, tt, amp[fi], D[i]); surf.write_to_png(f'{work}/ep{ep}/still{i}_{j}.png')
        return
    out = f'{work}/ep{ep}/video.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast',
                          '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    fi = 0
    for i, sc in enumerate(E['cenas']):
        for f in range(int(round(D[i] * FPS))):
            scene(cr, ep, sc, f / FPS, amp[min(fi, len(amp) - 1)], D[i]); fi += 1
            surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() != 0: sys.exit('ffmpeg failed')
    json.dump(D, open(f'{work}/ep{ep}/D.json', 'w'))

if __name__ == '__main__':
    main()
