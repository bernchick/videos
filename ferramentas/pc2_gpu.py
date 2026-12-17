# "Seu PC, se ele falasse" Ep. 2: a placa de vídeo. Uso: python3 pc2_gpu.py stills|render WORKDIR
import cairocffi as cairo, math, subprocess, sys, os, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg)

WORK = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/gpu'
CX = W / 2
INK = hexc('#1d1a2e')
MX, MY, MW, MH = 180, 690, 720, 405          # tela do monitor
KX, KY, KW, KH = 90, 1185, 880, 255          # placa de vídeo
FAN = [(KX + 190, KY + KH / 2), (KX + KW - 190, KY + KH / 2)]
FR = 108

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
    txt = "SEU PC, SE ELE FALASSE  •  EP. 2"
    e = cr.text_extents(txt)
    bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*INK); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

def face(cr, cx, cy, mood, t, mouth, s=1.0):
    cr.save(); cr.translate(cx, cy); cr.scale(s, s)
    cr.set_source_rgba(*INK); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    blink = (t % 3.1) < 0.1
    ex, ey = 38, -18
    if mood in ('calmo', 'feliz', 'diva'):
        for sg in (-1, 1):
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(sg * ex, ey, 18, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*INK)
            if blink: cr.move_to(sg * ex - 12, ey); cr.line_to(sg * ex + 12, ey); cr.stroke()
            else: cr.arc(sg * ex + 3, ey + 2, 9, 0, 2 * PI); cr.fill()
            if mood == 'diva':   # cílios
                for k in (-1, 0, 1):
                    cr.move_to(sg * ex + k * 9, ey - 18); cr.line_to(sg * ex + k * 13, ey - 30); cr.stroke()
    elif mood == 'esforco':
        for sg in (-1, 1):
            cr.move_to(sg * ex - sg * 14, ey - 12); cr.line_to(sg * ex + sg * 8, ey); cr.line_to(sg * ex - sg * 14, ey + 12); cr.stroke()
    elif mood == 'susto':
        for sg in (-1, 1):
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(sg * ex, ey, 22, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*INK); cr.arc(sg * ex, ey, 5, 0, 2 * PI); cr.fill()
    elif mood == 'tonto':
        for sg in (-1, 1):
            for k in range(3):
                cr.new_sub_path(); cr.arc(sg * ex, ey, 4 + k * 5, t * 8, t * 8 + 4.5); cr.stroke()
    elif mood == 'marra':
        for sg in (-1, 1):
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(sg * ex, ey, 18, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*INK); cr.arc(sg * ex + 6, ey + 3, 9, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*hexc('#ece8f5')); cr.rectangle(sg * ex - 22, ey - 24, 44, 17); cr.fill()
            cr.set_source_rgba(*INK); cr.move_to(sg * ex - 19, ey - 7); cr.line_to(sg * ex + 19, ey - 7); cr.stroke()
    elif mood == 'alivio':
        for sg in (-1, 1):
            cr.new_sub_path(); cr.arc(sg * ex, ey + 4, 13, PI, 2 * PI); cr.stroke()
    m = max(0.0, min(1.0, mouth)); my = 32
    if m > 0.08:
        cr.set_source_rgba(*hexc('#5a1630'))
        cr.save(); cr.translate(0, my); cr.scale(1, 0.25 + 0.75 * m); cr.arc(0, 0, 23, 0, 2 * PI); cr.restore(); cr.fill()
        cr.set_source_rgba(*hexc('#ff7a90')); cr.save(); cr.translate(0, my + 8 * m); cr.scale(1, 0.4); cr.arc(0, 0, 11, 0, PI); cr.restore(); cr.fill()
    elif mood == 'susto':
        cr.arc(0, my, 10, 0, 2 * PI); cr.fill()
    elif mood in ('esforco', 'tonto'):
        cr.move_to(-20, my); cr.line_to(20, my); cr.stroke()
    else:
        cr.new_sub_path(); cr.arc(0, my - 14, 22, 0.2 * PI, 0.8 * PI); cr.stroke()
    cr.restore()

# ---------- monitor e jogo ----------
def ground_y(x):
    return MY + MH - 70 + 10 * math.sin(x / 90)

def game(cr, scroll, t, dim=0.0):
    cr.save(); rrect(cr, MX, MY, MW, MH, 12); cr.clip()
    g = cairo.LinearGradient(0, MY, 0, MY + MH)
    g.add_color_stop_rgba(0, *hexc('#3b2a7a')); g.add_color_stop_rgba(1, *hexc('#ff8a6a'))
    cr.set_source(g); cr.paint()
    cr.set_source_rgba(*hexc('#ffd166')); cr.arc(MX + 560, MY + 120, 50, 0, 2 * PI); cr.fill()
    for layer, (col, amp, base, par) in enumerate((('#5b3f8f', 70, 230, 0.3), ('#2f2457', 50, 280, 0.6))):
        cr.set_source_rgba(*hexc(col)); cr.move_to(MX, MY + MH)
        for x in range(0, MW + 20, 20):
            xx = x + scroll * par
            cr.line_to(MX + x, MY + base - amp * abs(math.sin(xx / 140)) - 20 * math.sin(xx / 47))
        cr.line_to(MX + MW, MY + MH); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc('#2f9d62')); cr.move_to(MX, MY + MH)
    for x in range(0, MW + 20, 20): cr.line_to(MX + x, ground_y(x + scroll))
    cr.line_to(MX + MW, MY + MH); cr.close_path(); cr.fill()
    # moedinhas
    for k in range(6):
        x = (k * 170 - scroll) % (MW + 100) - 50
        cr.set_source_rgba(*hexc('#ffd166')); cr.arc(MX + x, MY + 250, 12, 0, 2 * PI); cr.fill()
    # bonequinho pulando
    hx = MX + 200; jump = abs(math.sin(scroll / 120)) * 80
    hy = ground_y(200 + scroll) - 46 - jump
    cr.set_source_rgba(*hexc('#7CF5C4')); rrect(cr, hx - 22, hy, 44, 44, 10); cr.fill()
    cr.set_source_rgba(*INK); cr.arc(hx + 8, hy + 16, 5, 0, 2 * PI); cr.fill()
    if dim > 0:
        cr.set_source_rgba(0, 0, 0, dim); cr.paint()
    cr.restore()

def monitor(cr):
    cr.set_source_rgba(0, 0, 0, 0.35); rrect(cr, MX - 22 + 8, MY - 22 + 14, MW + 44, MH + 44, 26); cr.fill()
    cr.set_source_rgba(*hexc('#2b2640')); rrect(cr, MX - 22, MY - 22, MW + 44, MH + 44, 26); cr.fill()
    cr.set_source_rgba(*hexc('#2b2640')); cr.rectangle(CX - 30, MY + MH + 22, 60, 30); cr.fill()
    rrect(cr, CX - 140, MY + MH + 48, 280, 22, 11); cr.fill()

def hud(cr, txt, x, y, col, a=1.0, size=34, right=False):
    if a <= 0: return
    font(cr, size); e = cr.text_extents(txt)
    if right: x -= e[4] + 30
    cr.set_source_rgba(0, 0, 0, 0.55 * a); rrect(cr, x, y - size - 6, e[4] + 30, size + 22, 10); cr.fill()
    cr.set_source_rgba(*hexc(col, a)); cr.move_to(x + 15, y + 4); cr.show_text(txt)

# ---------- a placa de vídeo ----------
def fan(cr, x, y, ang, speed, dust):
    cr.set_source_rgba(*hexc('#15131f')); cr.arc(x, y, FR + 10, 0, 2 * PI); cr.fill()
    blur = min(1.0, speed / 25)
    cr.set_source_rgba(*hexc('#8f89a8', 0.25 * blur)); cr.arc(x, y, FR - 4, 0, 2 * PI); cr.fill()
    for k in range(7):
        a = ang + k * 2 * PI / 7
        cr.save(); cr.translate(x, y); cr.rotate(a)
        cr.set_source_rgba(*hexc('#5b5575', 1 - 0.6 * blur))
        cr.move_to(16, -8); cr.curve_to(55, -40, 90, -30, FR - 6, -4); cr.curve_to(90, 14, 50, 14, 16, 10); cr.close_path(); cr.fill()
        cr.restore()
    cr.set_source_rgba(*hexc('#3a3550')); cr.arc(x, y, 26, 0, 2 * PI); cr.fill()
    if dust > 0:
        for k in range(26):
            r = 30 + ((k * 37) % 70); th = k * 2.4
            cr.set_source_rgba(*hexc('#b8a98a', 0.85 * dust)); cr.arc(x + r * math.cos(th), y + r * math.sin(th), 5 + k % 4, 0, 2 * PI); cr.fill()

def temp_pill(cr, temp, a=1.0):
    col = '#7CF5C4' if temp < 72 else ('#ffd166' if temp < 80 else '#ff5d5d')
    font(cr, 34); txt = f"GPU {int(round(temp))}°C"; e = cr.text_extents(txt)
    x = KX + KW - e[4] - 40; y = KY - 70
    cr.set_source_rgba(*hexc('#120f20', 0.9 * a)); rrect(cr, x, y, e[4] + 40, 54, 27); cr.fill()
    cr.set_source_rgba(*hexc(col, a)); cr.move_to(x + 20, y + 40); cr.show_text(txt)

def card(cr, t, mood, mouth, ang, speed, temp=62, dust=0.0, shake=0.0, crown=0.0, sweat=0.0, heat=0.0):
    sx = math.sin(t * 60) * shake * 8; sy = math.cos(t * 47) * shake * 4
    cr.save(); cr.translate(sx, sy)
    # suporte e conector PCIe
    cr.set_source_rgba(*hexc('#c9c4d8')); rrect(cr, KX + KW - 4, KY - 20, 26, KH + 70, 6); cr.fill()
    cr.set_source_rgba(*hexc('#e8b84a'))
    for j in range(26):
        x = KX + 140 + j * 18
        if j == 6: continue
        cr.rectangle(x, KY + KH - 4, 11, 34); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.35); rrect(cr, KX + 8, KY + 14, KW, KH, 26); cr.fill()
    cr.set_source_rgba(*hexc('#2b2640')); rrect(cr, KX, KY, KW, KH, 26); cr.fill()
    if heat > 0:
        cr.set_source_rgba(*hexc('#ff5d5d', 0.35 * heat)); rrect(cr, KX, KY, KW, KH, 26); cr.fill()
    # fita RGB (diva)
    for j in range(44):
        hcol = (j / 44 + t * 0.4) % 1.0
        r = 0.5 + 0.5 * math.cos(2 * PI * hcol); g = 0.5 + 0.5 * math.cos(2 * PI * (hcol - 1 / 3)); b = 0.5 + 0.5 * math.cos(2 * PI * (hcol - 2 / 3))
        cr.set_source_rgba(r, g, b, 0.95); cr.rectangle(KX + 30 + j * 19.4, KY + 10, 16, 10); cr.fill()
    for i, (x, y) in enumerate(FAN):
        fan(cr, x, y, ang * (1 if i == 0 else -1), speed, dust)
    # placa central com rosto
    cr.set_source_rgba(*hexc('#ece8f5')); rrect(cr, CX - 125, KY + 38, 230, 190, 30); cr.fill()
    face(cr, CX - 10, KY + 130, mood, t, mouth)
    if sweat > 0:
        for k, (dx, ph) in enumerate(((-150, 0.0), (130, 0.45))):
            yy = KY + 30 + ((t * 0.9 + ph) % 1.0) * 90
            cr.set_source_rgba(*hexc('#8fd3ff', sweat * 0.9))
            cr.move_to(CX + dx, yy - 20); cr.curve_to(CX + dx + 16, yy, CX + dx + 12, yy + 16, CX + dx, yy + 16)
            cr.curve_to(CX + dx - 12, yy + 16, CX + dx - 16, yy, CX + dx, yy - 20); cr.fill()
    if crown > 0:
        s = ease_out_back(crown)
        cr.save(); cr.translate(CX - 10, KY + 30); cr.scale(s, s)
        cr.set_source_rgba(*hexc('#ffd166'))
        cr.move_to(-60, 0); cr.line_to(-70, -70); cr.line_to(-30, -35); cr.line_to(0, -85); cr.line_to(30, -35); cr.line_to(70, -70); cr.line_to(60, 0); cr.close_path(); cr.fill()
        cr.set_source_rgba(*hexc('#ff5d7a')); cr.arc(0, -22, 10, 0, 2 * PI); cr.fill()
        cr.restore()
        for k in range(5):
            ph = (t * 0.8 + k * 0.21) % 1.0
            x = KX + 80 + k * 180; y = KY - 30 - 40 * math.sin(k * 1.7)
            sz = 18 * math.sin(PI * ph) * crown
            cr.set_source_rgba(*hexc('#ffffff', 0.9))
            cr.move_to(x, y - sz); cr.line_to(x + sz * 0.3, y - sz * 0.3); cr.line_to(x + sz, y); cr.line_to(x + sz * 0.3, y + sz * 0.3)
            cr.line_to(x, y + sz); cr.line_to(x - sz * 0.3, y + sz * 0.3); cr.line_to(x - sz, y); cr.line_to(x - sz * 0.3, y - sz * 0.3); cr.close_path(); cr.fill()
    if speed > 30:   # helicóptero
        a = min(1, (speed - 30) / 20)
        cr.set_source_rgba(1, 1, 1, 0.5 * a); cr.set_line_width(5)
        for (x, y) in FAN:
            for k in range(3):
                r = FR + 24 + k * 16 + 6 * math.sin(t * 30 + k)
                cr.new_sub_path(); cr.arc(x, y, r, -PI * 0.85 + k * 0.2, -PI * 0.55 + k * 0.2); cr.stroke()
    cr.restore()
    temp_pill(cr, temp)

def stage(cr, n, name, col, t):
    a = ease(t / 0.3)
    font(cr, 58)
    txt = f"{n}/4  {name}" if n else name
    e = cr.text_extents(txt)
    bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1600, bw, 96, 48); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1668); cr.show_text(txt)

def tag(cr, txt, x, y, col, a, size=40):
    if a <= 0: return
    font(cr, size); e = cr.text_extents(txt)
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, x - e[4] / 2 - 24, y - size - 10, e[4] + 48, size + 30, (size + 30) / 2); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(x - e[4] / 2, y + 6); cr.show_text(txt)

GPUC = (hexc('#ffffff'), hexc('#1d1a2e'), hexc('#ff5d7a'))
RNG = np.random.default_rng(5)
TILE_DELAY = RNG.random((9, 16)) * 0.35

SCENES = [
    dict(i=0, kind='hook'),
    dict(i=1, n=1, name='MILHARES DE NÚCLEOS', col='#6ec6ff', kind='s1',
         txt="O processador tem poucos núcleos espertos. Eu tenho milhares, pintando a tela ao mesmo tempo."),
    dict(i=2, n=2, name='60 QUADROS POR SEGUNDO', col='#7CF5C4', kind='s2',
         txt="2 milhões de pixels, 60 vezes por segundo. Piscou, fiz uns 10."),
    dict(i=3, n=3, name='TUDO NO ULTRA', col='#ff8a3d', kind='s3', warm=0.35,
         txt="Ultra + 4K = 4x mais pixels. Eu esquento e o FPS despenca."),
    dict(i=4, n=4, name='VRAM LOTADA', col='#ff5d7a', kind='s4', warm=0.2,
         txt="Minha memória, a VRAM, guarda as texturas. Não coube? O jogo engasga."),
    dict(i=5, kind='fast'),
    dict(i=6, kind='end'),
]
for sc in SCENES: sc['d'] = D[sc['i']]

def frame(cr, sc, t):
    k = sc['kind']; i = sc['i']; m = mouth_at(i, t)
    if k == 'hook':
        bg(cr); header(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 380); cr.scale(s, s)
        text_center(cr, "Eu sou a placa de vídeo.", 0, -30, 64, (1, 1, 1, 0.92), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        a = ease((t - 1.9) / 0.3); s2 = max(ease_out_back((t - 1.9) / 0.45), 0.001) if t > 1.9 else 0.001
        cr.save(); cr.translate(CX, 510); cr.scale(s2, s2)
        text_center(cr, "A DIVA DA CASA.", 0, 0, 88, hexc('#ffd166', a))
        cr.restore()
        monitor(cr); game(cr, t * 160, t)
        card(cr, t, 'diva' if t > 1.9 else 'calmo', m, t * 4, 4, 58, crown=ease((t - 1.9) / 0.5))
        return
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 640); cr.scale(s, s)
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "O PROCESSADOR", 0, 60, 100, hexc('#ffd166'))
        text_center(cr, "(o chefe que acha que manda)", 0, 150, 48, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 1000, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 1072, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta: você joga", CX, 1260, 56, (1, 1, 1, a2))
        text_center(cr, "no ultra ou no mínimo?", CX, 1330, 56, (1, 1, 1, a2))
        return
    bg(cr, sc.get('warm', 0.0)); header(cr); monitor(cr)
    if k == 's1':
        game(cr, t * 160, t)
        cr.save(); rrect(cr, MX, MY, MW, MH, 12); cr.clip()
        tw, th = MW / 16, MH / 9
        for r in range(9):
            for c in range(16):
                # todos os blocos vão sendo pintados juntos, em paralelo
                p = ease((t - 1.6 - TILE_DELAY[r, c]) / 0.6) if t < 6 else 1
                cover = (1 - p) if t > 1.6 else 1.0
                if t < 1.0: cover = 1.0
                if cover > 0:
                    cr.set_source_rgba(*hexc('#120f20', cover)); cr.rectangle(MX + c * tw, MY + r * th, tw + 1, th + 1); cr.fill()
                if 1.4 < t < 3.2:
                    cr.set_source_rgba(*hexc('#7CF5C4', 0.6 * (1 - p))); cr.rectangle(MX + c * tw + 4, MY + r * th + 4, 6, 6); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.18 * (1 - ease((t - 3.4) / 0.6))); cr.set_line_width(2)
        for c in range(1, 16): cr.move_to(MX + c * tw, MY); cr.line_to(MX + c * tw, MY + MH); cr.stroke()
        for r in range(1, 9): cr.move_to(MX, MY + r * th); cr.line_to(MX + MW, MY + r * th); cr.stroke()
        cr.restore()
        hud(cr, "CPU: 8 núcleos", MX + 20, MY + 60, '#6ec6ff', ease((t - 0.5) / 0.3))
        hud(cr, "GPU: milhares", MX + MW - 20, MY + 60, '#7CF5C4', ease((t - 1.4) / 0.3), right=True)
        card(cr, t, 'feliz' if t > 3.4 else 'calmo', m, t * 6 + (t > 1.4) * (t - 1.4) * 4, 8, 62 + 6 * ease((t - 1.4) / 2))
    elif k == 's2':
        game(cr, t * 220, t)
        hud(cr, "60 FPS", MX + MW - 20, MY + 60, '#7CF5C4', ease((t - 0.4) / 0.3), right=True)
        q = int(max(0, t - 0.8) * 60)
        hud(cr, f"quadros: {q}", MX + 20, MY + 60, '#ffffff', ease((t - 0.8) / 0.3))
        hud(cr, "1920 x 1080 = 2 milhões de pixels", MX + 20, MY + MH - 24, '#ffd166', ease((t - 1.2) / 0.3), 30)
        if t > 5.6:
            a = ease((t - 5.6) / 0.3)
            tag(cr, "piscou: ~10 quadros", CX, MY + 200, '#ffd166', a, 48)
        card(cr, t, 'marra' if t > 5.6 else 'feliz', m, t * 9, 10, 68)
    elif k == 's3':
        u = ease((t - 4.0) / 3.5)
        fps = 60 - 38 * u
        step = 1.0 / max(fps, 1)
        tq = math.floor(t / step) * step if t > 4 else t
        game(cr, tq * 220 * (fps / 60) ** 0.3, t)
        ultra = t > 1.2; k4 = t > 2.2
        hud(cr, "QUALIDADE: " + ("ULTRA" if ultra else "MÉDIO"), MX + 20, MY + 60, '#ff8a3d' if ultra else '#ffffff', ease((t - 0.4) / 0.3))
        hud(cr, "RESOLUÇÃO: " + ("4K" if k4 else "1080p"), MX + 20, MY + 125, '#ff8a3d' if k4 else '#ffffff', ease((t - 0.4) / 0.3))
        col = '#7CF5C4' if fps > 45 else ('#ffd166' if fps > 30 else '#ff5d5d')
        hud(cr, f"{int(fps)} FPS", MX + MW - 20, MY + 60, col, ease((t - 0.4) / 0.3), 40, right=True)
        # 1 pixel vira 4
        a = ease((t - 2.4) / 0.3) * (1 - ease((t - 4.6) / 0.3))
        if a > 0:
            bx, by, bs = MX + MW - 230, MY + 150, 170
            cr.set_source_rgba(0, 0, 0, 0.6 * a); rrect(cr, bx - 20, by - 20, bs + 40, bs + 90, 14); cr.fill()
            n = 4 if t < 3.2 else 8
            for r in range(n):
                for c in range(n):
                    cr.set_source_rgba(*hexc('#6ec6ff' if (r + c) % 2 else '#ff8a3d', a)); cr.rectangle(bx + c * bs / n, by + r * bs / n, bs / n - 2, bs / n - 2); cr.fill()
            font(cr, 32); cr.set_source_rgba(*hexc('#ffd166', a)); cr.move_to(bx + 6, by + bs + 50); cr.show_text("4x pixels")
        temp = 68 + 16 * ease((t - 3.2) / 3.5)
        speed = 10 + 45 * ease((t - 3.6) / 2.5)
        ang = 10 * t + 45 * max(0, t - 3.6) ** 2 / 5 if t < 6.1 else 10 * t + 45 * 2.5 ** 2 / 5 + 55 * (t - 6.1)
        mood = 'calmo' if t < 1.2 else ('susto' if t < 3.6 else 'esforco')
        card(cr, t, mood, m, ang, speed, temp, shake=0.4 * ease((t - 4.5) / 1), sweat=ease((t - 4) / 1), heat=ease((t - 4) / 2))
    elif k == 's4':
        frozen = t > 4.4 and (t % 0.8) < 0.35
        tf = (math.floor(t / 0.8) * 0.8) if frozen else t
        game(cr, tf * 200, t)
        # barra da VRAM (HUD)
        bx, by, bw, bh = MX + 30, MY + MH - 80, 460, 50
        a = ease((t - 0.4) / 0.3)
        cr.set_source_rgba(0, 0, 0, 0.65 * a); rrect(cr, bx - 14, by - 52, bw + 28, bh + 70, 14); cr.fill()
        font(cr, 30); cr.set_source_rgba(1, 1, 1, a); cr.move_to(bx, by - 14); cr.show_text("VRAM 8 GB: texturas")
        cr.set_source_rgba(*hexc('#2b2640', a)); cr.rectangle(bx, by, bw, bh); cr.fill()
        fill = min(1.0, ease((t - 0.8) / 2.6) * 1.0)
        nb = int(fill * 12)
        cols = ['#ff8a3d', '#6ec6ff', '#7CF5C4', '#ffd166', '#ff5d7a', '#c99cff']
        for j in range(nb):
            cr.set_source_rgba(*hexc(cols[j % 6], a)); cr.rectangle(bx + 4 + j * (bw - 8) / 12, by + 4, (bw - 8) / 12 - 4, bh - 8); cr.fill()
        if t > 3.4:
            al = 0.5 + 0.5 * math.sin(t * 18)
            cr.set_source_rgba(*hexc('#ff5d5d', al)); cr.set_line_width(5); cr.rectangle(bx - 4, by - 4, bw + 8, bh + 8); cr.stroke()
            # texturas que sobraram indo buscar na RAM do PC, longe
            rx, ry = MX + MW - 150, MY + MH - 120
            cr.set_source_rgba(0, 0, 0, 0.7); rrect(cr, rx, ry, 130, 90, 12); cr.fill()
            font(cr, 26); cr.set_source_rgba(1, 1, 1, 0.9); cr.move_to(rx + 14, ry + 38); cr.show_text("RAM do PC"); cr.move_to(rx + 30, ry + 72); cr.show_text("(longe)")
            for j in range(3):
                u = ((t - 3.4) * 0.6 + j / 3) % 1.0
                x = bx + bw + 10 + u * (rx - bx - bw - 40); y = by + 20 - math.sin(u * PI) * 70
                cr.set_source_rgba(*hexc(cols[j + 2], 0.9)); cr.rectangle(x, y, 28, 22); cr.fill()
        if t > 4.4:
            hud(cr, "ENGASGOU", MX + MW - 20, MY + 60, '#ff5d5d', 1.0 if frozen else 0.35, 40, right=True)
        mood = 'calmo' if t < 3.4 else ('susto' if t < 4.4 else 'tonto')
        card(cr, t, mood, m, t * 12, 14, 74, sweat=ease((t - 3.6) / 0.6) * 0.8)
    elif k == 'fast':
        game(cr, t * 180, t)
        clean = ease((t - 2.4) / 1.4)
        dust = 1 - clean
        temp = 84 - 16 * ease((t - 3.0) / 2.5)
        if 2.2 < t < 4.2:   # jato de ar levando a poeira
            a = math.sin(PI * (t - 2.2) / 2.0)
            cr.set_source_rgba(1, 1, 1, 0.55 * a); cr.set_line_width(6); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            for j in range(7):
                x0 = 20 + ((t * 900 + j * 140) % 700); y0 = KY + 40 + j * 30
                cr.move_to(x0, y0); cr.line_to(x0 + 110, y0); cr.stroke()
            for j in range(18):
                p = ease((t - 2.4 - j * 0.04) / 1.2)
                if 0 < p < 1:
                    cr.set_source_rgba(*hexc('#b8a98a', 0.8 * (1 - p))); cr.arc(FAN[j % 2][0] + p * 600, FAN[j % 2][1] - 60 + (j * 13) % 120 - p * 200, 7, 0, 2 * PI); cr.fill()
        mood = 'esforco' if t < 2.6 else ('alivio' if t < 5.6 else 'marra')
        card(cr, t, mood, m, t * (6 + 6 * clean), 8, temp, dust=dust, sweat=0.7 * (1 - clean))
        if t > 5.6:
            tag(cr, "custei caro ≠ ultra em tudo", CX, MY + 200, '#ffd166', ease((t - 5.6) / 0.3), 44)
        bubble(cr, "PLACA DE VÍDEO", "Limpa a poeira e deixa o gabinete respirar. Diva com calor fica brava.", CX, 430, 900, *GPUC, t - 0.4)
        stage(cr, None, "DICA: TIRA A POEIRA", '#7CF5C4', t)
        return
    stage(cr, sc['n'], sc['name'], sc['col'], t)
    bubble(cr, "PLACA DE VÍDEO", sc['txt'], CX, 430, 900, *GPUC, t - 0.5)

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
        for j, (si, tt) in enumerate([(0, 3.0), (1, 2.0), (1, 4.5), (2, 6.0), (3, 2.8), (3, 6.5), (4, 2.5), (4, 5.0), (5, 1.5), (5, 3.0), (5, 7.0), (6, 2.0)]):
            render_scene(SCENES[si], f'{WORK}/still{j}.png', only_t=tt)
    elif sys.argv[1] == 'scene':
        sc = SCENES[int(sys.argv[3])]; render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
    else:
        import json; json.dump(D, open(f'{WORK}/D.json', 'w'))
        with open(f'{WORK}/list.txt', 'w') as f:
            for sc in SCENES:
                render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
                f.write(f"file 'scene{sc['i']}.mp4'\n")
