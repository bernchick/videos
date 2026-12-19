# "Seu PC, se ele falasse" Ep. 3: o processador. Uso: python3 pc3_cpu.py stills|render|scene WORKDIR [n]
import cairocffi as cairo, math, subprocess, sys, os, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg)

WORK = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/cpu'
CX = W / 2
INK = hexc('#1d1a2e')
MX, MY, MW, MH = 180, 690, 720, 405          # tela do monitor / painel
CY0, CS = 1170, 300                          # chip: topo e lado
CHX = CX - CS / 2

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
    txt = "SEU PC, SE ELE FALASSE  •  EP. 3"
    e = cr.text_extents(txt)
    bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*INK); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

def face(cr, cx, cy, mood, t, mouth, s=1.0):
    cr.save(); cr.translate(cx, cy); cr.scale(s, s)
    cr.set_source_rgba(*INK); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    blink = (t % 3.1) < 0.1
    ex, ey = 38, -18
    if mood in ('calmo', 'feliz'):
        for sg in (-1, 1):
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(sg * ex, ey, 18, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*INK)
            if blink: cr.move_to(sg * ex - 12, ey); cr.line_to(sg * ex + 12, ey); cr.stroke()
            else: cr.arc(sg * ex + 3, ey + 2, 9, 0, 2 * PI); cr.fill()
    elif mood == 'chefe':   # sobrancelha de quem manda
        for sg in (-1, 1):
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(sg * ex, ey, 18, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*INK); cr.arc(sg * ex + 4, ey + 3, 9, 0, 2 * PI); cr.fill()
            cr.move_to(sg * ex - sg * 22, ey - 30); cr.line_to(sg * ex + sg * 18, ey - 20); cr.stroke()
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
            cr.set_source_rgba(*hexc('#d9d4e4')); cr.rectangle(sg * ex - 22, ey - 24, 44, 17); cr.fill()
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

def game(cr, scroll, t, dim=0.0, enemies=False):
    cr.save(); rrect(cr, MX, MY, MW, MH, 12); cr.clip()
    g = cairo.LinearGradient(0, MY, 0, MY + MH)
    g.add_color_stop_rgba(0, *hexc('#1f3b73')); g.add_color_stop_rgba(1, *hexc('#6ec6ff'))
    cr.set_source(g); cr.paint()
    cr.set_source_rgba(1, 1, 1, 0.8)
    for k in range(4):
        x = (k * 230 - scroll * 0.2) % (MW + 200) - 100
        cr.arc(MX + x, MY + 90 + 30 * (k % 2), 30, 0, 2 * PI); cr.arc(MX + x + 35, MY + 80 + 30 * (k % 2), 38, 0, 2 * PI); cr.arc(MX + x + 75, MY + 92 + 30 * (k % 2), 28, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#2f6f5b')); cr.move_to(MX, MY + MH)
    for x in range(0, MW + 20, 20):
        xx = x + scroll * 0.5
        cr.line_to(MX + x, MY + 250 - 60 * abs(math.sin(xx / 150)))
    cr.line_to(MX + MW, MY + MH); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc('#8a5a3c')); cr.move_to(MX, MY + MH)
    for x in range(0, MW + 20, 20): cr.line_to(MX + x, ground_y(x + scroll))
    cr.line_to(MX + MW, MY + MH); cr.close_path(); cr.fill()
    # caixas (física) e inimigos
    for k in range(3):
        x = (k * 260 + 120 - scroll) % (MW + 160) - 80
        cr.set_source_rgba(*hexc('#ffd166')); cr.rectangle(MX + x, ground_y(x + scroll) - 40, 40, 40); cr.fill()
        if enemies:
            ex = (k * 260 + 250 - scroll * 1.1) % (MW + 160) - 80
            ey = ground_y(ex + scroll) - 36
            cr.set_source_rgba(*hexc('#ff5d7a')); cr.arc(MX + ex, ey, 22, PI, 2 * PI); cr.rectangle(MX + ex - 22, ey, 44, 14); cr.fill()
            cr.set_source_rgba(1, 1, 1, 1); cr.arc(MX + ex - 8, ey - 6, 5, 0, 2 * PI); cr.arc(MX + ex + 8, ey - 6, 5, 0, 2 * PI); cr.fill()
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

def hud(cr, txt, x, y, col, a=1.0, size=34, right=False):
    if a <= 0: return
    font(cr, size); e = cr.text_extents(txt)
    if right: x -= e[4] + 30
    cr.set_source_rgba(0, 0, 0, 0.55 * a); rrect(cr, x, y - size - 6, e[4] + 30, size + 22, 10); cr.fill()
    cr.set_source_rgba(*hexc(col, a)); cr.move_to(x + 15, y + 4); cr.show_text(txt)

# ---------- o processador ----------
def temp_pill(cr, temp, ghz=None, a=1.0):
    col = '#7CF5C4' if temp < 75 else ('#ffd166' if temp < 88 else '#ff5d5d')
    font(cr, 34); txt = f"CPU {int(round(temp))}°C"; e = cr.text_extents(txt)
    x = CHX + CS + 40; y = CY0 + 20
    cr.set_source_rgba(*hexc('#120f20', 0.9 * a)); rrect(cr, x, y, e[4] + 40, 54, 27); cr.fill()
    cr.set_source_rgba(*hexc(col, a)); cr.move_to(x + 20, y + 40); cr.show_text(txt)
    if ghz is not None:
        txt2 = f"{ghz:.1f} GHz".replace('.', ','); e2 = cr.text_extents(txt2)
        cr.set_source_rgba(*hexc('#120f20', 0.9 * a)); rrect(cr, x, y + 70, e2[4] + 40, 54, 27); cr.fill()
        cr.set_source_rgba(*hexc('#6ec6ff', a)); cr.move_to(x + 20, y + 110); cr.show_text(txt2)

def chip(cr, t, mood, mouth, temp=55, ghz=None, shake=0.0, sweat=0.0, heat=0.0, tie=0.0, smoke=0.0, grill=0.0, cores=None, pulse=0.0):
    sx = math.sin(t * 60) * shake * 8; sy = math.cos(t * 47) * shake * 4
    cr.save(); cr.translate(sx, sy)
    # placa-mãe (soquete)
    cr.set_source_rgba(*hexc('#1f4a3a')); rrect(cr, CHX - 70, CY0 - 40, CS + 140, CS + 90, 20); cr.fill()
    cr.set_source_rgba(*hexc('#2f6b52')); cr.set_line_width(4)
    for k in range(6):
        y = CY0 - 20 + k * 60
        cr.move_to(CHX - 70, y); cr.line_to(CHX - 30, y); cr.line_to(CHX - 10, y + 15); cr.stroke()
        cr.move_to(CHX + CS + 70, y + 20); cr.line_to(CHX + CS + 30, y + 20); cr.stroke()
    # trilhas com pulsos de clock
    if pulse > 0:
        for k in range(6):
            u = (t * 2.2 * pulse + k / 6) % 1.0
            y = CY0 - 20 + k * 60
            cr.set_source_rgba(*hexc('#7CF5C4', 0.9)); cr.arc(CHX - 70 + 40 * u, y, 5, 0, 2 * PI); cr.fill()
    # substrato verde e pinos dourados
    cr.set_source_rgba(0, 0, 0, 0.35); rrect(cr, CHX + 8, CY0 + 12, CS, CS, 18); cr.fill()
    cr.set_source_rgba(*hexc('#2e8a5e')); rrect(cr, CHX, CY0, CS, CS, 18); cr.fill()
    cr.set_source_rgba(*hexc('#e8b84a'))
    for k in range(12):
        cr.rectangle(CHX + 22 + k * 22.5, CY0 + 6, 10, 10); cr.rectangle(CHX + 22 + k * 22.5, CY0 + CS - 16, 10, 10)
        cr.rectangle(CHX + 6, CY0 + 22 + k * 22.5, 10, 10); cr.rectangle(CHX + CS - 16, CY0 + 22 + k * 22.5, 10, 10)
    cr.fill()
    # tampa metálica (IHS)
    g = cairo.LinearGradient(CHX + 30, CY0 + 30, CHX + CS - 30, CY0 + CS - 30)
    g.add_color_stop_rgba(0, *hexc('#f2f0f7')); g.add_color_stop_rgba(1, *hexc('#b9b5c8'))
    cr.set_source(g); rrect(cr, CHX + 30, CY0 + 30, CS - 60, CS - 60, 16); cr.fill()
    if heat > 0:
        cr.set_source_rgba(*hexc('#ff4d3d', 0.55 * heat)); rrect(cr, CHX + 30, CY0 + 30, CS - 60, CS - 60, 16); cr.fill()
    if grill > 0:   # marcas de chapa
        cr.set_source_rgba(*hexc('#4a1d12', 0.75 * grill)); cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(4):
            x0 = CHX + 50 + k * 60
            cr.move_to(x0, CY0 + 60); cr.line_to(x0 + 50, CY0 + CS - 60); cr.stroke()
    if cores is not None:   # núcleos acesos na tampa (visão "raio-x")
        for k in range(8):
            r, c = divmod(k, 4)
            x = CHX + 52 + c * 52; y = CY0 + 52 + r * 160
            on = cores[k]
            cr.set_source_rgba(*hexc('#6ec6ff', 0.25 + 0.65 * on)); rrect(cr, x, y, 40, 36, 6); cr.fill()
    face(cr, CX, CY0 + CS / 2 + 4, mood, t, mouth, 0.95)
    if tie > 0:   # gravata de chefe
        s = ease_out_back(tie)
        cr.save(); cr.translate(CX, CY0 + CS + 4); cr.scale(s, s)
        cr.set_source_rgba(*hexc('#ff5d7a'))
        cr.move_to(-16, 0); cr.line_to(16, 0); cr.line_to(8, 16); cr.close_path(); cr.fill()
        cr.move_to(-8, 14); cr.line_to(8, 14); cr.line_to(18, 70); cr.line_to(0, 88); cr.line_to(-18, 70); cr.close_path(); cr.fill()
        cr.restore()
    if sweat > 0:
        for k, (dx, ph) in enumerate(((-CS / 2 - 30, 0.0), (CS / 2 + 30, 0.45))):
            yy = CY0 + 40 + ((t * 0.9 + ph) % 1.0) * 120
            cr.set_source_rgba(*hexc('#8fd3ff', sweat * 0.9))
            cr.move_to(CX + dx, yy - 20); cr.curve_to(CX + dx + 16, yy, CX + dx + 12, yy + 16, CX + dx, yy + 16)
            cr.curve_to(CX + dx - 12, yy + 16, CX + dx - 16, yy, CX + dx, yy - 20); cr.fill()
    if smoke > 0:
        for k in range(6):
            ph = (t * 0.5 + k / 6) % 1.0
            x = CX - 100 + k * 40 + 20 * math.sin(t * 2 + k); y = CY0 - 10 - ph * 160
            cr.set_source_rgba(0.85, 0.85, 0.9, 0.45 * smoke * (1 - ph)); cr.arc(x, y, 18 + 30 * ph, 0, 2 * PI); cr.fill()
    cr.restore()
    temp_pill(cr, temp, ghz)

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

def panel(cr, col='#120f20'):
    cr.set_source_rgba(*hexc(col)); rrect(cr, MX, MY, MW, MH, 12); cr.fill()

def bumpy(cr, x0, x1, y, amp, seed, up):
    pts = []
    for j in range(0, int(x1 - x0) + 1, 12):
        v = math.sin(j * 0.13 + seed) * 0.6 + math.sin(j * 0.31 + seed * 2) * 0.4
        pts.append((x0 + j, y + (amp * v if up else -amp * v)))
    return pts

def xsection(cr, t, dry, flow):
    """Corte: base do cooler em cima, tampa do processador embaixo, pasta no meio."""
    panel(cr)
    cr.save(); rrect(cr, MX, MY, MW, MH, 12); cr.clip()
    x0, x1 = MX + 40, MX + MW - 40
    # aletas do cooler
    cr.set_source_rgba(*hexc('#9aa3b5'))
    for k in range(14):
        cr.rectangle(x0 + 10 + k * 46, MY + 30, 22, 90); cr.fill()
    top = bumpy(cr, x0, x1, MY + 175, 7, 1.0, True)
    bot = bumpy(cr, x0, x1, MY + 205, 7, 2.3, False)
    # base do cooler
    cr.set_source_rgba(*hexc('#c7ccd8')); cr.move_to(x0, MY + 118); cr.line_to(x1, MY + 118)
    for p in reversed(top): cr.line_to(*p)
    cr.close_path(); cr.fill()
    # pasta (cinza clara) ou ar (bolhas escuras) quando seca
    cr.set_source_rgba(*hexc('#e6e6ee', 1 - 0.75 * dry)); cr.move_to(*top[0])
    for p in top: cr.line_to(*p)
    for p in reversed(bot): cr.line_to(*p)
    cr.close_path(); cr.fill()
    if dry > 0:
        for k in range(16):
            x = x0 + 25 + k * 40; y = MY + 190 + 6 * math.sin(k * 1.7)
            cr.set_source_rgba(*hexc('#120f20', dry)); cr.save(); cr.translate(x, y); cr.scale(1, 0.55); cr.arc(0, 0, 14 + 4 * (k % 3), 0, 2 * PI); cr.restore(); cr.fill()
        cr.set_source_rgba(*hexc('#7a6a52', dry)); cr.set_line_width(3)
        for k in range(10):
            x = x0 + 40 + k * 62
            cr.move_to(x, MY + 182); cr.line_to(x + 10, MY + 192); cr.line_to(x - 4, MY + 200); cr.stroke()
    # tampa do processador
    hot = 0.3 + 0.7 * dry
    cr.set_source_rgba(*hexc('#ff6b4a', 0.55 + 0.45 * hot)); cr.move_to(*bot[0])
    for p in bot: cr.line_to(*p)
    cr.line_to(x1, MY + 300); cr.line_to(x0, MY + 300); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc('#2e8a5e')); cr.rectangle(x0 - 20, MY + 300, x1 - x0 + 40, 40); cr.fill()
    # setas de calor subindo
    for k in range(6):
        u = (t * 0.8 * (1.4 - dry) + k / 6) % 1.0
        x = x0 + 50 + k * 110
        reach = (1 - 0.7 * dry)
        y = MY + 290 - u * 260 * reach
        a = math.sin(PI * u) * flow
        cr.set_source_rgba(*hexc('#ff8a3d', a)); cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(x, y + 40); cr.line_to(x, y); cr.stroke()
        cr.move_to(x - 14, y + 14); cr.line_to(x, y); cr.line_to(x + 14, y + 14); cr.stroke()
    font(cr, 28)
    for txt, y, col in (("cooler", MY + 150, '#1d1a2e'), ("processador", MY + 268, '#1d1a2e')):
        e = cr.text_extents(txt); cr.set_source_rgba(*hexc(col)); cr.move_to(MX + MW - e[4] - 60, y); cr.show_text(txt)
    cr.restore()
    hud(cr, "PASTA SECA = AR = ISOLANTE" if dry > 0.5 else "PASTA TÉRMICA", MX + 20, MY + MH - 20, '#ff5d5d' if dry > 0.5 else '#ffd166', 1.0, 30)

def tray(cr, n_open, t, a=1.0):
    """bandeja com programas abertos no fundo"""
    x, y, w = MX + 20, MY + MH - 90, MW - 40
    cr.set_source_rgba(0, 0, 0, 0.65 * a); rrect(cr, x, y, w, 70, 14); cr.fill()
    cols = ['#ff5d7a', '#6ec6ff', '#7CF5C4', '#ffd166', '#c99cff', '#ff8a3d', '#8fd3ff', '#f5a3d0', '#a3f5a8', '#ffb38a', '#9ad0ff', '#e0c3ff']
    for k in range(n_open):
        cr.set_source_rgba(*hexc(cols[k % 12], a)); rrect(cr, x + 14 + k * 56, y + 13, 44, 44, 10); cr.fill()

CPUC = (hexc('#ffffff'), hexc('#1d1a2e'), hexc('#6ec6ff'))
TASKS = ['jogo', 'música', 'chat', 'navegador']

SCENES = [
    dict(i=0, kind='hook'),
    dict(i=1, n=1, name='BILHÕES DE CONTAS', col='#6ec6ff', kind='s1',
         txt="3 GHz = 3 bilhões de ciclos por segundo. E cada núcleo toca uma tarefa."),
    dict(i=2, n=2, name='GARGALO', col='#7CF5C4', kind='s2',
         txt="Eu calculo física e inimigos e mando a placa desenhar. Atrasei? Ela fica me esperando."),
    dict(i=3, n=3, name='PASTA TÉRMICA', col='#ff8a3d', kind='s3', warm=0.3,
         txt="A pasta tapa os buraquinhos e leva o calor pro cooler. Seca? Viro chapa de churrasco."),
    dict(i=4, n=4, name='AUTOPROTEÇÃO', col='#ff5d7a', kind='s4', warm=0.25,
         txt="Perto dos 100 °C eu mesmo baixo a velocidade. Pra você: travadinha."),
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
        text_center(cr, "Eu sou o processador.", 0, -30, 64, (1, 1, 1, 0.92), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        a = ease((t - 1.9) / 0.3); s2 = max(ease_out_back((t - 1.9) / 0.45), 0.001) if t > 1.9 else 0.001
        cr.save(); cr.translate(CX, 510); cr.scale(s2, s2)
        text_center(cr, "O CHEFE DA CASA.", 0, 0, 88, hexc('#ffd166', a))
        cr.restore()
        monitor(cr); game(cr, t * 160, t)
        if t > 3.6:
            a3 = ease((t - 3.6) / 0.3)
            hud(cr, "GPU: pinta", MX + 20, MY + 60, '#7CF5C4', a3)
            hud(cr, "CPU: manda", MX + MW - 20, MY + 60, '#6ec6ff', ease((t - 4.6) / 0.3), right=True)
        chip(cr, t, 'chefe' if t > 1.9 else 'calmo', m, 52, tie=ease((t - 1.9) / 0.5), pulse=0.4)
        return
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 640); cr.scale(s, s)
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "O HD", 0, 60, 110, hexc('#ffd166'))
        text_center(cr, "(o vovô que demora pra abrir tudo)", 0, 150, 46, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 1000, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 1072, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta: quantos graus", CX, 1260, 56, (1, 1, 1, a2))
        text_center(cr, "teu processador bate?", CX, 1330, 56, (1, 1, 1, a2))
        return
    bg(cr, sc.get('warm', 0.0)); header(cr); monitor(cr)
    if k == 's1':
        panel(cr)
        cr.save(); rrect(cr, MX, MY, MW, MH, 12); cr.clip()
        # onda de clock rolando
        cr.set_source_rgba(*hexc('#7CF5C4')); cr.set_line_width(5)
        per = 60; off = (t * 240) % per
        x = MX - off; yh, yl = MY + 120, MY + 180
        cr.move_to(x, yl)
        while x < MX + MW + per:
            cr.line_to(x, yh); cr.line_to(x + per / 2, yh); cr.line_to(x + per / 2, yl); cr.line_to(x + per, yl); x += per
        cr.stroke()
        cr.restore()
        hud(cr, "3,0 GHz", MX + 20, MY + 60, '#6ec6ff', ease((t - 0.4) / 0.3))
        ciclos = int(max(0, t - 2.6) * 3e9)
        hud(cr, f"ciclos: {ciclos:,}".replace(',', '.'), MX + MW - 20, MY + 60, '#ffffff', ease((t - 2.6) / 0.3), 30, right=True)
        # núcleos com tarefas
        a = ease((t - 5.4) / 0.4)
        if a > 0:
            for j in range(4):
                x = MX + 30 + j * 170; y = MY + 230
                on = ease((t - 5.6 - j * 0.35) / 0.3)
                cr.set_source_rgba(*hexc('#2b2640', a)); rrect(cr, x, y, 150, 140, 14); cr.fill()
                cr.set_source_rgba(*hexc('#6ec6ff', a * (0.2 + 0.8 * on))); rrect(cr, x + 6, y + 6, 138, 50, 10); cr.fill()
                font(cr, 26); cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(x + 20, y + 40); cr.show_text(f"núcleo {j + 1}")
                font(cr, 30); e = cr.text_extents(TASKS[j]); cr.set_source_rgba(1, 1, 1, a * on); cr.move_to(x + 75 - e[4] / 2, y + 110); cr.show_text(TASKS[j])
        cores = [0.5 + 0.5 * math.sin(t * 9 + j) if t > 5.6 + (j % 4) * 0.35 else 0.1 for j in range(8)]
        chip(cr, t, 'feliz' if t < 7.5 else 'marra', m, 58 + 6 * ease((t - 2) / 3), ghz=3.0, pulse=1.0, cores=cores if t > 5.4 else None)
    elif k == 's2':
        lag = t > 4.8
        tq = (math.floor(t / 0.3) * 0.3) if lag else t
        game(cr, tq * 200, t, enemies=True)
        hud(cr, "física + inimigos", MX + 20, MY + 60, '#6ec6ff', ease((t - 0.8) / 0.3), 30)
        cpu = 60 + 40 * ease((t - 4.4) / 0.6)
        gpu = 95 - 50 * ease((t - 4.8) / 0.8)
        hud(cr, f"CPU {int(cpu)}%", MX + MW - 20, MY + 60, '#ff5d5d' if cpu > 95 else '#6ec6ff', ease((t - 0.8) / 0.3), 34, right=True)
        hud(cr, f"GPU {int(gpu)}%", MX + MW - 20, MY + 125, '#7CF5C4', ease((t - 0.8) / 0.3), 34, right=True)
        # placa de vídeo esperando, entediada
        if t > 5.2:
            a = ease((t - 5.2) / 0.4)
            bx, by = MX + 40, MY + 110
            cr.set_source_rgba(0, 0, 0, 0.6 * a); rrect(cr, bx, by, 260, 120, 16); cr.fill()
            cr.set_source_rgba(*hexc('#2b2640', a)); rrect(cr, bx + 16, by + 20, 150, 80, 12); cr.fill()
            for fx in (bx + 55, bx + 125):
                cr.set_source_rgba(*hexc('#5b5575', a)); cr.arc(fx, by + 60, 28, 0, 2 * PI); cr.fill()
            font(cr, 34); cr.set_source_rgba(1, 1, 1, a)
            for j in range(3):
                ph = (t * 0.7 + j / 3) % 1.0
                font(cr, 22 + 12 * ph); cr.set_source_rgba(1, 1, 1, a * (1 - ph)); cr.move_to(bx + 180 + 25 * j, by + 70 - 50 * ph); cr.show_text("z")
            hud(cr, "esperando...", bx, by + 175, '#ffd166', a, 28)
        if t > 7.6:
            tag(cr, "GARGALO", CX, MY + MH - 40, '#ff5d7a', ease((t - 7.6) / 0.3), 50)
        mood = 'chefe' if t < 4.4 else ('esforco' if t < 7.6 else 'susto')
        chip(cr, t, mood, m, 66 + 10 * ease((t - 4.4) / 2), ghz=3.0, pulse=1.0 + 1.5 * lag, sweat=ease((t - 4.8) / 0.6) * 0.8, shake=0.25 * lag)
    elif k == 's3':
        dry = ease((t - 6.0) / 1.2)
        xsection(cr, t, dry, ease((t - 2.4) / 0.5))
        temp = 62 + 30 * ease((t - 6.2) / 2.2)
        mood = 'calmo' if t < 3.4 else ('alivio' if t < 6.0 else ('susto' if t < 7.4 else 'esforco'))
        chip(cr, t, mood, m, temp, heat=ease((t - 6.4) / 1.5), grill=ease((t - 7.4) / 0.5), smoke=ease((t - 7.2) / 0.8), sweat=ease((t - 6.6) / 0.5))
    elif k == 's4':
        u = ease((t - 1.6) / 1.4)
        ghz = 4.2 - 2.0 * u
        choppy = t > 3.0
        step = 0.35 if choppy else 1 / 30
        tq = math.floor(t / step) * step
        game(cr, tq * 200, t)
        temp = 99 - 12 * ease((t - 3.2) / 3)
        hud(cr, f"{int(round(temp))}°C", MX + 20, MY + 60, '#ff5d5d' if temp > 90 else '#ffd166', ease((t - 0.3) / 0.3), 40)
        hud(cr, f"{ghz:.1f} GHz".replace('.', ','), MX + MW - 20, MY + 60, '#6ec6ff', ease((t - 0.3) / 0.3), 40, right=True)
        if choppy:
            hud(cr, "travadinha", MX + MW - 20, MY + 125, '#ff5d5d', 0.4 + 0.6 * ((t % 0.7) < 0.35), 34, right=True)
        if t > 5.6:
            tag(cr, "eu chamo de autoproteção", CX, MY + MH - 40, '#7CF5C4', ease((t - 5.6) / 0.3), 42)
        mood = 'susto' if t < 1.6 else ('esforco' if t < 5.6 else 'marra')
        chip(cr, t, mood, m, temp, ghz=ghz, heat=0.8 - 0.5 * ease((t - 3.2) / 3), sweat=0.8, smoke=0.6 * (1 - ease((t - 3) / 2)))
    elif k == 'fast':
        # gotinha de pasta nova e programas fechando
        game(cr, t * 180, t, dim=0.35)
        nopen = 12 if t < 5.0 else max(3, 12 - int((t - 5.0) * 6))
        tray(cr, nopen, t, ease((t - 4.4) / 0.3))
        if t > 4.4:
            hud(cr, f"{nopen} programas no fundo", MX + 20, MY + 60, '#ffd166', ease((t - 4.4) / 0.3), 30)
        temp = 90 - 28 * ease((t - 2.4) / 2.5)
        cool = ease((t - 2.4) / 2.5)
        chip(cr, t, 'esforco' if t < 2.4 else ('alivio' if t < 7.4 else 'chefe'), m, temp, heat=0.6 * (1 - cool), sweat=0.6 * (1 - cool))
        # gota de pasta caindo na tampa
        if 0.6 < t < 5.0:
            p = ease((t - 0.6) / 0.9)
            yy = CY0 - 140 + p * 230
            a = 1 - ease((t - 4.4) / 0.6)
            cr.set_source_rgba(*hexc('#e6e6ee', a))
            if p < 1:
                cr.move_to(CX, yy - 30); cr.curve_to(CX + 18, yy, CX + 14, yy + 18, CX, yy + 18); cr.curve_to(CX - 14, yy + 18, CX - 18, yy, CX, yy - 30); cr.fill()
            else:
                cr.arc(CX, CY0 + 105, 14, 0, 2 * PI); cr.fill()
                tag(cr, "grão de ervilha", CX - 300, CY0 + 120, '#ffd166', a, 34)
        if t > 7.6:
            tag(cr, "chefe, não polvo", CX, MY + 200, '#ffd166', ease((t - 7.6) / 0.3), 48)
        bubble(cr, "PROCESSADOR", "Pasta nova de vez em quando, só uma gotinha. E fecha esses programas no fundo.", CX, 430, 900, *CPUC, t - 0.4)
        stage(cr, None, "DICA: PASTA E PROGRAMAS", '#7CF5C4', t)
        return
    stage(cr, sc['n'], sc['name'], sc['col'], t)
    bubble(cr, "PROCESSADOR", sc['txt'], CX, 430, 900, *CPUC, t - 0.5)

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
        for j, (si, tt) in enumerate([(0, 5.0), (1, 3.5), (1, 7.5), (2, 2.0), (2, 8.0), (3, 4.0), (3, 8.5), (4, 4.0), (4, 7.0), (5, 3.5), (5, 8.5), (6, 2.0)]):
            render_scene(SCENES[si], f'{WORK}/still{j}.png', only_t=tt)
    elif sys.argv[1] == 'scene':
        sc = SCENES[int(sys.argv[3])]; render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
    else:
        import json; json.dump(D, open(f'{WORK}/D.json', 'w'))
        with open(f'{WORK}/list.txt', 'w') as f:
            for sc in SCENES:
                render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
                f.write(f"file 'scene{sc['i']}.mp4'\n")
