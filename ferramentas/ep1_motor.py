import cairocffi as cairo, math, subprocess, sys, os

W, H, FPS = 1080, 1920, 30
FONT = "Inter"
PI = math.pi

def ease_out_back(t):
    c1, c3 = 1.70158, 2.70158
    t = max(0.0, min(1.0, t))
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3

def rrect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -PI / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, PI / 2)
    cr.arc(x + r, y + h - r, r, PI / 2, PI)
    cr.arc(x + r, y + r, r, PI, 3 * PI / 2)
    cr.close_path()

def hexc(h, a=1.0):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)

def font(cr, size, weight=cairo.FONT_WEIGHT_BOLD):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, weight)
    cr.set_font_size(size)

def wrap(cr, text, maxw):
    words, lines, cur = text.split(' '), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if cr.text_extents(t)[4] > maxw and cur:
            lines.append(cur); cur = w_
        else:
            cur = t
    lines.append(cur)
    return lines

def text_center(cr, txt, cx, y, size, color, weight=cairo.FONT_WEIGHT_BOLD):
    font(cr, size, weight)
    e = cr.text_extents(txt)
    cr.set_source_rgba(*color)
    cr.move_to(cx - e[4] / 2, y)
    cr.show_text(txt)

def bubble(cr, label, text, cx, cy, maxw, bg, fg, labc, t, tail='down', tailx=None):
    if t <= 0: return
    s = ease_out_back(t / 0.35) if t < 0.35 else 1.0
    font(cr, 58)
    lines = wrap(cr, text, maxw - 90)
    lh = 72
    wmax = max(cr.text_extents(l)[4] for l in lines)
    bw = max(wmax, 260) + 90
    bh = len(lines) * lh + 130
    cr.save(); cr.translate(cx, cy); cr.scale(s, s)
    x, y = -bw / 2, -bh / 2
    cr.set_source_rgba(0, 0, 0, 0.35); rrect(cr, x + 8, y + 14, bw, bh, 44); cr.fill()
    cr.set_source_rgba(*bg); rrect(cr, x, y, bw, bh, 44); cr.fill()
    tx = tailx if tailx is not None else 0
    cr.move_to(tx - 34, y + bh - 2); cr.line_to(tx + 34, y + bh - 2); cr.line_to(tx + 6, y + bh + 50); cr.close_path(); cr.fill()
    font(cr, 34); cr.set_source_rgba(*labc); cr.move_to(x + 45, y + 62); cr.show_text(label)
    font(cr, 58); cr.set_source_rgba(*fg)
    for i, l in enumerate(lines):
        cr.move_to(x + 45, y + 130 + i * lh); cr.show_text(l)
    cr.restore()

def bg(cr, warm=0.0):
    g = cairo.LinearGradient(0, 0, 0, H)
    top = hexc('#241a46'); bot = hexc('#0e0b1c'); rt = hexc('#5a1630')
    top = tuple(top[i] * (1 - warm) + rt[i] * warm for i in range(3)) + (1,)
    g.add_color_stop_rgba(0, *top); g.add_color_stop_rgba(1, *bot)
    cr.set_source(g); cr.paint()

CX = W / 2
YC, R, L = 1340, 90, 300
HEAD_Y = 860
BORE = 360
PH = 130
CROWN_OFF = 70

def pin_y(th):
    return YC - (R * math.cos(th) + math.sqrt(L * L - (R * math.sin(th)) ** 2))

def header(cr):
    font(cr, 38)
    txt = "SEU CARRO, SE ELE FALASSE  •  EP. 1"
    e = cr.text_extents(txt)
    bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

RND = [((i * 73) % 100) / 100 for i in range(60)]

def gas(cr, top, bottom, kind, t, amount):
    if kind is None or amount <= 0: return
    cols = {'ar': ('#6ec6ff', 0.30), 'comp': ('#4aa8ff', 0.55), 'fogo': ('#ff8a3d', 0.85), 'fumaca': ('#9a97a8', 0.55)}
    c, a = cols[kind]
    cr.set_source_rgba(*hexc(c, a * amount))
    cr.rectangle(CX - BORE / 2 + 6, top, BORE - 12, max(0, bottom - top)); cr.fill()
    n = 26 if kind != 'comp' else 34
    for i in range(n):
        px = CX - BORE / 2 + 20 + RND[i] * (BORE - 40) + math.sin(t * 3 + i) * 10
        py = top + 10 + RND[(i * 7) % 60] * max(1, bottom - top - 20) + math.cos(t * 2.5 + i) * 6
        if py > bottom - 6: continue
        cr.set_source_rgba(*hexc('#ffffff' if kind != 'fogo' else '#ffe08a', 0.7 * amount))
        cr.arc(px, py, 6 if kind != 'comp' else 5, 0, 2 * PI); cr.fill()

def valve(cr, x, open_amt, col):
    d = 34 * open_amt
    cr.set_source_rgba(*hexc('#c9c4d8')); cr.rectangle(x - 7, 700, 14, HEAD_Y - 700 + d - 6); cr.fill()
    cr.set_source_rgba(*hexc(col))
    cr.move_to(x - 46, HEAD_Y + d); cr.line_to(x + 46, HEAD_Y + d)
    cr.line_to(x + 12, HEAD_Y + d - 16); cr.line_to(x - 12, HEAD_Y + d - 16); cr.close_path(); cr.fill()

def face(cr, cx, cy, mood, t):
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    blink = (t % 2.7) < 0.1
    ex = 55
    if mood == 'calmo':
        for s in (-1, 1):
            cr.arc(cx + s * ex, cy - 6, 10 if not blink else 2, 0, 2 * PI); cr.fill()
        cr.arc(cx, cy + 4, 22, 0.15 * PI, 0.85 * PI); cr.stroke()
    elif mood == 'forca':
        for s in (-1, 1):
            cr.move_to(cx + s * (ex - 16), cy - 14); cr.line_to(cx + s * (ex + 14), cy - 2); cr.stroke()
        cr.move_to(cx - 22, cy + 16); cr.line_to(cx + 22, cy + 16); cr.stroke()
    elif mood == 'susto':
        for s in (-1, 1):
            cr.new_sub_path(); cr.arc(cx + s * ex, cy - 6, 15, 0, 2 * PI); cr.stroke()
        cr.arc(cx, cy + 18, 11, 0, 2 * PI); cr.fill()
    elif mood == 'alivio':
        for s in (-1, 1):
            cr.new_sub_path(); cr.arc(cx + s * ex, cy - 2, 12, PI, 2 * PI); cr.stroke()
        cr.new_sub_path(); cr.arc(cx, cy + 6, 18, 0.1 * PI, 0.9 * PI); cr.stroke()
    elif mood == 'tonto':
        for s in (-1, 1):
            for k in range(3):
                cr.new_sub_path(); cr.arc(cx + s * ex, cy - 6, 4 + k * 5, t * 8, t * 8 + 4.5); cr.stroke()
        cr.new_sub_path(); cr.arc(cx, cy + 14, 14, 0, PI); cr.stroke()

def engine(cr, th, t, kind=None, gas_amt=1.0, iv=0.0, ev=0.0, spark=0.0, mood='calmo', shake=0.0, flow_in=0.0, flow_out=0.0):
    sx = math.sin(t * 60) * shake * 10
    cr.save(); cr.translate(sx, 0)
    py = pin_y(th)
    crown = py - CROWN_OFF
    cr.set_source_rgba(*hexc('#3a3550'))
    cr.move_to(CX - 120, HEAD_Y - 10); cr.line_to(CX - 320, 700); cr.line_to(CX - 320, 640); cr.line_to(CX - 40, HEAD_Y - 60); cr.close_path(); cr.fill()
    cr.move_to(CX + 120, HEAD_Y - 10); cr.line_to(CX + 320, 700); cr.line_to(CX + 320, 640); cr.line_to(CX + 40, HEAD_Y - 60); cr.close_path(); cr.fill()
    font(cr, 30)
    cr.set_source_rgba(*hexc('#6ec6ff')); cr.move_to(CX - 440, 625); cr.show_text("entrada de ar")
    cr.set_source_rgba(*hexc('#b9b6c6')); cr.move_to(CX + 230, 625); cr.show_text("escapamento")
    for i in range(6):
        if flow_in > 0:
            p = ((t * 1.4) + i / 6) % 1.0
            cr.set_source_rgba(*hexc('#6ec6ff', flow_in * 0.9)); cr.arc(CX - 320 + p * 240, 670 + p * 140, 12, 0, 2 * PI); cr.fill()
        if flow_out > 0:
            p = ((t * 1.4) + i / 6) % 1.0
            cr.set_source_rgba(*hexc('#9a97a8', flow_out * 0.9)); cr.arc(CX + 80 + p * 240, 810 - p * 140, 16, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#2b2640'))
    rrect(cr, CX - BORE / 2 - 40, HEAD_Y - 120, BORE + 80, 120, 24); cr.fill()
    cr.rectangle(CX - BORE / 2 - 40, HEAD_Y, 40, 1200 - HEAD_Y); cr.fill()
    cr.rectangle(CX + BORE / 2, HEAD_Y, 40, 1200 - HEAD_Y); cr.fill()
    cr.set_source_rgba(*hexc('#120f20')); cr.rectangle(CX - BORE / 2, HEAD_Y, BORE, 1200 - HEAD_Y); cr.fill()
    gas(cr, HEAD_Y, crown, kind, t, gas_amt)
    cr.set_source_rgba(*hexc('#ece8f5')); rrect(cr, CX - 18, 690, 36, 110, 8); cr.fill()
    cr.set_source_rgba(*hexc('#c9c4d8')); cr.rectangle(CX - 5, 800, 10, HEAD_Y - 800 + 12); cr.fill()
    font(cr, 30); cr.set_source_rgba(1, 1, 1, 0.7); cr.move_to(CX - 50, 675); cr.show_text("vela")
    if spark > 0:
        cr.set_source_rgba(*hexc('#fff3a0', spark)); cr.set_line_width(8)
        for k in range(10):
            a = k * PI / 5 + t * 4
            cr.move_to(CX + math.cos(a) * 14, HEAD_Y + 18 + math.sin(a) * 14)
            cr.line_to(CX + math.cos(a) * (50 + 30 * spark), HEAD_Y + 18 + math.sin(a) * (50 + 30 * spark)); cr.stroke()
    valve(cr, CX - 105, iv, '#6ec6ff')
    valve(cr, CX + 105, ev, '#b9b6c6')
    cxp, cyp = CX + R * math.sin(th), YC - R * math.cos(th)
    cr.set_source_rgba(*hexc('#3a3550')); cr.arc(CX, YC, R + 50, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#c9c4d8')); cr.set_line_width(44); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(CX, py); cr.line_to(cxp, cyp); cr.stroke()
    cr.set_source_rgba(*hexc('#8f89a8')); cr.arc(cxp, cyp, 26, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.arc(CX, YC, 22, 0, 2 * PI); cr.fill()
    font(cr, 30); cr.set_source_rgba(1, 1, 1, 0.6); cr.move_to(CX + 160, YC + 10); cr.show_text("virabrequim")
    x0 = CX - BORE / 2 + 8
    cr.set_source_rgba(*hexc('#ece8f5')); rrect(cr, x0, crown, BORE - 16, PH, 18); cr.fill()
    cr.set_source_rgba(*hexc('#b9b4cc'))
    for k in (18, 38): cr.rectangle(x0, crown + k, BORE - 16, 8); cr.fill()
    face(cr, CX, crown + 88, mood, t)
    cr.restore()

def stage(cr, n, name, col, t):
    a = ease(t / 0.3)
    font(cr, 64)
    txt = f"{n}/4  {name}"
    e = cr.text_extents(txt)
    bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1530, bw, 100, 50); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1603); cr.show_text(txt)

PIS = (hexc('#ffffff'), hexc('#1d1a2e'), hexc('#7a6ff0'))

VOICE = [5.42, 4.89, 4.59, 5.46, 4.14, 6.49, 4.31]
D = [round(v + 0.8, 2) for v in VOICE]

SCENES = [
    dict(d=D[0], kind='hook'),
    dict(d=D[1], n=1, name='ADMISSÃO', col='#6ec6ff', th0=0, mood='calmo', gas='ar', iv=1, flow_in=1,
         txt="Eu desço e puxo ar com combustível. Tipo respirar fundo."),
    dict(d=D[2], n=2, name='COMPRESSÃO', col='#4aa8ff', th0=PI, mood='forca', gas='comp',
         txt="Agora subo e espremo tudo. Válvulas fechadas, pressão lá no alto."),
    dict(d=D[3], n=3, name='EXPLOSÃO', col='#ff8a3d', th0=2 * PI, mood='susto', gas='fogo', spark=True, bum=2.4, warm=0.45,
         txt="Faísca da vela e... BUM! Sou chutado pra baixo. ISSO move o carro."),
    dict(d=D[4], n=4, name='ESCAPE', col='#b9b6c6', th0=3 * PI, mood='alivio', gas='fumaca', ev=1, flow_out=1,
         txt="Subo de novo e expulso a fumaça pro escapamento. Ufa."),
    dict(d=D[5], kind='fast'),
    dict(d=D[6], kind='end'),
]

def frame(cr, sc, t):
    k = sc.get('kind')
    if k == 'hook':
        bg(cr); header(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 370); cr.scale(s, s)
        text_center(cr, "Você acelera o carro.", 0, -40, 72, (1, 1, 1, 1))
        text_center(cr, "Mas sabe o que acontece", 0, 60, 66, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "AQUI DENTRO?", 0, 160, 86, hexc('#ffd166'))
        cr.restore()
        engine(cr, t * PI, t, kind='ar', gas_amt=0.6, mood='calmo')
        return
    if k == 'fast':
        bg(cr, 0.2); header(cr)
        th = t * 2 * PI * 4
        ph = (th % (4 * PI)) / PI
        kk = ['ar', 'comp', 'fogo', 'fumaca'][int(ph) % 4]
        engine(cr, th, t, kind=kk, gas_amt=0.9, iv=1 if kk == 'ar' else 0, ev=1 if kk == 'fumaca' else 0,
               spark=1 if kk == 'fogo' and (ph % 1) < 0.4 else 0, mood='tonto', shake=0.25, flow_in=0.8, flow_out=0.8)
        bubble(cr, "PISTÃO", "A 3.000 rpm faço isso 25x POR SEGUNDO. E reclamam do consumo.",
               CX, 430, 900, *PIS, t - 0.4, tail='down', tailx=0)
        a = ease((t - 0.2) / 0.3)
        cr.set_source_rgba(*hexc('#ffd166', a)); rrect(cr, CX - 260, 1530, 520, 100, 50); cr.fill()
        text_center(cr, "1 2 3 4, 1 2 3 4...", CX, 1603, 56, hexc('#1d1a2e', a))
        return
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 640); cr.scale(s, s)
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "O TURBO", 0, 70, 130, hexc('#ffd166'))
        text_center(cr, "(ele é mais doido que eu)", 0, 160, 50, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 1000, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 1072, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta qual peça", CX, 1260, 56, (1, 1, 1, a2))
        text_center(cr, "você quer ver depois", CX, 1330, 56, (1, 1, 1, a2))
        return
    bg(cr, sc.get('warm', 0.0)); header(cr)
    p = ease((t - 0.25) / 1.8)
    th = sc['th0'] + PI * p
    spark = shake = 0.0
    gas_amt = 1.0
    mood = sc['mood']; gas_kind = sc['gas']
    if sc.get('spark'):
        b = sc['bum']
        spark = max(0.0, 1 - abs(t - b) / 0.3)
        shake = max(0.0, 1 - (t - b) / 1.2) * 0.8 if t > b else 0
        p = ease((t - b) / 0.9)
        th = sc['th0'] + PI * p
        gas_amt = 0.4 + 0.6 * max(0.0, 1 - (t - b) / 3)
        if t < b - 0.05:
            gas_kind, mood, gas_amt = 'comp', 'forca', 1.0
    iv = sc.get('iv', 0) * min(1, ease(t / 0.3)) * (1 - ease((t - 2.2) / 0.3))
    ev = sc.get('ev', 0) * min(1, ease(t / 0.3)) * (1 - ease((t - 2.2) / 0.3))
    if gas_kind == 'ar': gas_amt = 0.3 + 0.7 * p
    if gas_kind == 'fumaca': gas_amt = 1 - 0.85 * p
    engine(cr, th, t, kind=gas_kind, gas_amt=gas_amt, iv=iv, ev=ev, spark=spark, mood=mood, shake=shake,
           flow_in=sc.get('flow_in', 0) * (1 - p * 0.6), flow_out=sc.get('flow_out', 0) * (1 - p * 0.6))
    stage(cr, sc['n'], sc['name'], sc['col'], t)
    bubble(cr, "PISTÃO", sc['txt'], CX, 430, 900, *PIS, t - 0.5, tail='down', tailx=0)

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
        cr.set_operator(cairo.OPERATOR_OVER)
        frame(cr, sc, f / FPS)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() != 0: sys.exit('ffmpeg failed')

if __name__ == '__main__':
    os.makedirs('mot', exist_ok=True)
    if sys.argv[1] == 'stills':
        for i, (si, tt) in enumerate([(0, 1.5), (1, 2.5), (3, 2.45), (5, 2.0), (6, 2.5)]):
            render_scene(SCENES[si], f'mot/still{i}.png', only_t=tt)
    else:
        with open('mot/list.txt', 'w') as f:
            for i, sc in enumerate(SCENES):
                render_scene(sc, f'mot/scene{i}.mp4')
                f.write(f"file 'scene{i}.mp4'\n")
