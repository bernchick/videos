"""A bola, se ela falasse - Ep. 3: o pênalti (0,4 s, goleiro escolhe o canto antes, onde a coruja dorme, paradinha, cavadinha).
Uso: python3 bola3_penalti.py stills|scene N WORKDIR  (WORKDIR com v0..v6.wav da narração)"""
import cairocffi as cairo, math, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg)
import bola1_curva as b1   # bola-personagem, rosto, boca e durações (lê WORKDIR/v*.wav)
from bola1_curva import ball, arrow, BR, BALLC

CX = W / 2
D = b1.D; mouth_at = b1.mouth_at
GL, GR, GT, GB = 150, 930, 820, 1360       # gol visto de frente (traves, travessão, linha)
SPOT = (CX, 1500)                           # marca do pênalti (perto da câmera)

def header(cr):
    font(cr, 38)
    txt = "A BOLA, SE ELA FALASSE  •  EP. 3"
    e = cr.text_extents(txt); bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

def stage(cr, n, name, col, t):
    a = ease(t / 0.3); font(cr, 64)
    txt = f"{n}/4  {name}" if n else name
    e = cr.text_extents(txt); bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1630, bw, 100, 50); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1703); cr.show_text(txt)

def field(cr, shake=0.0, t=0.0):
    """gramado em perspectiva + rede (fundo do gol)"""
    cr.set_source_rgba(*hexc('#2a8046')); cr.move_to(0, GB - 40); cr.line_to(W, GB - 40); cr.line_to(W, H); cr.line_to(0, H); cr.close_path(); cr.fill()
    for k in range(5):
        y0 = GB - 40 + (k ** 1.6) * 40
        cr.set_source_rgba(*hexc('#2f8f4e', 0.8)); cr.rectangle(0, y0, W, 18 + k * 10); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.6); cr.set_line_width(6)
    cr.move_to(0, GB + 2); cr.line_to(W, GB + 2); cr.stroke()                    # linha do gol
    cr.move_to(-200, H); cr.line_to(40, GB + 110); cr.line_to(W - 40, GB + 110); cr.line_to(W + 200, H); cr.stroke()  # área
    cr.set_source_rgba(1, 1, 1, 0.85); cr.save(); cr.translate(*SPOT); cr.scale(1, 0.35); cr.arc(0, 60, 24, 0, 2 * PI); cr.restore(); cr.fill()
    sx = math.sin(t * 50) * shake * 10
    cr.save(); cr.translate(sx, 0)
    cr.set_source_rgba(1, 1, 1, 0.12); cr.rectangle(GL, GT, GR - GL, GB - GT); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.3); cr.set_line_width(2)
    for j in range(1, 20):
        x = GL + j * (GR - GL) / 20; cr.move_to(x, GT); cr.line_to(x, GB); cr.stroke()
    for j in range(1, 14):
        y = GT + j * (GB - GT) / 14; cr.move_to(GL, y); cr.line_to(GR, y); cr.stroke()
    cr.restore()

def posts(cr, shake=0.0, t=0.0):
    sx = math.sin(t * 50) * shake * 10
    cr.save(); cr.translate(sx, 0)
    cr.set_source_rgba(*hexc('#f4f2fa')); cr.set_line_width(22); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(GL, GB); cr.line_to(GL, GT); cr.line_to(GR, GT); cr.line_to(GR, GB); cr.stroke()
    cr.restore()

def keeper(cr, x, t, dive=0.0, side=1, wobble=0.0, catch=False):
    """goleiro genérico de frente (sem rosto, sem marca). dive 0..1 = mergulho pro lado 'side'"""
    u = ease(min(1, max(0, dive)))
    kx = x + side * 210 * u + math.sin(t * 7) * 18 * wobble
    ky = GB - 10 - 110 * math.sin(PI * min(1, u * 1.15)) * (1 if u < 1 else 0.3) + 60 * u
    cr.save(); cr.translate(kx, ky - 240); cr.rotate(side * 1.3 * u); cr.translate(0, 240)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(*hexc('#2b2640')); cr.set_line_width(30)
    for s in (-1, 1):   # pernas
        cr.move_to(s * 22, -190); cr.line_to(s * (48 + 20 * u), -90); cr.line_to(s * (52 + 30 * u), 0); cr.stroke()
    cr.set_source_rgba(*hexc('#ff8a3d')); rrect(cr, -62, -360, 124, 180, 34); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', 0.25)); cr.rectangle(-62, -250, 124, 14); cr.fill()
    cr.set_source_rgba(*hexc('#ff8a3d')); cr.set_line_width(26)
    up = 1 if (u > 0.2 or catch) else 0
    for s in (-1, 1):   # braços
        hx = s * (120 + 40 * up) if not catch else s * 55
        hy = -300 - (170 * up if not catch else 70) + (0 if up else 120) + math.sin(t * 6 + s) * 10
        cr.move_to(s * 50, -330); cr.line_to(hx, hy); cr.stroke()
        cr.set_source_rgba(*hexc('#7CF5C4')); cr.arc(hx, hy, 28, 0, 2 * PI); cr.fill()
        cr.set_source_rgba(*hexc('#ff8a3d'))
    cr.set_source_rgba(*hexc('#f2c19a')); cr.arc(0, -410, 48, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.arc(0, -422, 48, PI, 2 * PI); cr.fill()
    cr.restore()

def fly(u, tx, ty, h=120):
    """bola saindo da marca (perto da câmera) até o gol (longe): posição e raio em perspectiva"""
    u = max(0, min(1, u))
    x = SPOT[0] + (tx - SPOT[0]) * u
    y = SPOT[1] + (ty - SPOT[1]) * u - h * 4 * u * (1 - u)
    r = BR * (1.2 - 0.78 * u ** 0.8)
    return x, y, r

def chip(cr, x, y, txt, col, a, size=50, fg='#1d1a2e'):
    if a <= 0: return
    font(cr, size); e = cr.text_extents(txt); bw = e[4] + 60
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, x - bw / 2, y - size * 0.95, bw, size * 1.5, size * 0.75); cr.fill()
    cr.set_source_rgba(*hexc(fg, a)); cr.move_to(x - e[4] / 2, y + size * 0.15); cr.show_text(txt)

def owl(cr, x, y, t, a=1.0):
    """corujinha genérica dormindo no cantinho"""
    cr.set_source_rgba(*hexc('#a07a55', a)); cr.save(); cr.translate(x, y); cr.scale(1, 1.15); cr.arc(0, 0, 40, 0, 2 * PI); cr.restore(); cr.fill()
    for s in (-1, 1):
        cr.move_to(x + s * 30, y - 34); cr.line_to(x + s * 40, y - 62); cr.line_to(x + s * 12, y - 44); cr.close_path(); cr.fill()
        cr.set_source_rgba(*hexc('#f4e6c8', a)); cr.arc(x + s * 16, y - 8, 15, 0, 2 * PI); cr.fill()
        cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.set_line_width(4)
        cr.new_sub_path(); cr.arc(x + s * 16, y - 10, 8, 0.15 * PI, 0.85 * PI); cr.stroke()
        cr.set_source_rgba(*hexc('#a07a55', a))
    cr.set_source_rgba(*hexc('#ffd166', a)); cr.move_to(x - 7, y + 6); cr.line_to(x + 7, y + 6); cr.line_to(x, y + 18); cr.close_path(); cr.fill()
    font(cr, 34); cr.set_source_rgba(1, 1, 1, a * 0.85)
    for j in range(3):
        ph = (t * 0.7 + j / 3) % 1
        cr.move_to(x + 40 + ph * 50, y - 50 - ph * 70); cr.show_text("z")

def boot(cr, x, y, s=1.0, a=1.0):
    """chuteira genérica de lado, vindo da câmera"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.set_source_rgba(*hexc('#ff5d7a', a))
    cr.move_to(-150, 20); cr.curve_to(-150, -60, -60, -70, 0, -60); cr.line_to(60, -120); cr.line_to(150, -120)
    cr.line_to(150, 30); cr.line_to(-140, 40); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc('#f2f0f8', a)); cr.rectangle(-150, 30, 300, 26); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a * 0.5)); cr.set_line_width(5)
    for j in range(3): cr.move_to(-10 + j * 30, -55 - j * 18); cr.line_to(30 + j * 30, -40 - j * 18); cr.stroke()
    cr.restore()

SCENES = [
    dict(kind='hook'),
    dict(n=1, name='O TEMPO', col='#6ec6ff', kind='s1',
         txt="Chute forte: eu cruzo os 11 metros em menos de meio segundo."),
    dict(n=2, name='O GOLEIRO', col='#ff8a3d', kind='s2',
         txt="Ele não espera eu sair. Escolhe o canto antes!"),
    dict(n=3, name='O CANTO', col='#7CF5C4', kind='s3',
         txt="Cantinho de cima: onde a coruja dorme. Mirou demais? Arquibancada."),
    dict(n=4, name='A PARADINHA', col='#ff5d7a', kind='s4',
         txt="Travar na corrida pode. E o goleiro: um pé na linha!"),
    dict(n=0, name='A CAVADINHA', col='#ffd166', kind='s5',
         txt="Goleiro pulou cedo? Devagarinho, no meio. Gênio ou meme."),
    dict(kind='end'),
]
for i, sc in enumerate(SCENES): sc['i'] = i; sc['d'] = D[i]

def frame(cr, sc, t):
    k = sc['kind']; i = sc['i']; m = mouth_at(i, t)
    if k == 'hook':
        bg(cr); header(cr)
        field(cr)
        keeper(cr, CX, t, wobble=1.0)
        posts(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 420); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Hoje é dia de", 0, -40, 70, (1, 1, 1, 0.92), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "PÊNALTI", 0, 95, 120, hexc('#ffd166'))
        cr.restore()
        tremor = math.sin(t * 40) * 4 * (1 if t > 3.5 else 0.3)
        ball(cr, SPOT[0] + tremor, SPOT[1], t, 0.3, 'fala' if t < 4.5 else 'susto', m, r=BR * 1.2)
        a = ease((t - 4.5) / 0.3)
        if a > 0:   # gota de suor
            cr.set_source_rgba(*hexc('#8fd3ff', a)); cr.move_to(SPOT[0] + 120, SPOT[1] - 150)
            cr.curve_to(SPOT[0] + 140, SPOT[1] - 110, SPOT[0] + 140, SPOT[1] - 90, SPOT[0] + 120, SPOT[1] - 90)
            cr.curve_to(SPOT[0] + 100, SPOT[1] - 90, SPOT[0] + 100, SPOT[1] - 110, SPOT[0] + 120, SPOT[1] - 150); cr.fill()
            chip(cr, CX, 1730, "o mais nervoso sou eu", '#1d1a2e', a * 0.9, 50, '#ff5d7a')
        return
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 560); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "O GOL DE CABEÇA", 0, 60, 96, hexc('#ffd166'))
        cr.restore()
        ball(cr, CX, 880 - abs(math.sin(t * 3)) * 40, t, t * 0.8, 'marra' if 2.0 < t < 3.6 else 'fala', m, r=110)
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 1100, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 1172, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta: você bate", CX, 1350, 56, (1, 1, 1, a2))
        text_center(cr, "no CANTO ou no MEIO?", CX, 1425, 56, hexc('#ffd166', a2))
        return
    bg(cr); header(cr)
    if k == 's1':
        # chute em câmera lenta: 0,4 s reais esticados em 2,4 s; o goleiro chega atrasado
        T0, SL = 1.2, 2.4
        u = (t - T0) / SL
        real = max(0, min(0.4, u * 0.4))
        tx, ty = GR - 110, GT + 120
        kd = max(0, (real - 0.25) / 0.9)        # goleiro só começa a reagir depois de ~0,2 s
        shake = max(0, 1 - (t - T0 - SL) / 0.6) if u >= 1 else 0
        field(cr, shake, t)
        keeper(cr, CX, t, kd, 1)
        x, y, r = fly(u, tx, ty, 160)
        mood = 'fala' if u <= 0 else ('susto' if u < 1 else 'marra')
        ball(cr, x, y, t, 0.3 + max(0, u) * 9, mood, m, r=r)
        posts(cr, shake, t)
        if 0 < u < 1:
            for j in range(4):   # rastro
                x2, y2, r2 = fly(u - 0.04 * (j + 1), tx, ty, 160)
                cr.set_source_rgba(1, 1, 1, 0.18 - j * 0.04); cr.arc(x2, y2, r2, 0, 2 * PI); cr.fill()
        chip(cr, 230, 700, "%.2f s" % real, '#1d1a2e', 1.0, 58, '#ffd166')
        if 0 < u < 1:
            text_center(cr, "câmera lenta", 820, 712, 40, (1, 1, 1, 0.7), cairo.FONT_WEIGHT_NORMAL)
        a = ease((t - T0 - SL - 0.3) / 0.3)
        chip(cr, CX, 1560, "≈100 km/h → 11 m em 0,4 s", '#6ec6ff', a, 46)
    elif k == 's2':
        # goleiro escolhe a esquerda antes do chute; a bola vai pra direita
        T0 = 2.4
        kd = max(0, (t - 1.4) / 0.9)
        u = (t - T0) / 0.9
        tx, ty = GR - 130, GB - 110
        shake = max(0, 1 - (t - T0 - 0.9) / 0.6) if u >= 1 else 0
        field(cr, shake, t)
        a0 = ease((t - 0.3) / 0.3) * (1 - ease((t - 1.4) / 0.2))
        if a0 > 0:   # olhando o corpo do batedor
            font(cr, 120); cr.set_source_rgba(*hexc('#ffd166', a0))
            for s in (-1, 1): cr.move_to(CX + s * 300 - 30, 1080 + 12 * math.sin(t * 8 + s)); cr.show_text("?")
        keeper(cr, CX, t, kd, -1)
        x, y, r = fly(u, tx, ty, 60)
        ball(cr, x, y, t, 0.3 + max(0, u) * 8, 'fala' if u < 1 else 'marra', m, r=r)
        posts(cr, shake, t)
        a = ease((t - 1.5) / 0.3)
        chip(cr, 300, 740, "pulou ANTES", '#ff8a3d', a * (1 - ease((t - 4.0) / 0.3)), 50)
        a2 = ease((t - 4.2) / 0.3)
        chip(cr, CX, 740, "chute contra chute", '#1d1a2e', a2, 54, '#ffd166')
    elif k == 's3':
        field(cr)
        a = ease((t - 0.4) / 0.4)
        for gx in (GL + 90, GR - 90):    # cantinhos de cima
            cr.set_source_rgba(*hexc('#7CF5C4', 0.35 * a * (0.7 + 0.3 * math.sin(t * 6)))); cr.rectangle(gx - 80, GT + 10, 160, 150); cr.fill()
        owl(cr, GL + 90, GT + 90, t, a)
        keeper(cr, CX, t, max(0, (t - 1.6) / 0.6) * 0.75, 1)
        # 1º chute: cantinho (u de 1.4 a 2.2); 2º chute: por cima (4.6 a 5.6)
        if t < 4.2:
            u = (t - 1.4) / 0.8
            x, y, r = fly(u, GR - 90, GT + 80, 140)
            ball(cr, x, y, t, 0.3 + max(0, u) * 9, 'fala' if u < 1 else 'marra', m, r=r)
            posts(cr, max(0, 1 - (t - 2.2) / 0.6) if u >= 1 else 0, t)
            chip(cr, CX, 740, "onde a coruja dorme", '#7CF5C4', ease((t - 2.3) / 0.3) * (1 - ease((t - 4.0) / 0.2)), 50)
        else:
            u = (t - 4.6) / 1.0
            x, y, r = fly(u, GR + 160, GT - 380, 300)
            posts(cr)
            ball(cr, x, y, t, 0.3 + max(0, u) * 9, 'fala' if u < 0 else ('susto' if u < 1 else 'tonto'), m, r=r)
            chip(cr, CX, 740, "ARQUIBANCADA", '#ff5d7a', ease((t - 5.4) / 0.3), 56)
            text_center(cr, "a culpa é de quem?", CX, 1570, 48, (1, 1, 1, 0.85 * ease((t - 6.3) / 0.3)), cairo.FONT_WEIGHT_NORMAL)
    elif k == 's4':
        # corrida: a chuteira vem, TRAVA, o goleiro balança mas fica na linha; chute no canto
        field(cr)
        stop0, stop1, kick = 1.2, 2.6, 3.4
        if t < stop0: bx = -260 + 420 * (t / stop0)
        elif t < stop1: bx = 160 + 8 * math.sin(t * 20) * (t < stop0 + 0.2)
        else: bx = 160 + 200 * min(1, (t - stop1) / (kick - stop1))
        ksd = 0
        keeper(cr, CX, t, ksd, 1, wobble=1.0 if stop0 < t < kick + 0.3 else 0.2)
        u = (t - kick) / 0.7
        x, y, r = fly(u, GL + 150, GB - 120, 60)
        ball(cr, x, y, t, 0.3 + max(0, u) * 8, 'susto' if stop0 < t < kick else ('marra' if u >= 1 else 'fala'), m, r=r)
        posts(cr, max(0, 1 - (t - kick - 0.7) / 0.6) if u >= 1 else 0, t)
        if t < kick + 0.2:
            boot(cr, bx, 1560, 0.9, 1 - ease((t - kick) / 0.2))
        a = ease((t - stop0) / 0.15) * (1 - ease((t - stop1) / 0.2))
        chip(cr, CX, 740, "TRAVOU!", '#ff5d7a', a, 64)
        a2 = ease((t - 5.3) / 0.3)
        if a2 > 0:   # pé na linha
            cr.set_source_rgba(*hexc('#ffd166', a2)); cr.set_line_width(8)
            cr.new_sub_path(); cr.arc(CX + 55, GB - 5, 60, 0, 2 * PI); cr.stroke()
            arrow(cr, CX + 300, GB - 230, CX + 110, GB - 40, '#ffd166', a2, 12)
            chip(cr, CX + 260, GB - 300, "1 pé na linha", '#ffd166', a2, 46)
        a3 = ease((t - 2.8) / 0.3) * (1 - ease((t - 5.1) / 0.2))
        chip(cr, CX, 740, "na corrida: pode", '#7CF5C4', a3, 52)
    elif k == 's5':
        field(cr)
        if t < 5.4:   # deu certo: goleiro mergulha, bola de cavadinha no meio
            kd = max(0, (t - 0.8) / 0.8)
            keeper(cr, CX, t, kd, 1)
            u = (t - 1.2) / 2.6
            x, y, r = fly(u, CX - 20, GT + 160, 520)
            ball(cr, x, y, t, 0.3 + max(0, u) * 2.5, 'feliz' if u < 1 else 'marra', m, r=r)
            posts(cr)
            chip(cr, CX, 740, "GÊNIO", '#7CF5C4', ease((t - 3.9) / 0.3), 64)
        else:         # deu errado: goleiro fica parado e pega no colo
            tt = t - 5.4
            u = tt / 2.4
            x, y, r = fly(u, CX, GB - 330, 520)
            caught = u >= 1
            keeper(cr, CX, t, 0, 1, catch=caught)
            ball(cr, x, y, t, 0.3 + min(1, max(0, u)) * 2.5, 'fala' if not caught else 'tonto', m, r=r)
            posts(cr)
            chip(cr, CX, 740, "MEME", '#ff5d7a', ease((tt - 2.5) / 0.3), 64)
            text_center(cr, "goleiro ficou parado", CX, 860, 44, (1, 1, 1, 0.8 * ease((tt - 0.2) / 0.3)), cairo.FONT_WEIGHT_NORMAL)
    stage(cr, sc['n'], sc['name'], sc['col'], t)
    bubble(cr, "BOLA", sc['txt'], CX, 420, 900, *BALLC, t - 0.5)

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
        frame(cr, sc, f / FPS); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() != 0: sys.exit('ffmpeg failed')

if __name__ == '__main__':
    WORK = b1.WORK
    if sys.argv[1] == 'stills':
        for j, (si, tt) in enumerate([(0, 2.0), (0, 5.5), (1, 0.8), (1, 2.4), (1, 4.6), (2, 1.0), (2, 2.8), (2, 5.0),
                                      (3, 1.8), (3, 3.0), (3, 6.6), (4, 1.8), (4, 3.8), (4, 6.5), (5, 2.5), (5, 4.5), (5, 8.5), (6, 3.0)]):
            render_scene(SCENES[si], f'{WORK}/still{j:02d}.png', only_t=tt)
    elif sys.argv[1] == 'scene':
        sc = SCENES[int(sys.argv[3])]; render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
