# Biblioteca de personagens da "Oficina do Bernchick". Três estilos: adesivo, macio, retro.
import cairocffi as cairo, math, colorsys
PI = math.pi
INK = '#141414'

def hexc(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def shade(h, f):
    r, g, b, _ = hexc(h); hh, l, s = colorsys.rgb_to_hls(r, g, b)
    l = max(0, min(1, l * f if f < 1 else l + (1 - l) * (f - 1)))
    r, g, b = colorsys.hls_to_rgb(hh, l, s); return '#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))
def rrect(cr, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -PI / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, PI / 2)
    cr.arc(x + r, y + h - r, r, PI / 2, PI); cr.arc(x + r, y + r, r, PI, 3 * PI / 2); cr.close_path()
def ell(cr, x, y, rx, ry, a0=0, a1=2 * PI, neg=False):
    cr.save(); cr.translate(x, y); cr.scale(rx, ry); cr.new_sub_path()
    (cr.arc_negative if neg else cr.arc)(0, 0, 1, a0, a1); cr.restore()

RETRO = {'#ffd23f': '#f2c14e', '#2f6fde': '#3d5a80', '#e63946': '#c8423b', '#ff9f1c': '#e07a2f', '#f77f00': '#c8602a',
         '#b8c0cc': '#bdb6a6', '#d9dee6': '#d8d0bd', '#e8a87c': '#e0a77c', '#7b2cbf': '#6b4f7a', '#ffffff': '#f4ecd8',
         '#2ec4b6': '#5b8c85', '#5a3820': '#3b2a1e', '#222233': '#2a2a2a', '#2459b8': '#30476a', '#c1121f': '#9e2f28'}

class Pen:
    """Desenha formas no estilo escolhido. P = passada ('shadow', 'border', 'main')."""
    def __init__(self, cr, style, P):
        self.cr, self.style, self.P = cr, style, P
    def lw(self, w):
        return {'adesivo': w, 'macio': w * 0.62, 'retro': w * 1.15}[self.style]
    def fill(self, col, lw=9):
        cr, st, P = self.cr, self.style, self.P
        if P == 'shadow':
            cr.set_source_rgba(0, 0, 0, 0.28); cr.fill_preserve(); cr.set_line_width(lw + 26); cr.stroke(); return
        if P == 'border':
            cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); cr.set_line_width(lw + 26); cr.stroke(); return
        if st == 'retro': col = RETRO.get(col, col)
        if st == 'macio':
            x0, y0, x1, y1 = cr.fill_extents()
            g = cairo.LinearGradient(x0, y0, x0 + (x1 - x0) * 0.6, y1)
            g.add_color_stop_rgba(0, *hexc(shade(col, 1.18))); g.add_color_stop_rgba(0.55, *hexc(col)); g.add_color_stop_rgba(1, *hexc(shade(col, 0.78)))
            cr.set_source(g); cr.fill_preserve()
            cr.set_source_rgba(*hexc(shade(col, 0.42))); cr.set_line_width(self.lw(lw)); cr.stroke()
            return
        cr.set_source_rgba(*hexc(col)); cr.fill_preserve()
        cr.set_source_rgba(*hexc(INK)); cr.set_line_width(self.lw(lw)); cr.stroke()
    def ink(self, w=9, col=INK, a=1.0):
        cr = self.cr
        if self.style == 'macio' and col == INK: col = '#2a1a10'
        cr.set_source_rgba(*hexc(col, a)); cr.set_line_width(self.lw(w)); cr.stroke()
    def solid(self, col, a=1.0):
        if self.style == 'retro': col = RETRO.get(col, col)
        self.cr.set_source_rgba(*hexc(col, a)); self.cr.fill()
    def gloss(self, x, y, rx, ry, a=0.55):
        if self.style != 'macio' or self.P != 'main': return
        cr = self.cr; g = cairo.RadialGradient(x, y, 1, x, y, max(rx, ry))
        g.add_color_stop_rgba(0, 1, 1, 1, a); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        cr.save(); cr.translate(x, y); cr.scale(1, ry / rx); cr.translate(-x, -y)
        cr.set_source(g); cr.new_path(); cr.arc(x, y, rx, 0, 2 * PI); cr.fill(); cr.restore()

# ---------------------------------------------------------------- olhos
def eyes_bern(pen, expr, cx=0, cy=-292):
    cr = pen.cr; st = pen.style
    sep, rx, ry = 68, 62, 74
    look = {'feliz': (8, 6), 'bravo': (0, 10), 'chocado': (0, 0), 'desconfiado': (22, 4), 'rindo': (0, 0), 'cansado': (0, 14), 'confiante': (10, 6)}[expr]
    for d in (-1, 1):
        ex = cx + d * sep
        if expr == 'rindo':
            cr.new_path(); cr.move_to(ex - 42, cy + 10); cr.curve_to(ex - 20, cy - 40, ex + 20, cy - 40, ex + 42, cy + 10); pen.ink(14); continue
        erx, ery = (rx * 1.12, ry * 1.15) if expr == 'chocado' else (rx, ry)
        cr.new_path(); ell(cr, ex, cy, erx, ery)
        cr.set_source_rgba(*hexc('#fbf7ef' if st == 'retro' else '#ffffff')); cr.fill_preserve(); pen.ink(7)
        if st == 'retro':   # olho "torta" dos anos 30
            pr = 30 if expr != 'chocado' else 20
            px, py = ex + look[0] * 0.8, cy + look[1] + 6
            cr.new_path(); ell(cr, px, py, pr * 0.75, pr * 1.25); cr.set_source_rgba(*hexc(INK)); cr.fill()
            cr.new_path(); cr.move_to(px, py); cr.arc(px, py, pr * 1.3, -PI * 0.38, -PI * 0.22); cr.close_path(); cr.set_source_rgba(*hexc('#fbf7ef')); cr.fill()
        else:
            pr = 16 if expr == 'chocado' else 30
            px, py = ex + look[0], cy + look[1]
            if st == 'macio':
                g = cairo.RadialGradient(px, py - 6, 2, px, py, pr)
                g.add_color_stop_rgba(0, *hexc('#5a3a1a')); g.add_color_stop_rgba(0.55, *hexc('#2a1a10')); g.add_color_stop_rgba(1, *hexc('#0b0705'))
                cr.new_path(); cr.arc(px, py, pr, 0, 2 * PI); cr.set_source(g); cr.fill()
            else:
                cr.new_path(); cr.arc(px, py, pr, 0, 2 * PI); cr.set_source_rgba(*hexc(INK)); cr.fill()
            cr.new_path(); cr.arc(px - pr * 0.35, py - pr * 0.42, pr * 0.34, 0, 2 * PI); cr.set_source_rgba(1, 1, 1, 1); cr.fill()
            cr.new_path(); cr.arc(px + pr * 0.38, py + pr * 0.35, pr * 0.13, 0, 2 * PI); cr.fill()
        lid = {'desconfiado': 0.42, 'cansado': 0.5, 'bravo': 0.28}.get(expr, 0)
        if lid:
            cr.save(); cr.new_path(); ell(cr, ex, cy, erx, ery); cr.clip()
            cr.new_path()
            if expr == 'bravo':   # pálpebra inclinada
                yA = cy - ery + 2 * ery * (0.1 if d < 0 else 0.42); yB = cy - ery + 2 * ery * (0.42 if d < 0 else 0.1)
                cr.move_to(ex - erx - 5, cy - ery - 5); cr.line_to(ex + erx + 5, cy - ery - 5); cr.line_to(ex + erx + 5, yB); cr.line_to(ex - erx - 5, yA); cr.close_path()
            else:
                cr.rectangle(ex - erx - 5, cy - ery - 5, 2 * erx + 10, 2 * ery * lid + 5)
            pen.solid('#f2b700' if st != 'retro' else '#d9a63c')
            cr.restore()
            cr.new_path()
            if expr == 'bravo': cr.move_to(ex - erx, yA); cr.line_to(ex + erx, yB)
            else: cr.move_to(ex - erx, cy - ery + 2 * ery * lid); cr.line_to(ex + erx, cy - ery + 2 * ery * lid)
            pen.ink(7)
            cr.new_path(); ell(cr, ex, cy, erx, ery); pen.ink(7)

def brows_bern(pen, expr, cy=-292):
    cr = pen.cr
    spec = {'feliz': (-6, -6, -10), 'confiante': (-4, -14, -8), 'bravo': (22, -20, 0), 'chocado': (-28, -28, -10),
            'desconfiado': (-4, 10, 0), 'rindo': (-10, -10, -10), 'cansado': (12, 12, 0)}[expr]
    inner, outer, arch = spec
    for d in (-1, 1):
        ex = d * 68; y = cy - 86
        a = (ex - d * 44, y + inner * (1 if d < 0 else 1)); b = (ex + d * 44, y + (outer if d > 0 else -outer * 0 + outer))
        if expr == 'desconfiado' and d < 0: a, b = (ex + 44, y - 18), (ex - 44, y - 24)
        cr.new_path(); cr.move_to(*a); cr.curve_to(a[0] + (b[0] - a[0]) / 3, a[1] + arch, a[0] + 2 * (b[0] - a[0]) / 3, b[1] + arch, *b); pen.ink(13)

def beak_bern(pen, expr, cy=-212, talk=0.0):
    cr = pen.cr
    top = '#ff9f1c'; low = '#f77f00'
    o = {'feliz': 34, 'confiante': 18, 'bravo': 10, 'chocado': 70, 'desconfiado': 4, 'rindo': 78, 'cansado': 6}[expr] + 50 * talk
    smile = {'feliz': 1, 'confiante': 0.6, 'bravo': -0.6, 'chocado': 0, 'desconfiado': -0.2, 'rindo': 1, 'cansado': -0.3}[expr]
    w = 66
    # mandíbula inferior (abre)
    cr.new_path(); cr.move_to(-w + 6, cy + 4)
    cr.curve_to(-w * 0.5, cy + 6 + o + smile * 10, w * 0.5, cy + 6 + o + smile * 10, w - 6, cy + 4)
    cr.curve_to(w * 0.4, cy + 14, -w * 0.4, cy + 14, -w + 6, cy + 4); cr.close_path()
    pen.fill(low, 8)
    if pen.P == 'main' and o > 22:
        cr.new_path(); ell(cr, 0, cy + 8 + o * 0.55, w * 0.42, o * 0.3); pen.solid('#7a1f2b')
        cr.new_path(); ell(cr, 0, cy + 10 + o * 0.7, w * 0.3, o * 0.16); pen.solid('#ff6b81')
    # bico superior
    cr.new_path(); cr.move_to(-w, cy)
    cr.curve_to(-w * 0.5, cy - 44, w * 0.5, cy - 44, w, cy)
    cr.curve_to(w * 0.45, cy + 14 - smile * 8, -w * 0.45, cy + 14 - smile * 8, -w, cy); cr.close_path()
    pen.fill(top, 8)
    if pen.P == 'main':
        pen.gloss(-18, cy - 22, 26, 10, 0.7)
        cr.new_path(); cr.arc(-14, cy - 14, 4, 0, 2 * PI); cr.arc(14, cy - 14, 4, 0, 2 * PI); pen.solid(shade(top, 0.55))

# ---------------------------------------------------------------- Bernchick
def bernchick(cr, style, P, cx, by, s=1.0, expr='feliz', pose='chave', talk=0.0, tilt=0.0):
    pen = Pen(cr, style, P)
    cr.save(); cr.translate(cx, by); cr.rotate(tilt); cr.scale(s, s)
    for d in (-1, 1):   # pés
        cr.new_path(); cr.move_to(d * 70 - 58, 0); cr.curve_to(d * 70 - 58, -40, d * 70 + 58, -40, d * 70 + 62, 0); cr.close_path(); pen.fill('#ff9f1c')
    cr.new_path(); ell(cr, 0, -230, 190, 225); pen.fill('#ffd23f')   # corpo
    if P == 'main':
        cr.save(); cr.new_path(); ell(cr, 0, -230, 190, 225); cr.clip()
        cr.new_path(); cr.rectangle(-210, -170, 420, 240); pen.fill('#2f6fde', 8)
        for d in (-1, 1):
            cr.new_path(); cr.move_to(d * 74, -170); cr.line_to(d * 150, -300); cr.line_to(d * 118, -318); cr.line_to(d * 42, -170); cr.close_path(); pen.fill('#2f6fde', 7)
            cr.new_path(); cr.arc(d * 62, -182, 12, 0, 2 * PI); pen.fill('#ffd23f', 5)
        cr.new_path(); rrect(cr, -72, -140, 144, 72, 14); pen.fill('#2459b8', 6)
        cr.new_path(); rrect(cr, -56, -130, 112, 30, 8); pen.solid('#ffffff')
        cr.select_font_face('Anton'); cr.set_font_size(24); e = cr.text_extents('BERN'); cr.set_source_rgba(*hexc(INK)); cr.move_to(-e[4] / 2, -106); cr.show_text('BERN')
        cr.new_path(); ell(cr, 112, -108, 26, 13); cr.set_source_rgba(0, 0, 0, 0.16); cr.fill()
        if style == 'macio':   # sombra de oclusão embaixo e brilho no alto
            g = cairo.LinearGradient(0, -460, 0, -10); g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.75, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.22)
            cr.set_source(g); cr.paint()
        cr.restore()
        cr.new_path(); ell(cr, 0, -230, 190, 225); pen.ink(9)
        pen.gloss(-80, -390, 70, 34, 0.55)
    # topete
    for dx, ang in [(-30, -0.5), (0, 0), (30, 0.5)]:
        cr.save(); cr.translate(dx, -440); cr.rotate(ang)
        cr.new_path(); cr.move_to(0, 10); cr.curve_to(-26, -30, -10, -70, 0, -80); cr.curve_to(10, -70, 26, -30, 0, 10); cr.close_path(); pen.fill('#ffd23f', 7)
        cr.restore()
    # boné pra trás
    cr.new_path(); ell(cr, 0, -405, 150, 60, PI, 2 * PI); cr.close_path(); pen.fill('#e63946')
    cr.new_path(); rrect(cr, 96, -420, 112, 30, 14); pen.fill('#c1121f', 7)
    if P == 'main': pen.gloss(-50, -440, 50, 14, 0.5)
    # asa esquerda
    if pose == 'comemora':
        cr.save(); cr.translate(-170, -300); cr.rotate(-0.9); cr.new_path(); ell(cr, 0, -40, 46, 74); pen.fill('#ffd23f'); cr.restore()
    else:
        cr.new_path(); ell(cr, -185, -230, 48, 72); pen.fill('#ffd23f')
    if P == 'main':
        eyes_bern(pen, expr); brows_bern(pen, expr); beak_bern(pen, expr, talk=talk)
        cr.new_path()
        for d in (-1, 1): ell(cr, d * 132, -226, 26, 17)
        pen.solid('#ff7aa2', 0.45)
        if expr == 'bravo':   # veia
            cr.new_path(); x, y = 128, -372
            for a, b in [((x - 14, y), (x - 4, y - 4)), ((x + 4, y - 4), (x + 14, y)), ((x - 14, y + 18), (x - 4, y + 22)), ((x + 4, y + 22), (x + 14, y + 18))]:
                cr.move_to(*a); cr.line_to(*b)
            pen.ink(7, '#e63946')
        if expr == 'cansado':   # gota de suor
            cr.new_path(); x, y = 170, -380
            cr.move_to(x, y - 30); cr.curve_to(x + 20, y, x + 16, y + 18, x, y + 18); cr.curve_to(x - 16, y + 18, x - 20, y, x, y - 30)
            cr.set_source_rgba(*hexc('#5ec8ff')); cr.fill_preserve(); pen.ink(5)
    # asa direita + objeto
    if pose == 'chave':
        cr.save(); cr.translate(210, -250); cr.rotate(-0.55)
        cr.new_path(); rrect(cr, -14, -8, 28, 175, 12); pen.fill('#b8c0cc', 7)
        cr.new_path(); cr.arc(0, -22, 42, 0, 2 * PI); pen.fill('#b8c0cc', 7)
        if P == 'main':
            cr.new_path(); rrect(cr, -17, -72, 34, 46, 6); cr.set_source_rgba(*hexc('#00000000')); cr.set_operator(cairo.OPERATOR_SOURCE); cr.set_operator(cairo.OPERATOR_OVER)
            cr.new_path(); cr.rectangle(-16, -70, 32, 40); pen.solid('#ffd23f' if False else '#e9edf3')
            pen.gloss(-10, 60, 8, 50, 0.6)
        cr.restore()
        cr.new_path(); ell(cr, 186, -212, 48, 70); pen.fill('#ffd23f')
    elif pose == 'testa':   # asa na testa (facepalm)
        cr.save(); cr.translate(70, -350); cr.rotate(-1.25); cr.new_path(); ell(cr, 0, 0, 50, 92); pen.fill('#ffd23f'); cr.restore()
    elif pose == 'comemora':
        cr.save(); cr.translate(170, -300); cr.rotate(0.9); cr.new_path(); ell(cr, 0, -40, 46, 74); pen.fill('#ffd23f'); cr.restore()
    else:
        cr.new_path(); ell(cr, 185, -230, 48, 72); pen.fill('#ffd23f')
    cr.restore()

# ---------------------------------------------------------------- Motorista (forma triangular: exibido)
def motorista(cr, style, P, cx, by, s=1.0, expr='convencido'):
    pen = Pen(cr, style, P); skin = '#e8a87c'
    cr.save(); cr.translate(cx, by); cr.scale(s, s)
    for d in (-1, 1):
        cr.new_path(); rrect(cr, d * 44 - 26, -175, 52, 160, 24); pen.fill(skin)
        cr.new_path(); ell(cr, d * 50, -8, 60, 19); pen.fill('#2ec4b6', 7)
    cr.new_path(); cr.move_to(-100, -340); cr.line_to(100, -340); cr.line_to(110, -165); cr.line_to(-110, -165); cr.close_path(); pen.fill('#7b2cbf')
    # tronco em V (ombro largo, cintura fina)
    cr.new_path(); cr.move_to(-175, -640); cr.curve_to(-60, -672, 60, -672, 175, -640); cr.line_to(100, -335); cr.line_to(-100, -335); cr.close_path(); pen.fill('#ffffff')
    if P == 'main':
        cr.select_font_face('Anton'); cr.set_font_size(58); e = cr.text_extents('BORA'); cr.set_source_rgba(*hexc(RETRO['#e63946'] if style == 'retro' else '#e63946')); cr.move_to(-e[4] / 2, -470); cr.show_text('BORA')
        cr.new_path(); cr.move_to(-60, -662); cr.curve_to(-30, -620, 30, -620, 60, -662); pen.ink(8)
    # braço esquerdo dobrado com chaveiro, braço direito com celular
    cr.new_path(); cr.move_to(-178, -630); cr.curve_to(-250, -560, -250, -470, -200, -420); cr.line_to(-160, -440); cr.curve_to(-195, -490, -190, -560, -140, -600); cr.close_path(); pen.fill(skin)
    cr.new_path(); cr.arc(-182, -410, 28, 0, 2 * PI); pen.fill('#ffd23f', 7)
    cr.new_path(); rrect(cr, -188, -392, 14, 52, 6); pen.fill('#b8c0cc', 6)
    cr.new_path(); cr.move_to(176, -630); cr.curve_to(230, -560, 220, -470, 170, -420); cr.line_to(140, -446); cr.curve_to(170, -490, 175, -560, 135, -600); cr.close_path(); pen.fill(skin)
    cr.new_path(); rrect(cr, 120, -500, 66, 112, 14); pen.fill('#222233', 7)
    if P == 'main':
        cr.new_path(); rrect(cr, 129, -490, 48, 86, 8); pen.solid('#5ec8ff'); pen.gloss(140, -470, 14, 24, 0.8)
        cr.set_source_rgba(*hexc(INK, 0.6)); cr.set_line_width(5)
        for k in range(3): cr.new_path(); cr.arc(-182, -410, 48 + k * 11, PI * (0.85 + k * 0.1), PI * (1.35 + k * 0.1)); cr.stroke()
    cr.new_path(); rrect(cr, -38, -705, 76, 60, 20); pen.fill(skin)
    # cabeça em triângulo invertido (queixo pontudo)
    cr.new_path(); cr.move_to(-135, -880); cr.curve_to(-140, -760, -60, -700, 0, -690); cr.curve_to(60, -700, 140, -760, 135, -880); cr.curve_to(110, -960, -110, -960, -135, -880); cr.close_path(); pen.fill(skin)
    for d in (-1, 1): cr.new_path(); ell(cr, d * 138, -830, 22, 32); pen.fill(skin, 7)
    # topete pontudo pra cima/frente
    cr.new_path(); cr.move_to(-140, -870)
    pts = [(-120, -1010), (-80, -930), (-50, -1060), (-10, -940), (30, -1080), (60, -950), (120, -1040), (110, -930), (170, -960), (138, -880)]
    for p in pts: cr.line_to(*p)
    cr.curve_to(60, -920, -60, -920, -140, -870); cr.close_path(); pen.fill('#5a3820')
    if P == 'main':
        if style == 'macio': pen.gloss(-40, -980, 40, 14, 0.35)
        for d in (-1, 1):   # óculos na testa
            cr.new_path(); rrect(cr, d * 60 - 52, -905, 104, 44, 18); pen.solid('#141414')
            cr.new_path(); cr.move_to(d * 60 - 30, -895); cr.line_to(d * 60 - 12, -874); pen.ink(5, '#ffffff', 0.45)
        cr.new_path(); cr.move_to(-10, -885); cr.line_to(10, -885); pen.ink(8)
        for d in (-1, 1):   # olhos meio fechados, convencidos
            cr.new_path(); ell(cr, d * 55, -815, 34, 28); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); pen.ink(6)
            cr.new_path(); cr.arc(d * 55 + 8, -808, 13, 0, 2 * PI); cr.set_source_rgba(*hexc(INK)); cr.fill()
            cr.save(); cr.new_path(); ell(cr, d * 55, -815, 34, 28); cr.clip(); cr.rectangle(d * 55 - 40, -850, 80, 32); pen.solid(skin); cr.restore()
            cr.new_path(); cr.move_to(d * 55 - 34, -820); cr.line_to(d * 55 + 34, -820); pen.ink(6)
            cr.new_path(); cr.move_to(d * 55 - 36, -862 + (10 if d > 0 else 0)); cr.line_to(d * 55 + 32, -868 - (8 if d > 0 else 0)); pen.ink(11)
        cr.new_path(); cr.move_to(0, -800); cr.curve_to(-22, -765, 10, -758, 20, -768); pen.ink(6)
        cr.new_path(); cr.move_to(-58, -740); cr.curve_to(-18, -728, 40, -720, 74, -752); cr.curve_to(44, -700, -26, -704, -58, -740); cr.close_path()
        cr.set_source_rgba(*hexc('#5a1020')); cr.fill_preserve(); pen.ink(7)
        cr.new_path(); cr.move_to(-38, -735); cr.line_to(52, -730); cr.line_to(50, -720); cr.line_to(-34, -724); cr.close_path(); cr.set_source_rgba(1, 1, 1, 1); cr.fill()
        cr.set_source_rgba(0, 0, 0, 0.12)
        for k in range(24):
            a = PI * (0.2 + 0.6 * k / 23); cr.new_path(); cr.arc(95 * math.cos(a), -800 + 90 * math.sin(a), 3, 0, 2 * PI); cr.fill()
    cr.restore()

# ---------------------------------------------------------------- Parafusinho (hexágono/quadrado: firme)
def parafusinho(cr, style, P, cx, by, s=1.0, expr='feliz'):
    pen = Pen(cr, style, P)
    cr.save(); cr.translate(cx, by); cr.scale(s, s)
    for d in (-1, 1): cr.new_path(); ell(cr, d * 26, -6, 28, 12); pen.fill('#ff9f1c', 6)
    cr.new_path(); rrect(cr, -36, -170, 72, 170, 12); pen.fill('#b8c0cc')
    if P == 'main':
        for k in range(6): cr.new_path(); cr.move_to(-36, -150 + k * 24); cr.line_to(36, -138 + k * 24); pen.ink(6, INK, 0.5)
        pen.gloss(-14, -90, 8, 60, 0.6)
    for d in (-1, 1): cr.new_path(); rrect(cr, d * 48 - 12, -130, 24, 70, 12); pen.fill('#d9dee6', 6)
    cr.new_path()
    for k in range(6):
        a = PI / 6 + k * PI / 3; (cr.move_to if k == 0 else cr.line_to)(98 * math.cos(a), -238 + 72 * math.sin(a))
    cr.close_path(); pen.fill('#d9dee6')
    if P == 'main':
        pen.gloss(-40, -275, 34, 12, 0.7)
        for d in (-1, 1):
            cr.new_path(); ell(cr, d * 32, -242, 24, 30); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve(); pen.ink(6)
            cr.new_path(); cr.arc(d * 32 + 4, -238, 12, 0, 2 * PI); cr.set_source_rgba(*hexc(INK)); cr.fill()
            cr.new_path(); cr.arc(d * 32, -243, 4, 0, 2 * PI); cr.set_source_rgba(1, 1, 1, 1); cr.fill()
        cr.new_path(); cr.arc(0, -206, 16, 0.15 * PI, 0.85 * PI); pen.ink(6)
    cr.restore()

def draw_all(cr, style, fn):
    """fn(cr, style, P) desenha os personagens; aplica as passadas certas do estilo."""
    passes = {'adesivo': ['shadow', 'border', 'main'], 'macio': ['main'], 'retro': ['main']}[style]
    for P in passes:
        cr.save()
        if P == 'shadow': cr.translate(10, 12)
        fn(cr, style, P)
        cr.restore()
