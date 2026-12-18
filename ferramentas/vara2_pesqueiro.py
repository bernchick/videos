"""A vara de pesca, se ela falasse - Ep. 2: domingo no pesqueiro (por que só dá lambari).
Reaproveita o desenho de vara1_freio.py (vara, rosto, água, boia, peixe, etiquetas).
Uso: python3 vara2_pesqueiro.py stills|render|scene WORKDIR [i]  (WORKDIR com v0..v6.wav da narração)"""
import cairocffi as cairo, math, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vara1_freio as v1
from vara1_freio import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg,
                         scenery, rod, line, bobber, hook_bait, fish, stage, tag, mouth_at, VARAC, INK, CX, WATER_Y, D)

WORK = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/vara2'
LAMB = '#d9e2f0'   # lambari (prateado)
TIL = '#8fb0a0'    # peixão

def header(cr):
    font(cr, 38)
    txt = "A VARA DE PESCA, SE ELA FALASSE  •  EP. 2"
    e = cr.text_extents(txt); bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*INK); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

def sun(cr, x, y, t, r=70):
    cr.set_source_rgba(*hexc('#ffd166', 0.25)); cr.arc(x, y, r + 26 + 6 * math.sin(t * 4), 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#ffd166')); cr.arc(x, y, r, 0, 2 * PI); cr.fill()
    cr.set_source_rgba(*hexc('#ffb347')); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(10):
        b = k * 2 * PI / 10 + t * 0.6
        cr.move_to(x + (r + 14) * math.cos(b), y + (r + 14) * math.sin(b))
        cr.line_to(x + (r + 38) * math.cos(b), y + (r + 38) * math.sin(b)); cr.stroke()

def speaker(cr, x, y, t, loud=1.0):
    """caixa de som na margem, com ondas"""
    cr.set_source_rgba(*hexc('#2a2440')); rrect(cr, x - 50, y - 120, 100, 120, 14); cr.fill()
    for cy, r in ((y - 85, 22), (y - 35, 30)):
        cr.set_source_rgba(*hexc('#4a4466')); cr.arc(x, cy, r, 0, 2 * PI); cr.fill()
        pr = r * 0.5 * (1 + 0.25 * loud * math.sin(t * 40))
        cr.set_source_rgba(*hexc('#1d1a2e')); cr.arc(x, cy, pr, 0, 2 * PI); cr.fill()
    if loud > 0:
        cr.set_line_width(6)
        for k in range(3):
            ph = (t * 1.6 + k / 3) % 1
            cr.set_source_rgba(*hexc('#ff5d7a', (1 - ph) * loud))
            cr.new_sub_path(); cr.arc(x + 40, y - 60, 40 + 120 * ph, -0.6, 0.6); cr.stroke()

def notes(cr, x, y, t, a=1.0):
    for k in range(3):
        ph = (t * 0.7 + k / 3) % 1
        nx, ny = x + 60 * k + 20 * math.sin(t * 3 + k), y - 160 * ph
        cr.set_source_rgba(*hexc('#ffd166', a * (1 - ph)))
        cr.arc(nx, ny, 11, 0, 2 * PI); cr.fill()
        cr.set_line_width(5); cr.move_to(nx + 10, ny); cr.line_to(nx + 10, ny - 40); cr.line_to(nx + 26, ny - 30); cr.stroke()

def ripples(cr, x, y, t, a=1.0, n=4, speed=1.2, rmax=420):
    cr.set_line_width(5)
    for k in range(n):
        ph = (t * speed + k / n) % 1
        cr.set_source_rgba(1, 1, 1, a * 0.55 * (1 - ph))
        cr.save(); cr.translate(x, y); cr.scale(1, 0.55)
        cr.new_sub_path(); cr.arc(0, 0, 30 + rmax * ph, -0.9, 0.9); cr.restore(); cr.stroke()

def clock_badge(cr, txt, x, y, a=1.0):
    font(cr, 58); e = cr.text_extents(txt)
    cr.set_source_rgba(*hexc('#1d1a2e', 0.85 * a)); rrect(cr, x - e[4] / 2 - 30, y - 64, e[4] + 60, 86, 43); cr.fill()
    text_center(cr, txt, x, y, 58, hexc('#ffffff', a))

def phone(cr, x, y, w, h, a=1.0):
    cr.set_source_rgba(*hexc('#1d1a2e', a)); rrect(cr, x - w / 2 - 18, y - h / 2 - 18, w + 36, h + 36, 46); cr.fill()
    g = cairo.LinearGradient(0, y - h / 2, 0, y + h / 2)
    g.add_color_stop_rgba(0, *hexc('#8fd3ff', a)); g.add_color_stop_rgba(0.55, *hexc('#bfe8ff', a)); g.add_color_stop_rgba(0.56, *hexc('#3f9a55', a)); g.add_color_stop_rgba(1, *hexc('#2f7d43', a))
    cr.set_source(g); rrect(cr, x - w / 2, y - h / 2, w, h, 32); cr.fill()

SCENES = [
    dict(kind='hook'),
    dict(n=1, name='O HORÁRIO', col='#ffd166', kind='s1',
         txt="Dia quente? Peixe come cedinho e no fim da tarde."),
    dict(n=2, name='O BARULHO', col='#ff5d7a', kind='s2',
         txt="Ele sente vibração pela linha lateral. Gritou, espantou."),
    dict(n=3, name='A BOIA', col='#6ec6ff', kind='s3',
         txt="Isca lá em cima é do lambari. Regula a boia!"),
    dict(n=4, name='A CALMA', col='#7CF5C4', kind='s4',
         txt="Boia tremendo é beliscada. Afundou de vez? Fisga!"),
    dict(kind='foto'),
    dict(kind='end'),
]
for i, sc in enumerate(SCENES): sc['i'] = i; sc['d'] = D[i]

BX = 720   # x da boia

def frame(cr, sc, t):
    k = sc['kind']; i = sc['i']; m = mouth_at(i, t)
    if k == 'hook':
        bg(cr, 0.15); header(cr); scenery(cr, t)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 400); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Domingo no pesqueiro:", 0, -50, 70, (1, 1, 1, 0.92), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "SÓ DEU LAMBARI?", 0, 60, 100, hexc('#ffd166'))
        cr.restore()
        clock_badge(cr, "12:00", 870, 700, ease((t - 1.6) / 0.3))
        sun(cr, 870, 860 - 20 * ease((t - 1.6) / 0.5), t, 60)
        la = ease((t - 3.0) / 0.3)
        if la > 0:
            cr.save(); cr.translate(110, 1290); cr.scale(0.8, 0.8); cr.translate(-110, -1290)
            speaker(cr, 110, 1290, t, la); cr.restore()
            notes(cr, 160, 1150, t, la)
        tip = rod(cr, t, -1.0 + 0.05 * math.sin(t * 2), 0.1, 'susto' if 3.2 < t < 4.4 else ('marra' if t > 5.6 else 'fala'), m)
        line(cr, tip, (BX, WATER_Y), sag=60)
        bobber(cr, BX, WATER_Y, 4 * math.sin(t * 3))
        for q in range(3):
            fish(cr, BX + 40 + q * 90 + 30 * math.sin(t * 2 + q), WATER_Y + 90 + 40 * q, 0.35, 0, t + q, LAMB)
        tag(cr, "só lambari", CX + 140, 1530, '#7CF5C4', ease((t - 5.8) / 0.3), 50)
        return
    if k == 'foto':
        bg(cr, 0.2); header(cr)
        rev = ease((t - 3.6) / 0.6)     # 0 = foto, 1 = bastidor
        if rev > 0: scenery(cr, t)
        if rev < 1:
            a = 1 - rev
            s = ease_out_back(t / 0.45)
            cr.save(); cr.translate(CX, 1030); cr.scale(max(s, .001), max(s, .001)); cr.translate(-CX, -1030)
            phone(cr, CX, 1030, 520, 760, a)
            # "braço esticado": peixe enorme na frente da câmera
            cr.save(); rrect(cr, CX - 260, 650, 520, 760, 32); cr.clip()
            fish(cr, CX + 20, 1040, 2.7, -0.15, t * 0.2, LAMB)
            cr.set_source_rgba(*hexc('#f2c19a', a)); rrect(cr, CX - 40, 1090, 120, 330, 50); cr.fill()
            cr.set_source_rgba(*hexc('#e0a982', a)); rrect(cr, CX - 70, 1060, 170, 110, 50); cr.fill()
            cr.restore()
            text_center(cr, "#TUCUNARÉ 5KG", CX, 720, 46, hexc('#1d1a2e', a))
            text_center(cr, "♥ 3", CX - 190, 1380, 40, hexc('#ff5d7a', a))
            cr.restore()
            if t > 0.8:
                fl = max(0, 1 - (t - 0.8) / 0.25)
                if fl > 0: cr.set_source_rgba(1, 1, 1, fl * 0.8 * a); cr.paint()
        if rev > 0:
            # bastidor: braço esticado, lambari minúsculo perto da câmera
            camx, camy = 860, 1000
            cr.set_source_rgba(*hexc('#1d1a2e', rev)); rrect(cr, camx - 40, camy - 70, 80, 140, 16); cr.fill()
            cr.set_source_rgba(*hexc('#6ec6ff', rev)); cr.arc(camx - 40, camy - 40, 10, 0, 2 * PI); cr.fill()
            cr.set_source_rgba(*hexc('#f2c19a', rev)); cr.set_line_width(40); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.move_to(620, 1080); cr.line_to(700, 1010); cr.stroke()
            fish(cr, 650, 1010, 0.4, 0, t, LAMB)
            tag(cr, "8 cm", 650, 940, '#ffd166', rev, 48)
            cr.set_source_rgba(1, 1, 1, 0.5 * rev); cr.set_line_width(3); cr.set_dash([12, 10])
            cr.move_to(camx - 40, camy - 40); cr.line_to(660, 990); cr.stroke(); cr.set_dash([])
        tip = rod(cr, t, -1.15 + 0.05 * math.sin(t * 2), 0.15, 'marra' if t > 4.4 else 'fala', m,
                  base=(120, 1500), L=560 if rev < 1 else 700)
        a = ease((t - 4.3) / 0.3)
        cr.set_source_rgba(*hexc('#ffd166', a)); rrect(cr, CX - 300, 1600, 600, 100, 50); cr.fill()
        text_center(cr, "EU VI, TÁ?", CX, 1673, 60, hexc('#1d1a2e', a))
        bubble(cr, "VARA", "Braço esticado pra câmera: o lambari vira tucunaré.", CX, 420, 900, *VARAC, t - 0.4)
        return
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 470); cr.scale(max(s, .001), max(s, .001))
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "A CABELEIRA", 0, 60, 92, hexc('#ffd166'))
        text_center(cr, "NA CARRETILHA", 0, 160, 80, hexc('#ffd166'))
        cr.restore()
        rod(cr, t, -1.35 + 0.06 * math.sin(t * 2.2), 0.25, 'marra' if 3.0 < t < 4.0 else 'fala', m,
            base=(CX - 200, 1240), L=560)
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 1310, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 1382, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta: já voltou do", CX, 1530, 56, (1, 1, 1, a2))
        text_center(cr, "pesqueiro só com lambari?", CX, 1600, 52, (1, 1, 1, a2), cairo.FONT_WEIGHT_NORMAL)
        return

    bg(cr); header(cr)
    if k == 's1':
        u = ease((t - 0.8) / 4.0)                  # 6h -> 12h
        ang = PI * (1 - 0.5 * u)                   # sol sobe do horizonte até o topo
        sx, sy = CX + 420 * math.cos(ang) + 230, WATER_Y - 30 - 400 * math.sin(ang)
        sun(cr, sx, sy, t, 55 + 10 * u)
        scenery(cr, t)
        hh = 6 + int(round(6 * u))
        clock_badge(cr, f"{hh:02d}:00", 230, 720)
        depth = WATER_Y + 90 + 150 * u
        fish(cr, 860 + 30 * math.sin(t * 1.5), depth, 0.9, 0.35 * (1 - u) * math.sin(t * 3), t * (1.2 - u), TIL,
             'calmo', flip=False)
        if u > 0.9:
            text_center(cr, "zZz", 990, depth - 60, 46, hexc('#ffffff', 0.7 + 0.3 * math.sin(t * 3)))
        tip = rod(cr, t, -1.0, 0.08, 'esforco' if u > 0.95 else 'fala', m)
        line(cr, tip, (BX - 140, WATER_Y), sag=50)
        bobber(cr, BX - 140, WATER_Y, 3 * math.sin(t * 3))
        tag(cr, "cedinho e fim de tarde = hora boa", CX, 1530, '#ffd166', ease((t - 5.2) / 0.3), 42)
    elif k == 's2':
        scenery(cr, t)
        shout = 1.6 < t < 6.0
        if shout:
            s = ease_out_back((t - 1.6) / 0.3)
            cr.save(); cr.translate(250, 1010); cr.rotate(-0.08); cr.scale(max(s, .001), max(s, .001))
            text_center(cr, "PEGOOOU!!", 0, 0, 84, hexc('#ff5d7a'))
            cr.restore()
            if (t * 3) % 1 < 0.5:
                text_center(cr, "TUM", 120, 1250, 48, hexc('#ffd166'))
            ripples(cr, 280, WATER_Y + 20, t, ease((t - 1.8) / 0.3))
        flee = ease((t - 2.4) / 1.6)
        for q, (fx0, fy0, sz, col) in enumerate([(640, 130, 0.9, TIL), (820, 220, 0.7, TIL), (720, 290, 0.45, LAMB)]):
            fx = fx0 + 700 * flee + 10 * math.sin(t * 3 + q)
            fish(cr, fx, WATER_Y + fy0, sz, 0, t * (1 + 2 * flee) + q, col, flip=True)
        tip = rod(cr, t, -1.0, 0.08, 'susto' if shout else 'fala', m)
        line(cr, tip, (BX - 140, WATER_Y), sag=50)
        bobber(cr, BX - 140, WATER_Y, 3 * math.sin(t * 3))
        tag(cr, "linha lateral: sensor de vibração", CX, 1530, '#ff5d7a', ease((t - 4.4) / 0.3), 42)
    elif k == 's3':
        scenery(cr, t)
        reg = ease((t - 4.2) / 1.4)                # regulagem da boia
        bait_y = WATER_Y + 70 + 200 * reg
        # zonas
        za = ease((t - 0.5) / 0.3)
        font(cr, 30)
        cr.set_source_rgba(1, 1, 1, 0.75 * za); cr.move_to(870, WATER_Y + 60); cr.show_text("lambari")
        cr.move_to(870, WATER_Y + 290); cr.show_text("peixão")
        # lambaris no raso
        steal = 1.4 < t < 4.2
        for q in range(3):
            lx = BX - 60 + q * 70 + 25 * math.sin(t * 5 + q * 2)
            ly = WATER_Y + 60 + 18 * q
            if steal and reg < 0.1: lx = BX + 20 + 40 * q + 15 * math.sin(t * 12 + q); ly = WATER_Y + 80 + 12 * q
            fish(cr, lx, ly, 0.3, 0.3 * math.sin(t * 8 + q), t * 1.6 + q, LAMB, flip=(q % 2 == 0))
        # peixão no fundo, se aproxima quando a isca desce
        px = 900 - 160 * ease((t - 5.4) / 1.4)
        fish(cr, px, WATER_Y + 280, 0.75, 0, t, TIL)
        tip = rod(cr, t, -1.0, 0.08, 'fala' if t < 4.2 else ('esforco' if reg < 1 else 'feliz'), m)
        line(cr, tip, (BX, WATER_Y), sag=50)
        bobber(cr, BX, WATER_Y, 3 * math.sin(t * 3))
        cr.set_source_rgba(1, 1, 1, 0.6); cr.set_line_width(2)
        cr.move_to(BX, WATER_Y); cr.line_to(BX, bait_y); cr.stroke()
        if not (steal and reg < 0.1 and t > 2.6):
            hook_bait(cr, BX, bait_y)
        else:
            cr.set_source_rgba(*hexc('#c9c4dc')); cr.set_line_width(4)
            cr.new_sub_path(); cr.arc(BX, bait_y, 12, 0, PI); cr.stroke()
            tag(cr, "roubaram a isca", BX + 20, WATER_Y - 40, '#ffd166', ease((t - 2.6) / 0.3), 42)
        if reg > 0:
            # seta mostrando a isca descendo
            cr.set_source_rgba(*hexc('#6ec6ff', reg)); cr.set_line_width(8)
            cr.move_to(BX - 60, WATER_Y + 80); cr.line_to(BX - 60, WATER_Y + 210); cr.stroke()
            cr.move_to(BX - 80, WATER_Y + 200); cr.line_to(BX - 40, WATER_Y + 200); cr.line_to(BX - 60, WATER_Y + 235); cr.close_path(); cr.fill()
        tag(cr, "mais linha embaixo da boia = isca mais funda", CX, 1530, '#6ec6ff', ease((t - 5.6) / 0.3), 36)
    elif k == 's4':
        scenery(cr, t)
        sink, jerk = 4.4, 5.2
        if t < sink:
            dip = 6 * abs(math.sin(t * 17)) if t > 0.8 else 0
            tip = rod(cr, t, -1.0, 0.08, 'marra', m)
            line(cr, tip, (BX, WATER_Y + dip), sag=50)
            bobber(cr, BX, WATER_Y, dip)
            if t > 0.8:
                text_center(cr, "tic tic", BX + 120, WATER_Y - 60, 40, hexc('#ffffff', 0.8))
                fish(cr, BX + 70 + 10 * math.sin(t * 9), WATER_Y + 160, 0.3, 0, t * 2, LAMB, flip=True)
            tag(cr, "NÃO PUXA AINDA", CX + 120, 1000, '#ff5d7a', ease((t - 1.6) / 0.3) * (1 - ease((t - sink + 0.3) / 0.3)), 50)
        elif t < jerk:
            dip = 60 * ease((t - sink) / 0.3)
            tip = rod(cr, t, -1.0, 0.1, 'susto', m)
            line(cr, tip, (BX, WATER_Y + dip), sag=20)
            bobber(cr, BX, WATER_Y, dip)
            fish(cr, BX + 70, WATER_Y + 200, 0.8, 0.2, t, TIL, flip=True)
            tag(cr, "AFUNDOU!", CX + 120, 1000, '#ffd166', 1, 56)
        else:
            u = t - jerk; up = ease(u / 0.25)
            tip = rod(cr, t, -1.0 - 0.3 * up, 0.5 + 0.2 * math.sin(t * 6), 'esforco' if u < 1.0 else 'feliz', m)
            fx = BX + 80 + 15 * math.sin(t * 10)
            line(cr, tip, (fx - 50, WATER_Y + 190), 0)
            fish(cr, fx, WATER_Y + 200, 0.8, 0.2 * math.sin(t * 10), t, TIL)
            a = ease((u - 0.1) / 0.2); s = ease_out_back((u - 0.1) / 0.35)
            if a > 0:
                cr.save(); cr.translate(CX + 150, 1000); cr.scale(max(s, .001), max(s, .001))
                text_center(cr, "FISGOU!", 0, 0, 96, hexc('#ffd166', a)); cr.restore()
    stage(cr, sc['n'], sc['name'], sc['col'], t)
    bubble(cr, "VARA", sc['txt'], CX, 420, 900, *VARAC, t - 0.5)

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
    if sys.argv[1] == 'stills':
        for j, (si, tt) in enumerate([(0, 1.0), (0, 6.5), (1, 2.0), (1, 6.5), (2, 3.0), (2, 6.5), (3, 3.0), (3, 7.0),
                                      (4, 2.5), (4, 4.8), (4, 6.0), (5, 2.0), (5, 5.5), (6, 2.0)]):
            render_scene(SCENES[si], f'{WORK}/still{j}.png', only_t=tt)
    elif sys.argv[1] == 'scene':
        sc = SCENES[int(sys.argv[3])]; render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
    else:
        import json; json.dump(D, open(f'{WORK}/D.json', 'w'))
        with open(f'{WORK}/list.txt', 'w') as f:
            for sc in SCENES:
                render_scene(sc, f'{WORK}/scene{sc["i"]}.mp4')
                f.write(f"file 'scene{sc['i']}.mp4'\n")
