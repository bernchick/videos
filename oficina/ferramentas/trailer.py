# Trailer "O Desafio do Galo Cromado": vídeo do Gemini em 1080p + título + legenda com nome + tela final.
import subprocess, math, numpy as np, cv2, cairocffi as cairo, sys
W, H, FPS = 1080, 1920, 24
SRC_DUR = 10.0266
END = 2.8
TOT = SRC_DUR + END
PI = math.pi
def hexc(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -PI / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, PI / 2)
    cr.arc(x + r, y + h - r, r, PI / 2, PI); cr.arc(x + r, y + r, r, PI, 3 * PI / 2); cr.close_path()
def back(x):
    x = max(0, min(1, x)); c = 1.9; return max(0.01, 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2)
def tw(cr, s, size, fam='Anton'):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size); return cr.text_extents(s)[4]
def outl(cr, s, x, y, size, fill, stroke=16, fam='Anton'):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    cr.move_to(x, y); cr.text_path(s); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(stroke); cr.stroke_preserve(); cr.set_source_rgba(*hexc(fill)); cr.fill()

WHO = {'bora': ('BORA', '#c77dff'), 'bern': ('BERNCHICK', '#ffd23f'), 'galo': ('GALO CROMADO', '#ff5a5f')}
CH = [(0.0, 0.66, 'bora', 'Meu clássico'), (0.66, 2.8, 'bora', 'tá um brinco!'),
      (2.85, 3.55, 'bern', 'Lindo.'), (3.55, 4.28, 'bern', 'Agora só falta'), (4.28, 5.2, 'bern', 'pagar, hein?'),
      (5.22, 6.05, 'galo', 'Que lata velha'), (6.05, 6.58, 'galo', 'é essa?'),
      (6.58, 7.52, 'bora', 'Lata velha?'), (7.52, 8.26, 'bora', 'Esse carro ganha'), (8.26, 9.18, 'bora', 'do seu fácil!'),
      (9.18, SRC_DUR, 'bern', 'Começou!')]
HL = {'brinco!', 'pagar,', 'velha', 'velha?', 'fácil!', 'começou!'}

def captions(cr, t):
    for a, b, who, txt in CH:
        if a <= t < b:
            nm, col = WHO[who]; size = 92; sp = tw(cr, ' ', size); words = txt.split()
            k = back((t - a) / 0.12) * 0.15 + 0.85; cy = 1330
            cr.save(); cr.translate(W / 2, cy); cr.scale(k, k); cr.translate(-W / 2, -cy)
            cr.select_font_face('Anton'); cr.set_font_size(34); e = cr.text_extents(nm)
            rrect(cr, W / 2 - e[4] / 2 - 22, cy - 130, e[4] + 44, 52, 26); cr.set_source_rgba(*hexc(col)); cr.fill_preserve()
            cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(5); cr.stroke(); cr.move_to(W / 2 - e[4] / 2, cy - 91); cr.show_text(nm)
            lw = sum(tw(cr, w.upper(), size) for w in words) + sp * (len(words) - 1); x = W / 2 - lw / 2
            for w in words:
                outl(cr, w.upper(), x, cy + 35, size, col if w.lower() in HL else '#ffffff', 18); x += tw(cr, w.upper(), size) + sp
            cr.restore(); return

def title(cr, t):
    if t >= 2.7: return
    k = back(t / 0.35) * (min(1, (2.7 - t) / 0.25))
    k = max(k, 0.01)
    cr.save(); cr.translate(W / 2, 330); cr.scale(k, k); cr.translate(-W / 2, -330)
    s = 'EM BREVE'; w = tw(cr, s, 40)
    rrect(cr, W / 2 - w / 2 - 26, 236, w + 52, 62, 31); cr.set_source_rgba(*hexc('#ff5a5f')); cr.fill_preserve()
    cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(6); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 1); cr.move_to(W / 2 - w / 2, 283); cr.show_text(s)
    for s, y, size, col in [('O DESAFIO DO', 380, 72, '#ffffff'), ('GALO CROMADO', 480, 104, '#ffd23f')]:
        w = tw(cr, s, size); outl(cr, s, W / 2 - w / 2, y, size, col, 20)
    cr.restore()

def endcard(cr, t):
    lt = t - SRC_DUR
    k = back(lt / 0.4)
    cr.save(); cr.translate(W / 2, 760); cr.scale(k, k); cr.translate(-W / 2, -760)
    for s, y, size, col in [('PARTE 1', 700, 150, '#ffd23f'), ('EM BREVE', 830, 110, '#ffffff')]:
        w = tw(cr, s, size); outl(cr, s, W / 2 - w / 2, y, size, col, 22)
    cr.restore()
    k2 = back((lt - 0.35) / 0.4)
    cr.save(); cr.translate(W / 2, 1080); cr.scale(k2, k2); cr.translate(-W / 2, -1080)
    bw, bh = 860, 190
    rrect(cr, W / 2 - bw / 2 + 8, 990 + 10, bw, bh, 36); cr.set_source_rgba(0, 0, 0, 0.35); cr.fill()
    rrect(cr, W / 2 - bw / 2, 990, bw, bh, 36); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve()
    cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(8); cr.stroke()
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(50)
    for i, s in enumerate(['Segue o @bernchick', 'pra não perder']):
        e = cr.text_extents(s); cr.set_source_rgba(*hexc('#111111')); cr.move_to(W / 2 - e[4] / 2, 1068 + i * 68); cr.show_text(s)
    cr.restore()

def frames():
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', 'p1.mp4', '-vf', f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    last = None; i = 0
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        last = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        if abs(i / FPS - 9.4) < 0.5 / FPS: hold = last.copy()
        yield i / FPS, last; i += 1
    last = hold
    blur = cv2.GaussianBlur(last, (0, 0), 18); dark = cv2.addWeighted(blur, 0.55, np.zeros_like(blur), 0, 0)
    n = int(END * FPS)
    for j in range(n):
        f = min(1, j / (0.3 * FPS)); img = cv2.addWeighted(last, 1 - f, dark, f, 0); yield SRC_DUR + j / FPS, img

def run(stills=None):
    enc = None
    if not stills:
        enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', 'trailer_v.mp4'], stdin=subprocess.PIPE)
    for t, img in frames():
        if stills and not any(abs(t - s) < 0.5 / FPS for s in stills): continue
        rgba = np.ascontiguousarray(cv2.cvtColor(img, cv2.COLOR_BGR2BGRA))
        surf = cairo.ImageSurface.create_for_data(memoryview(rgba.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4); cr = cairo.Context(surf)
        if t < SRC_DUR: title(cr, t); captions(cr, t)
        else: endcard(cr, t)
        surf.flush()
        if stills: cv2.imwrite(f'tr_{t:05.2f}.jpg', cv2.cvtColor(rgba, cv2.COLOR_BGRA2BGR))
        else: enc.stdin.write(rgba.tobytes())
    if enc: enc.stdin.close(); enc.wait()

if __name__ == '__main__':
    run([float(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else None)
