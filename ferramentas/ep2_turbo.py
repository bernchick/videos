import cairocffi as cairo, math, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg, face, RND)

CX = W / 2
TY = 1120                 # altura do eixo do turbo
TX, KX = 300, 780         # centro da turbina (quente) e do compressor (frio)
RH, RW = 165, 112         # raio da carcaça e da roda
MOT = (450, 690, 180, 110)  # bloco do motor
PIPE = '#3a3550'

def header(cr):
    font(cr, 38)
    txt = "SEU CARRO, SE ELE FALASSE  •  EP. 2"
    e = cr.text_extents(txt)
    bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

def poly(cr, pts, col, w=46):
    cr.set_source_rgba(*hexc(col)); cr.set_line_width(w)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.stroke()

def along(pts, u):
    segs = [(pts[i], pts[i + 1], math.dist(pts[i], pts[i + 1])) for i in range(len(pts) - 1)]
    tot = sum(s[2] for s in segs); d = u * tot
    for a, b, l in segs:
        if d <= l:
            f = d / l if l else 0
            return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        d -= l
    return pts[-1]

def flow(cr, pts, t, amt, col, n=7, r=12, speed=1.2, colfn=None):
    if amt <= 0: return
    for i in range(n):
        u = ((t * speed) + i / n) % 1.0
        x, y = along(pts, u)
        c = colfn(u) if colfn else col
        cr.set_source_rgba(*hexc(c, 0.9 * amt)); cr.arc(x, y, r, 0, 2 * PI); cr.fill()

EXH_IN = [(MOT[0], 745), (TX, 745), (TX, TY - RH)]
EXH_OUT = [(TX, TY + RH), (TX, 1440), (-40, 1440)]
BYPASS = [(TX, 860), (95, 860), (95, 1440), (TX - 60, 1440)]
AIR_IN = [(W + 40, TY), (KX + RH, TY)]
AIR_OUT = [(KX, TY - RH), (KX, 745), (MOT[0] + MOT[2], 745)]
IC = (705, 790, 150, 120)   # intercooler no caminho do ar

def volute(cr, cx, cy, col, mirror=1):
    cr.set_source_rgba(*hexc(col))
    cr.new_path()
    for k in range(73):
        a = k / 72 * 2 * PI
        r = RH - 28 + 36 * (k / 72)
        x = cx + mirror * r * math.cos(a - PI / 2); y = cy + r * math.sin(a - PI / 2)
        if k == 0: cr.move_to(x, y)
        else: cr.line_to(x, y)
    cr.close_path(); cr.fill()

def wheel(cr, cx, cy, ang, col, hub, blur=0.0):
    cr.set_source_rgba(*hexc('#120f20')); cr.arc(cx, cy, RW + 10, 0, 2 * PI); cr.fill()
    if blur > 0:
        cr.set_source_rgba(*hexc(col, 0.35 * blur)); cr.arc(cx, cy, RW, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc(col, 1 - 0.55 * blur)); cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for b in range(9):
        a = ang + b * 2 * PI / 9
        cr.move_to(cx + 30 * math.cos(a), cy + 30 * math.sin(a))
        cr.curve_to(cx + 70 * math.cos(a + 0.15), cy + 70 * math.sin(a + 0.15),
                    cx + 95 * math.cos(a + 0.45), cy + 95 * math.sin(a + 0.45),
                    cx + RW * math.cos(a + 0.7), cy + RW * math.sin(a + 0.7))
        cr.stroke()
    cr.set_source_rgba(*hexc(hub)); cr.arc(cx, cy, 30, 0, 2 * PI); cr.fill()

def gauge(cr, x, y, val, t):
    cr.set_source_rgba(*hexc('#2b2640')); cr.arc(x, y, 78, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#ff5d5d')); cr.set_line_width(12)
    cr.arc(x, y, 62, PI * 0.75 + PI * 1.5 * 0.78, PI * 2.25); cr.stroke()
    a = PI * 0.75 + PI * 1.5 * max(0, min(1, val)) + math.sin(t * 40) * 0.03 * (val > 0.78)
    cr.set_source_rgba(1, 1, 1, 1); cr.set_line_width(7)
    cr.move_to(x, y); cr.line_to(x + 58 * math.cos(a), y + 58 * math.sin(a)); cr.stroke()
    cr.arc(x, y, 9, 0, 2 * PI); cr.fill()
    font(cr, 24); cr.set_source_rgba(1, 1, 1, 0.7); cr.move_to(x - 42, y + 108); cr.show_text("pressão")

def turbo(cr, t, spin=1.0, exh=0.0, air=0.0, cool=0.0, ic_on=False, wg=0.0, mood='calmo', shake=0.0,
          heat=0.6, press=None, ang=None):
    sx = math.sin(t * 60) * shake * 10
    cr.save(); cr.translate(sx, math.cos(t * 53) * shake * 6)
    # motor
    x, y, w, h = MOT
    cr.set_source_rgba(*hexc('#2b2640')); rrect(cr, x, y, w, h, 20); cr.fill()
    font(cr, 34); cr.set_source_rgba(1, 1, 1, 0.75); cr.move_to(x + 42, y + 68); cr.show_text("motor")
    # tubos
    poly(cr, EXH_IN, PIPE); poly(cr, EXH_OUT, PIPE); poly(cr, BYPASS, '#2e2a42', 34)
    poly(cr, AIR_IN, PIPE); poly(cr, AIR_OUT, PIPE)
    font(cr, 28)
    cr.set_source_rgba(*hexc('#ff9f6b')); cr.move_to(150, 710); cr.show_text("gás do escape")
    cr.set_source_rgba(*hexc('#b9b6c6')); cr.move_to(20, 1500); cr.show_text("escapamento")
    cr.set_source_rgba(*hexc('#6ec6ff')); cr.move_to(985, 1075); cr.show_text("ar")
    cr.set_source_rgba(*hexc('#6ec6ff')); cr.move_to(870, 710); cr.show_text("pro motor")
    # wastegate (aba no início do desvio)
    cr.save(); cr.translate(TX - 22, 860); cr.rotate(-PI / 2 * wg)
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, -6, -26, 12, 52, 6); cr.fill(); cr.restore()
    font(cr, 26); cr.set_source_rgba(*hexc('#ffd166', 0.85)); cr.move_to(110, 840); cr.show_text("wastegate")
    # fluxos
    hot = lambda u: '#ff8a3d'
    flow(cr, EXH_IN, t, exh, '#ff8a3d', r=13)
    flow(cr, EXH_OUT, t, exh * (1 - 0.6 * wg), '#9a97a8', r=14)
    flow(cr, BYPASS, t + 0.3, wg, '#ff8a3d', n=8, r=11, speed=1.5)
    flow(cr, AIR_IN, t, air, '#6ec6ff', n=4, r=11)
    if ic_on:
        cf = lambda u: '#ff9f6b' if u < 0.38 else '#6ec6ff'
    else:
        cf = lambda u: '#ffb38a' if cool <= 0 else '#6ec6ff'
    flow(cr, AIR_OUT, t, air, '#6ec6ff', n=8, r=12, speed=1.5, colfn=cf)
    # intercooler
    ix, iy, iw, ih = IC
    a = 1.0 if ic_on else 0.55
    cr.set_source_rgba(*hexc('#2f6f8f', a)); rrect(cr, ix, iy, iw, ih, 14); cr.fill()
    cr.set_source_rgba(*hexc('#bfe8ff', 0.6 * a)); cr.set_line_width(4)
    for k in range(1, 8):
        cr.move_to(ix + 10, iy + k * ih / 8); cr.line_to(ix + iw - 10, iy + k * ih / 8); cr.stroke()
    font(cr, 26); cr.set_source_rgba(*hexc('#bfe8ff', a)); cr.move_to(ix + iw + 14, iy + 70); cr.show_text("intercooler")
    if ic_on:
        for k in range(3):
            fx = ix - 30 - ((t * 120 + k * 40) % 90)
            cr.set_source_rgba(*hexc('#bfe8ff', 0.5)); cr.set_line_width(5)
            cr.move_to(fx, iy + 30 + k * 30); cr.line_to(fx - 22, iy + 30 + k * 30); cr.stroke()
    # carcaças
    volute(cr, TX, TY, '#5a2e3c' if heat > 0.5 else '#4a3a55', -1)
    volute(cr, KX, TY, '#3d4f73', 1)
    if heat > 0:
        g = cairo.RadialGradient(TX, TY, 40, TX, TY, RH + 30)
        g.add_color_stop_rgba(0, 1, 0.45, 0.15, 0.0); g.add_color_stop_rgba(1, 1, 0.35, 0.1, 0.35 * heat)
        cr.set_source(g); cr.arc(TX, TY, RH + 30, 0, 2 * PI); cr.fill()
    if ang is None: ang = t * 7 * spin
    blur = max(0.0, min(1.0, (spin - 1.2) / 2))
    wheel(cr, TX, TY, -ang, '#ff9f6b', '#5a2e3c', blur)
    wheel(cr, KX, TY, ang, '#cfe9ff', '#3d4f73', blur)
    font(cr, 28); cr.set_source_rgba(1, 1, 1, 0.65)
    cr.move_to(TX - 60, TY + RH + 52); cr.show_text("turbina")
    cr.move_to(KX + 40, TY + RH + 52); cr.show_text("compressor")
    # eixo + corpo central com rosto
    cr.set_source_rgba(*hexc('#c9c4d8')); cr.rectangle(TX, TY - 9, KX - TX, 18); cr.fill()
    cr.set_source_rgba(*hexc('#ece8f5')); rrect(cr, CX - 105, TY - 120, 210, 240, 40); cr.fill()
    cr.set_source_rgba(*hexc('#b9b4cc'))
    for k in (-90, 78): cr.rectangle(CX - 105, TY + k, 210, 10); cr.fill()
    face(cr, CX - 0, TY + 4, mood, t)
    if press is not None: gauge(cr, 992, 1445, press, t)
    cr.restore()

def stage(cr, n, name, col, t):
    a = ease(t / 0.3)
    font(cr, 64)
    txt = f"{n}/4  {name}"
    e = cr.text_extents(txt)
    bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1570, bw, 100, 50); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1643); cr.show_text(txt)

TUR = (hexc('#ffffff'), hexc('#1d1a2e'), hexc('#ff8a3d'))

VOICE = [4.74, 6.81, 7.42, 6.53, 7.70, 9.58, 5.21]
D = [round(v + 0.8, 2) for v in VOICE]
WG_T = 3.0

SCENES = [
    dict(d=D[0], kind='hook'),
    dict(d=D[1], n=1, name='TURBINA', col='#ff8a3d', kind='s1',
         txt="Pego a fumaça quente que o motor ia jogar fora e uso pra girar a turbina."),
    dict(d=D[2], n=2, name='COMPRESSOR', col='#6ec6ff', kind='s2',
         txt="No mesmo eixo, o compressor empurra ar com pressão pro motor. Mais ar = mais força."),
    dict(d=D[3], n=3, name='INTERCOOLER', col='#7CF5C4', kind='s3',
         txt="Ar espremido esquenta. O intercooler esfria: ar frio é mais denso."),
    dict(d=D[4], n=4, name='WASTEGATE', col='#ffd166', kind='s4', warm=0.3,
         txt="Passou do limite? A wastegate abre e desvia o gás. Senão o motor sofre."),
    dict(d=D[5], kind='fast'),
    dict(d=D[6], kind='end'),
]

def frame(cr, sc, t):
    k = sc.get('kind')
    if k == 'hook':
        bg(cr); header(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 370); cr.scale(s, s)
        text_center(cr, "O pistão disse que", 0, -40, 66, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "eu sou doido.", 0, 50, 72, (1, 1, 1, 1))
        cr.restore()
        a = ease((t - 2.4) / 0.35)
        cr.save(); cr.translate(CX, 560); s2 = ease_out_back((t - 2.4) / 0.45) if t > 2.4 else 0
        cr.scale(max(s2, 0.001), max(s2, 0.001))
        text_center(cr, "DOIDO NÃO. EFICIENTE.", 0, 0, 72, hexc('#ffd166', a))
        cr.restore()
        turbo(cr, t, spin=0.4, exh=0.3, air=0.3, heat=0.3, mood='calmo' if t < 2.4 else 'forca')
        return
    if k == 'fast':
        bg(cr, 0.2); header(cr)
        sp = 1 + 3 * ease(t / 1.2)
        ang = 7 * (t + 1.5 * max(0, t - 0.0) ** 1.6)
        turbo(cr, t, spin=sp, exh=1, air=1, heat=1, mood='tonto', shake=0.2 if t < 6 else 0.05, ang=ang * 2,
              ic_on=True)
        bubble(cr, "TURBO", "Giro a +100.000 rpm. Acelerou forte? Deixa em lenta antes de desligar.",
               CX, 430, 900, *TUR, t - 0.4)
        a = ease((t - 0.2) / 0.3)
        cr.set_source_rgba(*hexc('#ffd166', a)); rrect(cr, CX - 270, 1570, 540, 100, 50); cr.fill()
        text_center(cr, "100.000 RPM!", CX, 1643, 60, hexc('#1d1a2e', a))
        return
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 640); cr.scale(s, s)
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "O CÂMBIO", 0, 70, 130, hexc('#ffd166'))
        text_center(cr, "(ele tem marcha pra tudo)", 0, 160, 50, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 1000, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 1072, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta qual peça", CX, 1260, 56, (1, 1, 1, a2))
        text_center(cr, "você quer ver depois", CX, 1330, 56, (1, 1, 1, a2))
        return
    bg(cr, sc.get('warm', 0.0)); header(cr)
    p = ease((t - 0.3) / 2.0)
    if k == 's1':
        turbo(cr, t, spin=0.3 + 1.0 * p, exh=1, air=0.2 * p, heat=0.3 + 0.7 * p, mood='forca' if p < 0.6 else 'calmo')
    elif k == 's2':
        turbo(cr, t, spin=1.3, exh=1, air=1, heat=1, mood='alivio', cool=0)
    elif k == 's3':
        on = t > 1.2
        turbo(cr, t, spin=1.3, exh=1, air=1, heat=1, ic_on=on, mood='calmo' if on else 'forca')
    elif k == 's4':
        pr = min(0.95, 0.45 + 0.5 * ease(t / WG_T)) if t < WG_T else 0.95 - 0.3 * ease((t - WG_T) / 1.0)
        wg = ease((t - WG_T) / 0.4)
        mood = 'susto' if WG_T - 1.2 < t < WG_T + 0.4 else ('alivio' if t >= WG_T + 0.4 else 'forca')
        shake = 0.5 * max(0, 1 - abs(t - WG_T + 0.4) / 0.9)
        turbo(cr, t, spin=1.5, exh=1, air=1, heat=1, ic_on=True, wg=wg, mood=mood, shake=shake, press=pr)
    stage(cr, sc['n'], sc['name'], sc['col'], t)
    bubble(cr, "TURBO", sc['txt'], CX, 410, 900, *TUR, t - 0.5)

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
    os.makedirs('tur', exist_ok=True)
    if sys.argv[1] == 'stills':
        for i, (si, tt) in enumerate([(0, 3.0), (1, 3.0), (3, 3.0), (4, 3.2), (5, 3.0), (6, 2.5)]):
            render_scene(SCENES[si], f'tur/still{i}.png', only_t=tt)
    else:
        with open('tur/list.txt', 'w') as f:
            for i, sc in enumerate(SCENES):
                render_scene(sc, f'tur/scene{i}.mp4')
                f.write(f"file 'scene{i}.mp4'\n")
