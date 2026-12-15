import cairocffi as cairo, math, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep1_motor import (W, H, FPS, PI, ease, ease_out_back, rrect, hexc, font, text_center, bubble, bg, face)

CX = W / 2
BX, BY, BW, BH = 90, 690, 900, 90     # barra de uso de memória
GB = BW / 8
SX, SY, SW, SH = 70, 920, 940, 250    # pente de RAM
DX, DY, DW, DH = 300, 1330, 480, 130  # SSD
COL = {'sis': '#6ec6ff', 'abas': '#ff8a3d', 'jogo': '#ff5d7a'}

def header(cr):
    font(cr, 38)
    txt = "SEU PC, SE ELE FALASSE  •  EP. 1"
    e = cr.text_extents(txt)
    bw = e[4] + 60
    cr.set_source_rgba(*hexc('#ffd166')); rrect(cr, W / 2 - bw / 2, 150, bw, 76, 38); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e')); cr.move_to(W / 2 - e[4] / 2, 202); cr.show_text(txt)

def fmt(x):
    return f"{x:.1f}".replace('.', ',').replace(',0', '')

def bar(cr, parts, t, over=None, alarm=0.0):
    """parts: lista (tipo, GB); over: (GB, x_offset) bloco do jogo tentando entrar."""
    cr.set_source_rgba(*hexc('#2b2640')); rrect(cr, BX - 10, BY - 10, BW + 20, BH + 20, 22); cr.fill()
    cr.set_source_rgba(*hexc('#120f20')); rrect(cr, BX, BY, BW, BH, 14); cr.fill()
    x = BX; used = 0
    for k, g in parts:
        if g <= 0.001: continue
        w = g * GB
        cr.set_source_rgba(*hexc(COL[k])); cr.rectangle(x, BY, min(w, BX + BW - x), BH); cr.fill()
        if k == 'abas':
            cr.set_source_rgba(*hexc('#1d1a2e', 0.35)); cr.set_line_width(3)
            n = int(g / 0.1)
            for j in range(1, n):
                xx = x + j * 0.1 * GB
                if xx < BX + BW: cr.move_to(xx, BY + 8); cr.line_to(xx, BY + BH - 8); cr.stroke()
        x += w; used += g
    cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(2)
    for j in range(1, 8):
        cr.move_to(BX + j * GB, BY + BH); cr.line_to(BX + j * GB, BY + BH + 14); cr.stroke()
    font(cr, 32); cr.set_source_rgba(1, 1, 1, 0.85); cr.move_to(BX, BY - 28)
    cr.show_text(f"memória em uso: {fmt(min(used, 8))} / 8 GB")
    if alarm > 0:
        cr.set_source_rgba(*hexc('#ff5d5d', alarm * (0.5 + 0.5 * math.sin(t * 18))))
        cr.set_line_width(8); rrect(cr, BX - 10, BY - 10, BW + 20, BH + 20, 22); cr.stroke()
    if over:
        g, off = over
        ox = x + off
        cr.set_source_rgba(*hexc(COL['jogo'], 0.92)); rrect(cr, ox, BY - 6, g * GB, BH + 12, 12); cr.fill()
        font(cr, 36); cr.set_source_rgba(*hexc('#1d1a2e')); cr.move_to(ox + 24, BY + 58); cr.show_text("JOGO: 6 GB")
    # legenda
    font(cr, 28); lx = BX
    for k, nm in (('sis', 'sistema'), ('abas', 'abas'), ('jogo', 'jogo')):
        cr.set_source_rgba(*hexc(COL[k])); cr.arc(lx + 12, BY + BH + 50, 11, 0, 2 * PI); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.7); cr.move_to(lx + 32, BY + BH + 60); cr.show_text(nm); lx += 190

def stick(cr, t, mood, shake=0.0, busy=0.3, sweat=0.0):
    sx = math.sin(t * 60) * shake * 10
    cr.save(); cr.translate(sx, math.cos(t * 47) * shake * 5)
    cr.set_source_rgba(0, 0, 0, 0.35); rrect(cr, SX + 8, SY + 14, SW, SH, 18); cr.fill()
    cr.set_source_rgba(*hexc('#2f7d4f')); rrect(cr, SX, SY, SW, SH, 18); cr.fill()
    # contatos dourados
    cr.set_source_rgba(*hexc('#e8b84a'))
    for j in range(40):
        x = SX + 30 + j * 22
        if abs(x - (SX + SW * 0.42)) < 14: continue
        cr.rectangle(x, SY + SH - 42, 14, 36); cr.fill()
    # chips com LED de atividade
    for side in (0, 1):
        for j in range(4):
            x = SX + 30 + j * 82 + side * 560
            cr.set_source_rgba(*hexc('#15131f')); rrect(cr, x, SY + 30, 70, 150, 8); cr.fill()
            on = (math.sin(t * (9 + j * 2.3 + side * 3) + j) + 1) / 2 < busy
            cr.set_source_rgba(*hexc('#7CF5C4', 0.9 if on else 0.15)); cr.arc(x + 35, SY + 160, 6, 0, 2 * PI); cr.fill()
    # etiqueta com rosto
    cr.set_source_rgba(*hexc('#ece8f5')); rrect(cr, CX - 125, SY + 22, 250, 170, 26); cr.fill()
    font(cr, 22); cr.set_source_rgba(*hexc('#6b6680')); cr.move_to(CX - 40, SY + 52); cr.show_text("8 GB")
    face(cr, CX, SY + 112, mood, t)
    if sweat > 0:
        for k, (dx, ph) in enumerate(((-140, 0.0), (135, 0.45))):
            yy = SY + 10 + ((t * 0.9 + ph) % 1.0) * 90
            cr.set_source_rgba(*hexc('#8fd3ff', sweat * 0.9))
            cr.move_to(CX + dx, yy - 20); cr.curve_to(CX + dx + 16, yy, CX + dx + 12, yy + 16, CX + dx, yy + 16)
            cr.curve_to(CX + dx - 12, yy + 16, CX + dx - 16, yy, CX + dx, yy - 20); cr.fill()
    cr.restore()

def ssd(cr, t, act=0.0, label=True):
    a = 0.45 + 0.55 * min(1, act * 3)
    cr.set_source_rgba(*hexc('#3a3550', a)); rrect(cr, DX, DY, DW, DH, 18); cr.fill()
    cr.set_source_rgba(*hexc('#5b5575', a)); rrect(cr, DX + 20, DY + 24, 150, DH - 48, 10); cr.fill()
    led = act > 0 and (t * 7) % 1 < 0.5
    cr.set_source_rgba(*hexc('#ffd166' if led else '#4a4560')); cr.arc(DX + DW - 40, DY + 40, 12, 0, 2 * PI); cr.fill()
    font(cr, 40); cr.set_source_rgba(1, 1, 1, a); cr.move_to(DX + 200, DY + 80); cr.show_text("SSD")
    if label:
        font(cr, 28); cr.set_source_rgba(1, 1, 1, 0.6 * a + 0.1)
        text_center(cr, "memória virtual (bem mais lenta)", CX, DY + DH + 48, 30, (1, 1, 1, 0.45 + 0.4 * min(1, act * 3)),
                    cairo.FONT_WEIGHT_NORMAL)

def spinner(cr, x, y, t, a):
    cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(8):
        ang = k * PI / 4 + t * 5
        cr.set_source_rgba(1, 1, 1, a * (0.15 + 0.85 * k / 8))
        cr.move_to(x + 18 * math.cos(ang), y + 18 * math.sin(ang)); cr.line_to(x + 34 * math.cos(ang), y + 34 * math.sin(ang)); cr.stroke()

def packets(cr, t, a, n=5):
    # blocos laranja/azuis descendo da RAM pro SSD
    for i in range(n):
        u = ((t * 0.8) + i / n) % 1.0
        x = CX - 120 + (i % 3) * 110; y = SY + SH + 10 + u * (DY - SY - SH - 20)
        cr.set_source_rgba(*hexc(COL['abas'] if i % 2 else COL['sis'], a * (1 - u * 0.4)))
        rrect(cr, x, y, 46, 30, 6); cr.fill()

def stage(cr, n, name, col, t):
    a = ease(t / 0.3)
    font(cr, 64)
    txt = f"{n}/4  {name}"
    e = cr.text_extents(txt)
    bw = e[4] + 80
    cr.set_source_rgba(*hexc(col, a)); rrect(cr, CX - bw / 2, 1590, bw, 100, 50); cr.fill()
    cr.set_source_rgba(*hexc('#1d1a2e', a)); cr.move_to(CX - e[4] / 2, 1663); cr.show_text(txt)

RAMC = (hexc('#ffffff'), hexc('#1d1a2e'), hexc('#2f9d62'))

VOICE = [4.33, 6.19, 6.68, 5.87, 7.17, 7.59, 5.65]
D = [round(v + 0.8, 2) for v in VOICE]
BONK = 3.3  # momento do "não cabe" na cena 3

SCENES = [
    dict(d=D[0], kind='hook'),
    dict(d=D[1], n=1, name='LIGOU O PC', col='#6ec6ff', kind='s1',
         txt="Ligou o PC e o sistema já sentou em 3,5 GB. Nem abri nada."),
    dict(d=D[2], n=2, name='30 ABAS', col='#ff8a3d', kind='s2',
         txt="30 abas abertas. Cada uma come um pedaço. Até a receita de 2019."),
    dict(d=D[3], n=3, name='ABRIU O JOGO', col='#ff5d7a', kind='s3', warm=0.35,
         txt="O jogo quer 6 GB. Sobrou 1,5. NÃO CABE."),
    dict(d=D[4], n=4, name='MEMÓRIA VIRTUAL', col='#ffd166', kind='s4', warm=0.2,
         txt="Mando parte pro SSD. Só que ele é bem mais lento. Por isso trava."),
    dict(d=D[5], kind='fast'),
    dict(d=D[6], kind='end'),
]

def frame(cr, sc, t):
    k = sc.get('kind')
    if k == 'hook':
        bg(cr); header(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 380); cr.scale(s, s)
        text_center(cr, "Seu PC tem 8 GB de RAM.", 0, -30, 66, (1, 1, 1, 0.92), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        a = ease((t - 2.6) / 0.3)
        s2 = ease_out_back((t - 2.6) / 0.45) if t > 2.6 else 0.001
        cr.save(); cr.translate(CX, 500); cr.scale(max(s2, 0.001), max(s2, 0.001))
        text_center(cr, "ISSO NÃO É MUITO.", 0, 0, 84, hexc('#ffd166', a))
        cr.restore()
        stick(cr, t, 'calmo' if t < 2.6 else 'susto', busy=0.2)
        ssd(cr, t, 0, label=False)
        return
    if k == 'fast':
        bg(cr); header(cr)
        abas = 0.5 * (1 - ease((t - 1.0) / 1.0))
        jogo = 6 * (1 - ease((t - 1.0) / 1.0)) if t < 4.0 else 0
        sis = 1.5 + 2.0 * ease((t - 1.6) / 0.8)
        off = t > 4.2
        if off:
            fade = ease((t - 4.2) / 0.5)
            sis *= (1 - fade); jogo = 0; abas = 0
        bar(cr, [('sis', sis), ('abas', abas), ('jogo', jogo)], t)
        mood = 'alivio' if t < 4.2 else 'tonto'
        stick(cr, t, mood, busy=0.0 if off else 0.3)
        if off:
            a = ease((t - 4.4) / 0.4)
            cr.set_source_rgba(0, 0, 0, 0.35 * a); cr.rectangle(0, 880, W, 340); cr.fill()
            text_center(cr, "desligou = esqueci tudo", CX, 1290, 52, hexc('#ffd166', a))
        ssd(cr, t, 0, label=False)
        bubble(cr, "RAM", "Fecha as abas que não usa. E desligou? Esqueci tudo.", CX, 420, 900, *RAMC, t - 0.4)
        a = ease((t - 0.2) / 0.3)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 290, 1590, 580, 100, 50); cr.fill()
        text_center(cr, "RAM = VOLÁTIL", CX, 1663, 60, hexc('#1d1a2e', a))
        return
    if k == 'end':
        bg(cr)
        s = ease_out_back(t / 0.45)
        cr.save(); cr.translate(CX, 640); cr.scale(s, s)
        text_center(cr, "Próximo episódio:", 0, -60, 64, (1, 1, 1, 0.9), cairo.FONT_WEIGHT_NORMAL)
        text_center(cr, "A PLACA DE VÍDEO", 0, 60, 100, hexc('#ffd166'))
        text_center(cr, "(a diva da casa)", 0, 150, 50, (1, 1, 1, 0.75), cairo.FONT_WEIGHT_NORMAL)
        cr.restore()
        a = ease((t - 0.6) / 0.4)
        cr.set_source_rgba(*hexc('#7CF5C4', a)); rrect(cr, CX - 310, 1000, 620, 110, 55); cr.fill()
        text_center(cr, "Segue pra não perder", CX, 1072, 52, hexc('#0e2a22', a))
        a2 = ease((t - 1.1) / 0.4)
        text_center(cr, "Comenta quantas abas", CX, 1260, 56, (1, 1, 1, a2))
        text_center(cr, "você tem abertas agora", CX, 1330, 56, (1, 1, 1, a2))
        return
    bg(cr, sc.get('warm', 0.0)); header(cr)
    if k == 's1':
        g = 3.5 * ease((t - 0.6) / 1.6)
        bar(cr, [('sis', g)], t)
        stick(cr, t, 'calmo' if t < 2.4 else 'forca', busy=0.2 + 0.3 * ease(t / 2))
        ssd(cr, t, 0)
    elif k == 's2':
        n = min(30, int(max(0, t - 0.6) / 0.11))
        bar(cr, [('sis', 3.5), ('abas', n * 0.1)], t)
        stick(cr, t, 'forca' if n < 30 else 'susto', busy=0.5, sweat=ease((t - 3) / 1))
        ssd(cr, t, 0)
    elif k == 's3':
        slide = 900 * (1 - ease((t - 0.6) / (BONK - 0.6))) if t < BONK else 0
        bump = 30 * math.sin((t - BONK) * 25) * max(0, 1 - (t - BONK) / 0.6) if t > BONK else 0
        alarm = ease((t - BONK) / 0.2)
        bar(cr, [('sis', 3.5), ('abas', 3.0)], t, over=(6, slide + bump), alarm=alarm)
        if t > BONK:
            text_center(cr, "NÃO CABE!", CX, BY + BH + 135, 64, hexc('#ff5d5d', alarm))
        stick(cr, t, 'susto' if t > BONK - 0.3 else 'forca', shake=0.6 * max(0, 1 - abs(t - BONK) / 1.0),
              busy=0.9, sweat=1)
        ssd(cr, t, 0)
    elif k == 's4':
        p = ease((t - 0.8) / 2.4)
        bar(cr, [('sis', 3.5 - 2.0 * p), ('abas', 3.0 - 2.5 * p), ('jogo', 6.0 * ease((t - 2.6) / 1.2))], t,
            alarm=0.4 if t < 1 else 0)
        stick(cr, t, 'tonto' if t > 1.0 else 'susto', busy=1.0, sweat=0.7)
        packets(cr, t, ease((t - 0.8) / 0.3) * (1 - ease((t - 5.2) / 0.5)))
        ssd(cr, t, 1.0)
        a = ease((t - 3.2) / 0.3)
        spinner(cr, DX + DW + 90, DY + DH / 2, t, a)
        font(cr, 30); cr.set_source_rgba(1, 1, 1, a * 0.85); cr.move_to(DX + DW + 30, DY + DH + 10); cr.show_text("travando...")
    stage(cr, sc['n'], sc['name'], sc['col'], t)
    bubble(cr, "RAM", sc['txt'], CX, 420, 900, *RAMC, t - 0.5)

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
    os.makedirs('ram', exist_ok=True)
    if sys.argv[1] == 'stills':
        for i, (si, tt) in enumerate([(0, 3.5), (2, 5.0), (3, 3.6), (4, 4.5), (5, 2.5), (5, 5.5)]):
            render_scene(SCENES[si], f'ram/still{i}.png', only_t=tt)
    else:
        with open('ram/list.txt', 'w') as f:
            for i, sc in enumerate(SCENES):
                render_scene(sc, f'ram/scene{i}.mp4')
                f.write(f"file 'scene{i}.mp4'\n")
