# Gera as opções de estilo (cena completa) e a folha de expressões.
import cairocffi as cairo, math, random, sys
from chars import *

W, H = 1080, 1350

def panel_text(cr, txt, x, y, size, family, col=INK, weight=cairo.FONT_WEIGHT_BOLD, align='c'):
    cr.select_font_face(family, cairo.FONT_SLANT_NORMAL, weight); cr.set_font_size(size)
    e = cr.text_extents(txt); xx = x - e[4] / 2 if align == 'c' else x
    cr.set_source_rgba(*hexc(col)); cr.move_to(xx, y); cr.show_text(txt); return e[4]

def bg_adesivo(cr):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, *hexc('#2b3a55')); g.add_color_stop_rgba(1, *hexc('#1b2438'))
    cr.set_source(g); cr.paint()
    cr.set_source_rgba(1, 1, 1, 0.04)
    for y in range(0, 1000, 70):
        for x in range(((y // 70) % 2) * 35 - 35, W, 70): rrect(cr, x + 3, y + 3, 64, 64, 6); cr.fill()
    pegboard(cr, 'adesivo'); tires(cr, 'adesivo')
    cr.set_source_rgba(*hexc('#8d99ae')); cr.rectangle(0, 1000, W, H - 1000); cr.fill()
    cr.set_source_rgba(*hexc(INK)); cr.set_line_width(8); cr.move_to(0, 1000); cr.line_to(W, 1000); cr.stroke()

def bg_macio(cr):
    g = cairo.LinearGradient(0, 0, 0, 1000); g.add_color_stop_rgba(0, *hexc('#ffb36b')); g.add_color_stop_rgba(1, *hexc('#e0703f'))
    cr.set_source(g); cr.rectangle(0, 0, W, 1000); cr.fill()
    # luz de janela entrando
    cr.save(); cr.set_source_rgba(1, 0.95, 0.8, 0.18)
    for k in range(3):
        cr.new_path(); cr.move_to(80 + k * 150, 0); cr.line_to(180 + k * 150, 0); cr.line_to(520 + k * 150, 1000); cr.line_to(400 + k * 150, 1000); cr.close_path(); cr.fill()
    cr.restore()
    # ripas de madeira na parede
    cr.set_source_rgba(0.45, 0.18, 0.05, 0.10); cr.set_line_width(3)
    for x in range(0, W, 90): cr.move_to(x, 0); cr.line_to(x, 1000); cr.stroke()
    pegboard(cr, 'macio'); tires(cr, 'macio')
    g2 = cairo.LinearGradient(0, 1000, 0, H); g2.add_color_stop_rgba(0, *hexc('#6b4a3a')); g2.add_color_stop_rgba(1, *hexc('#3d2a22'))
    cr.set_source(g2); cr.rectangle(0, 1000, W, H - 1000); cr.fill()
    g3 = cairo.LinearGradient(0, 960, 0, 1040); g3.add_color_stop_rgba(0, 0, 0, 0, 0); g3.add_color_stop_rgba(1, 0, 0, 0, 0.25)
    cr.set_source(g3); cr.rectangle(0, 960, W, 80); cr.fill()
    # vinheta
    rg = cairo.RadialGradient(W / 2, H * 0.45, 300, W / 2, H * 0.45, 950)
    rg.add_color_stop_rgba(0, 0, 0, 0, 0); rg.add_color_stop_rgba(1, 0.15, 0.03, 0, 0.45)
    cr.set_source(rg); cr.paint()

def bg_retro(cr):
    cr.set_source_rgba(*hexc('#efe3c4')); cr.paint()
    random.seed(3)
    # retícula
    for y in range(0, 1000, 18):
        for x in range((y // 18 % 2) * 9, W, 18):
            r = 2.6 * (1 - y / 1000) + 0.6
            cr.set_source_rgba(*hexc('#c8423b', 0.16)); cr.arc(x, y, r, 0, 2 * PI); cr.fill()
    pegboard(cr, 'retro'); tires(cr, 'retro')
    cr.set_source_rgba(*hexc('#d8c69b')); cr.rectangle(0, 1000, W, H - 1000); cr.fill()
    cr.set_source_rgba(*hexc(INK)); cr.set_line_width(10); cr.move_to(0, 1000); cr.line_to(W, 1000); cr.stroke()
    cr.set_source_rgba(*hexc(INK, 0.25)); cr.set_line_width(4)
    for y in (1060, 1140, 1240): cr.move_to(0, y); cr.line_to(W, y); cr.stroke()

def grain(surf, amount=10, seed=1):
    import numpy as np
    buf = np.ndarray(shape=(H, W, 4), dtype=np.uint8, buffer=surf.get_data())
    rng = np.random.default_rng(seed); n = rng.integers(-amount, amount + 1, size=(H, W, 1), dtype=np.int16)
    buf[:, :, :3] = np.clip(buf[:, :, :3].astype(np.int16) + n, 0, 255).astype(np.uint8)
    surf.mark_dirty()

def pegboard(cr, style):
    pen = Pen(cr, style, 'main')
    cr.new_path(); rrect(cr, 660, 330, 360, 290, 16); pen.fill('#c98a4b', 7)
    cr.set_source_rgba(0, 0, 0, 0.22)
    for y in range(355, 610, 32):
        for x in range(684, 1005, 32): cr.new_path(); cr.arc(x, y, 4, 0, 2 * PI); cr.fill()
    for x, h, c in [(705, 170, '#b8c0cc'), (772, 130, '#e63946'), (840, 190, '#b8c0cc'), (908, 150, '#2f6fde'), (975, 120, '#ffd23f')]:
        cr.new_path(); rrect(cr, x - 10, 365, 20, h, 8); pen.fill(c, 5)

def tires(cr, style):
    pen = Pen(cr, style, 'main')
    for k in range(3):
        y = 970 - k * 66
        cr.new_path(); ell(cr, 110, y, 112, 40); pen.fill('#2b2b33', 7)
        cr.new_path(); ell(cr, 110, y, 50, 15); pen.solid('#141414')

def ground_shadows(cr, style):
    a = {'adesivo': 0.18, 'macio': 0.35, 'retro': 0.25}[style]
    for x, rx in [(250, 150), (575, 190), (915, 90)]:
        if style == 'macio':
            g = cairo.RadialGradient(x, 1095, 5, x, 1095, rx); g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
            cr.save(); cr.translate(x, 1095); cr.scale(1, 0.18); cr.translate(-x, -1095); cr.set_source(g); cr.arc(x, 1095, rx, 0, 2 * PI); cr.fill(); cr.restore()
        else:
            cr.new_path(); ell(cr, x, 1095, rx, 22); cr.set_source_rgba(0, 0, 0, a); cr.fill()

def sign(cr, style):
    if style == 'retro':
        cr.new_path(); rrect(cr, 120, 50, 840, 170, 85); cr.set_source_rgba(*hexc('#c8423b')); cr.fill_preserve(); cr.set_source_rgba(*hexc(INK)); cr.set_line_width(10); cr.stroke()
        cr.new_path(); rrect(cr, 140, 70, 800, 130, 65); cr.set_source_rgba(*hexc('#efe3c4')); cr.set_line_width(4); cr.stroke()
        panel_text(cr, 'Oficina do', 540, 118, 40, 'Young Serif', '#efe3c4')
        panel_text(cr, 'BERNCHICK', 540, 186, 72, 'Gloock', '#efe3c4')
        return
    if style == 'macio':
        g = cairo.LinearGradient(0, 50, 0, 210); g.add_color_stop_rgba(0, *hexc('#3b2a5a')); g.add_color_stop_rgba(1, *hexc('#24183d'))
        cr.new_path(); rrect(cr, 130, 58, 820, 150, 40); cr.set_source_rgba(0, 0, 0, 0.25); cr.fill()
        cr.new_path(); rrect(cr, 130, 50, 820, 150, 40); cr.set_source(g); cr.fill()
        # letreiro "neon"
        cr.select_font_face('Bricolage Grotesque', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(84)
        t = 'Oficina do Bernchick'; e = cr.text_extents(t); x = 540 - e[4] / 2
        for w, a in [(22, 0.12), (12, 0.25)]:
            cr.move_to(x, 156); cr.text_path(t); cr.set_source_rgba(1, 0.82, 0.25, a); cr.set_line_width(w); cr.stroke()
        cr.move_to(x, 156); cr.set_source_rgba(*hexc('#ffe58a')); cr.show_text(t)
        return
    cr.new_path(); rrect(cr, 140, 60, 800, 150, 30); cr.set_source_rgba(0, 0, 0, 0.35); cr.fill()
    cr.new_path(); rrect(cr, 130, 50, 800, 150, 30); cr.set_source_rgba(*hexc('#ffd23f')); cr.fill_preserve(); cr.set_source_rgba(*hexc(INK)); cr.set_line_width(9); cr.stroke()
    panel_text(cr, 'OFICINA DO BERNCHICK', 530, 158, 76, 'Anton')

def footer(cr, style, letter, name, desc):
    col = {'adesivo': ('#ffd23f', INK), 'macio': ('#24183d', '#ffe58a'), 'retro': ('#141414', '#efe3c4')}[style]
    cr.new_path(); rrect(cr, 60, 1180, W - 120, 120, 26); cr.set_source_rgba(*hexc(col[0])); cr.fill()
    if style == 'adesivo':
        cr.new_path(); rrect(cr, 60, 1180, W - 120, 120, 26); cr.set_source_rgba(*hexc(INK)); cr.set_line_width(7); cr.stroke()
    fam = {'adesivo': 'Anton', 'macio': 'Bricolage Grotesque', 'retro': 'Gloock'}[style]
    panel_text(cr, f'{letter} · {name}', 540, 1236, 50, fam, col[1])
    panel_text(cr, desc, 540, 1278, 26, 'Outfit', col[1], cairo.FONT_WEIGHT_NORMAL)

def cast(cr, style, P):
    motorista(cr, style, P, 215, 1090, 0.76)
    bernchick(cr, style, P, 595, 1100, 0.92, expr='feliz')
    parafusinho(cr, style, P, 915, 1090, 0.88)

def scene(style, letter, name, desc, out):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(surf)
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    {'adesivo': bg_adesivo, 'macio': bg_macio, 'retro': bg_retro}[style](cr)
    ground_shadows(cr, style)
    draw_all(cr, style, cast)
    sign(cr, style)
    footer(cr, style, letter, name, desc)
    if style == 'retro': grain(surf, 14, 2)
    if style == 'macio': grain(surf, 4, 5)
    surf.write_to_png(out)

def expressions(style, out):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(surf)
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(*hexc('#f6f1e7')); cr.paint()
    cr.set_source_rgba(*hexc('#e9e1d2'))
    for y in range(0, H, 40):
        for x in range((y // 40 % 2) * 20, W, 40): cr.new_path(); cr.arc(x, y, 2, 0, 2 * PI); cr.fill()
    panel_text(cr, 'BERNCHICK', 70, 120, 84, 'Anton', INK, align='l')
    panel_text(cr, 'folha de expressões  ·  ficha de modelo 01', 72, 162, 28, 'Outfit', '#6b6258', cairo.FONT_WEIGHT_NORMAL, align='l')
    # silhueta (teste de leitura)
    cr.save(); cr.translate(900, 175); cr.scale(0.22, 0.22)
    sil = Pen(cr, 'adesivo', 'shadow')
    cr.restore()
    items = [('feliz', 'chave', 'feliz'), ('confiante', 'chave', 'confiante'), ('bravo', 'nada', 'bravo'),
             ('chocado', 'comemora', 'chocado'), ('desconfiado', 'nada', 'desconfiado'), ('cansado', 'testa', 'de saco cheio')]
    cw, ch = 320, 500; x0, y0 = 60, 220
    for i, (ex, pose, label) in enumerate(items):
        c, r = i % 3, i // 3
        x = x0 + c * (cw + 20); y = y0 + r * (ch + 20)
        cr.new_path(); rrect(cr, x, y, cw, ch, 28); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve()
        cr.set_source_rgba(*hexc('#d9cfbd')); cr.set_line_width(3); cr.stroke()
        cr.save(); cr.new_path(); rrect(cr, x, y, cw, ch, 28); cr.clip()
        draw_all(cr, style, lambda cr_, st, P, x=x, y=y, ex=ex, pose=pose: bernchick(cr_, st, P, x + cw / 2 - 10, y + ch - 90, 0.6, expr=ex, pose=pose))
        cr.restore()
        panel_text(cr, label.upper(), x + cw / 2, y + ch - 34, 30, 'Anton', INK)
        panel_text(cr, f'0{i+1}', x + 26, y + 46, 22, 'Outfit', '#a89c88', cairo.FONT_WEIGHT_NORMAL, align='l')
    surf.write_to_png(out)

if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'cenas':
        scene('adesivo', 'A', 'ADESIVO', 'contorno grosso + borda branca, cores chapadas (o que já usamos)', 'opcao_A_adesivo.png')
        scene('macio', 'B', 'Macio', 'volume com luz e sombra, cara de animação de cinema', 'opcao_B_macio.png')
        scene('retro', 'C', 'Retrô', 'desenho dos anos 30: papel, retícula, olho "de torta"', 'opcao_C_retro.png')
    else:
        expressions(sys.argv[2] if len(sys.argv) > 2 else 'adesivo', 'expressoes.png')
