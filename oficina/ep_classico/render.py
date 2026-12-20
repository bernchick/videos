# Oficina do Bernchick — Ep. 1 "O resgate do clássico". Câmera virtual sobre as cenas do ChatGPT + efeitos + legenda.
# Uso: python3 render.py stills t1 t2 ... | full
import json, math, os, subprocess, sys
import numpy as np, cv2, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
IW, IH = 1170, 2080
PI = math.pi
D = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(f'{D}/timeline.json', encoding='utf-8'))
IMGS = {k: cv2.imread(f'{D}/{k}.png') for k in ('c1', 'c2', 'c3', 'c4')}
TOT = T['total']

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def hexc(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -PI / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, PI / 2)
    cr.arc(x + r, y + h - r, r, PI / 2, PI); cr.arc(x + r, y + r, r, PI, 3 * PI / 2); cr.close_path()

# ---------------------------------------------------------------- câmera
def cam_at(t):
    """Cada ponto-chave: a partir do seu tempo, a câmera vai do enquadramento anterior até o dele em 'mv' s,
    e depois deriva devagar (zoom +3%) até o próximo ponto."""
    sc = scene_at(t); keys = sc['cam']
    i = max(j for j in range(len(keys)) if keys[j][0] <= t) if t >= keys[0][0] else 0
    def held(j, tt):
        k = keys[j]; nxt = keys[j + 1][0] if j + 1 < len(keys) else sc['end']
        d = max(0.0, min(1.0, (tt - k[0]) / max(0.01, nxt - k[0])))
        return k[1], k[2], k[3] * (1 + 0.03 * d)
    cx, cy, z = held(i, t)
    if i > 0:
        mv = keys[i][4]; f = (t - keys[i][0]) / mv if mv else 1
        if f < 1:
            px, py, pz = held(i - 1, keys[i][0]); e = ease(f)
            cx, cy, z = px + (cx - px) * e, py + (cy - py) * e, pz + (z - pz) * e
    return sc, cx, cy, z

def scene_at(t):
    for sc in T['scenes']:
        if sc['start'] <= t < sc['end']: return sc
    return T['scenes'][-1]

def shake(t):
    s = 0.0
    for (a, d, amp) in T['shakes']:
        if a <= t < a + d: s += amp * (1 - (t - a) / d)
    return 7 * s * math.sin(t * 71), 7 * s * math.cos(t * 53)

def frame_img(t):
    sc, cx, cy, z = cam_at(t)
    img = IMGS[sc['img']]
    cw = IW / z; ch = cw * 16 / 9
    dx, dy = shake(t)
    cx = min(max(cx + dx, cw / 2), IW - cw / 2); cy = min(max(cy + dy, ch / 2), IH - ch / 2)
    sx = W / cw
    M = np.float32([[sx, 0, -(cx - cw / 2) * sx], [0, sx, -(cy - ch / 2) * sx]])
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return out, sc, (cx, cy, cw, sx)

def to_screen(view, x, y):
    cx, cy, cw, sx = view; ch = cw * 16 / 9
    return (x - (cx - cw / 2)) * sx, (y - (cy - ch / 2)) * sx

# ---------------------------------------------------------------- efeitos
RNG = np.random.default_rng(11)
SPARKS = [(RNG.uniform(0, 2 * PI), RNG.uniform(250, 700), RNG.uniform(0, 1)) for _ in range(60)]
SMOKE = [(RNG.uniform(0, 1), RNG.uniform(-1, 1), RNG.uniform(0.6, 1.4)) for _ in range(26)]

def fx(cr, t, sc, view):
    lt = t - sc['start']; k = sc['img']; s = view[3]
    if k == 'c1':   # fumaça saindo do escapamento (lado direito do carro)
        for i, (ph, dv, sz) in enumerate(SMOKE):
            p = (lt * 0.35 + ph) % 1
            x, y = to_screen(view, 1040 + p * 160 + dv * 30, 1050 - p * 260 + dv * 40)
            r = (40 + p * 150) * sz * s
            cr.set_source_rgba(0.13, 0.12, 0.12, 0.42 * (1 - p)); cr.new_path(); cr.arc(x, y, r, 0, 2 * PI); cr.fill()
    if k == 'c2':   # pulso do scanner
        pulse = 0.5 + 0.5 * math.sin(lt * 9)
        x, y = to_screen(view, 715, 1425)
        g = cairo.RadialGradient(x, y, 2, x, y, 260 * s)
        g.add_color_stop_rgba(0, 1, 0.25, 0.25, 0.55 * pulse); g.add_color_stop_rgba(1, 1, 0.2, 0.2, 0)
        cr.set_source(g); cr.paint()
        # linha de varredura subindo e descendo no carro
        yy = 900 + 380 * (0.5 + 0.5 * math.sin(lt * 2.2))
        x0, y0 = to_screen(view, 180, yy); x1, _ = to_screen(view, 1040, yy)
        cr.set_source_rgba(1, 0.2, 0.2, 0.5); cr.set_line_width(4 * s); cr.move_to(x0, y0); cr.line_to(x1, y0); cr.stroke()
    if k == 'c3':   # faíscas da solda
        ox, oy = to_screen(view, 590, 1355)
        flick = 0.6 + 0.4 * abs(math.sin(lt * 37))
        g = cairo.RadialGradient(ox, oy, 1, ox, oy, 180 * s)
        g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.8 * flick); g.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
        cr.set_source(g); cr.paint()
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for (ang, spd, ph) in SPARKS:
            p = (lt * 1.6 + ph) % 1
            d = spd * p * 0.45
            x = ox + math.cos(ang) * d * s; y = oy + (math.sin(ang) * d + 400 * p * p * 0.5) * s
            cr.set_source_rgba(1, 0.8, 0.35, 1 - p); cr.set_line_width(3 * s)
            cr.move_to(x, y); cr.line_to(x - math.cos(ang) * 14 * s, y - math.sin(ang) * 14 * s); cr.stroke()
    if k == 'c4':   # brilhos no carro restaurado + flash da revelação
        if lt < 0.35:
            cr.set_source_rgba(1, 1, 1, 1 - lt / 0.35); cr.paint()
        for i, (px, py) in enumerate([(330, 960), (560, 1090), (820, 1000), (980, 1180), (460, 1230), (700, 880)]):
            ph = (lt * 1.3 + i * 0.37) % 1
            if ph > 0.5: continue
            a = math.sin(ph / 0.5 * PI)
            x, y = to_screen(view, px, py); r = 34 * a * s
            cr.set_source_rgba(1, 1, 0.9, a)
            cr.new_path(); cr.move_to(x, y - r); cr.curve_to(x, y, x, y, x + r, y); cr.curve_to(x, y, x, y, x, y + r)
            cr.curve_to(x, y, x, y, x - r, y); cr.curve_to(x, y, x, y, x, y - r); cr.fill()

# ---------------------------------------------------------------- textos
def text_outline(cr, txt, x, y, size, fill, stroke=16, family='Anton'):
    cr.select_font_face(family, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    cr.move_to(x, y); cr.text_path(txt); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(stroke); cr.stroke_preserve()
    cr.set_source_rgba(*hexc(fill)); cr.fill()
def tw(cr, txt, size, family='Anton'):
    cr.select_font_face(family, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size); return cr.text_extents(txt)[4]

def back(x):
    x = max(0, min(1, x)); c = 1.9; return max(0.01, 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2)

def hook(cr, t):
    a0, a1 = T['hook']
    if not (a0 <= t < a1): return
    k = back((t - a0) / 0.35)
    if t > a1 - 0.25: k *= max(0.01, (a1 - t) / 0.25)
    cr.save(); cr.translate(W / 2, 330); cr.scale(k, k); cr.translate(-W / 2, -330)
    lines = T['hook_text']
    bw, bh = 900, 70 + 78 * len(lines)
    rrect(cr, W / 2 - bw / 2 + 8, 250 + 10, bw, bh, 34); cr.set_source_rgba(0, 0, 0, 0.35); cr.fill()
    rrect(cr, W / 2 - bw / 2, 250, bw, bh, 34); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve()
    cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(8); cr.stroke()
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(58)
    for i, parts in enumerate(lines):
        w = sum(cr.text_extents(p)[4] for p, _ in parts); x = W / 2 - w / 2
        for p, c in parts:
            cr.set_source_rgba(*hexc(c)); cr.move_to(x, 330 + i * 78); cr.show_text(p); x += cr.text_extents(p)[4]
    cr.restore()

NAMECOL = {'bern': '#ffd23f', 'bora': '#c77dff', 'paraf': '#9ad1ff'}
NAME = {'bern': 'BERNCHICK', 'bora': 'BORA', 'paraf': 'PARAFUSINHO'}
def captions(cr, t):
    for c in T['chunks']:
        if c['t0'] <= t < c['t1']:
            size = 96; sp = tw(cr, ' ', size)
            words = c['words']
            lines = [words] if tw(cr, ' '.join(words).upper(), size) < 920 else [words[:math.ceil(len(words) / 2)], words[math.ceil(len(words) / 2):]]
            k = back((t - c['t0']) / 0.12) * 0.15 + 0.85
            cy = 1330
            cr.save(); cr.translate(W / 2, cy); cr.scale(k, k); cr.translate(-W / 2, -cy)
            # etiqueta de quem fala
            who = c['who']; nm = NAME[who]
            cr.select_font_face('Anton'); cr.set_font_size(34); e = cr.text_extents(nm)
            top = cy - (len(lines) - 1) * 55 - 135
            rrect(cr, W / 2 - e[4] / 2 - 22, top, e[4] + 44, 52, 26); cr.set_source_rgba(*hexc(NAMECOL[who])); cr.fill_preserve()
            cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(5); cr.stroke()
            cr.move_to(W / 2 - e[4] / 2, top + 39); cr.show_text(nm)
            for li, ln in enumerate(lines):
                lw_ = sum(tw(cr, w.upper(), size) for w in ln) + sp * (len(ln) - 1)
                x = W / 2 - lw_ / 2; y = cy + (li - (len(lines) - 1) / 2) * 110 + 35
                for w in ln:
                    hl = w.strip('.,!?:…').lower() in T['highlight']
                    text_outline(cr, w.upper(), x, y, size, NAMECOL[who] if hl else '#ffffff', 18)
                    x += tw(cr, w.upper(), size) + sp
            cr.restore(); return

def endcard(cr, t):
    a0 = T['end']
    if t < a0: return
    k = back((t - a0) / 0.4)
    cr.save(); cr.translate(W / 2, 560); cr.scale(k, k); cr.translate(-W / 2, -560)
    bw, bh = 880, 250
    rrect(cr, W / 2 - bw / 2 + 8, 440 + 10, bw, bh, 40); cr.set_source_rgba(0, 0, 0, 0.35); cr.fill()
    rrect(cr, W / 2 - bw / 2, 440, bw, bh, 40); cr.set_source_rgba(*hexc('#ffd23f')); cr.fill_preserve()
    cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(9); cr.stroke()
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(52)
    for i, s in enumerate(['Marca o amigo', 'que é o Bora 👇'.replace(' 👇', '')]):
        e = cr.text_extents(s); cr.set_source_rgba(*hexc('#111111')); cr.move_to(W / 2 - e[4] / 2, 530 + i * 70); cr.show_text(s)
    cr.restore()
    k2 = back((t - a0 - 0.3) / 0.4)
    cr.save(); cr.translate(W / 2, 760); cr.scale(k2, k2); cr.translate(-W / 2, -760)
    s = 'SEGUE O @BERNCHICK'; w = tw(cr, s, 78); text_outline(cr, s, W / 2 - w / 2, 790, 78, '#ffffff', 18)
    cr.restore()

# ---------------------------------------------------------------- composição
def render_frame(t):
    base, sc, view = frame_img(t)
    rgba = cv2.cvtColor(base, cv2.COLOR_BGR2BGRA)
    rgba = np.ascontiguousarray(rgba); surf = cairo.ImageSurface.create_for_data(memoryview(rgba.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    cr = cairo.Context(surf)
    fx(cr, t, sc, view)
    # transição: piscada branca curta entre cenas
    for b in T['cuts']:
        if b <= t < b + 0.12: cr.set_source_rgba(1, 1, 1, 0.6 * (1 - (t - b) / 0.12)); cr.paint()
    hook(cr, t); captions(cr, t); endcard(cr, t)
    surf.flush()
    return rgba

def render_all(out):
    tmp = out[:-4] + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    n = int(round(TOT * FPS))
    for i in range(n): p.stdin.write(render_frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, out)

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for t in sys.argv[2:]:
            cv2.imwrite(f'{D}/st_{float(t):05.2f}.jpg', cv2.cvtColor(render_frame(float(t)), cv2.COLOR_BGRA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    else:
        render_all(f'{D}/video.mp4'); print('ok', TOT)
