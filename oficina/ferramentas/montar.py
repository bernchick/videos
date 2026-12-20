# Monta um episódio a partir dos clipes do Gemini: corta, sobe pra 1080p, legenda com nome de quem fala, título e final.
import json, math, subprocess, sys, numpy as np, cv2, cairocffi as cairo, soundfile as sf
from faster_whisper import WhisperModel
W, H, FPS, SR = 1080, 1920, 24, 44100
PI = math.pi
CFG = json.load(open(sys.argv[1], encoding='utf-8'))
OUT = CFG['out']
WHO = {'bora': ('BORA', '#c77dff'), 'bern': ('BERNCHICK', '#ffd23f'), 'galo': ('GALO CROMADO', '#ff5a5f'), 'paraf': ('PARAFUSINHO', '#9ad1ff')}

# 1) cortar e juntar os clipes (mesmo formato, áudio com fade de 30 ms em cada corte)
parts = []; offs = []; t = 0.0
for i, c in enumerate(CFG['clips']):
    d = c['end'] - c['start']; offs.append(t); t += d
    p = f'seg{i}.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(c['start']), '-to', str(c['end']), '-i', c['file'],
                    '-vf', f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6,fps={FPS}',
                    '-af', f'aresample={SR},afade=t=in:st=0:d=0.03,afade=t=out:st={d - 0.03:.3f}:d=0.03',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-c:a', 'pcm_s16le', p], check=True)
    parts.append(p)
SRC = t
open('segs.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', 'segs.txt', '-c', 'copy', 'base.mkv'], check=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'base.mkv', '-vn', '-ac', '1', '-ar', str(SR), 'base.wav'], check=True)

# 2) tempos de palavra por clipe, repartidos entre as falas na ordem
m = WhisperModel('small', device='cpu', compute_type='int8')
chunks = []
for i, c in enumerate(CFG['clips']):
    if not c.get('lines'): continue
    a, _ = sf.read('base.wav'); a = a[int(offs[i] * SR):int((offs[i] + c['end'] - c['start']) * SR)]
    x = np.interp(np.arange(int(len(a) * 16000 / SR)) * SR / 16000, np.arange(len(a)), a).astype(np.float32)
    segs, _ = m.transcribe(x, language='pt', word_timestamps=True)
    ws = [(w.start + offs[i], w.end + offs[i]) for s in segs for w in s.words]
    k = 0
    for who, txt in c['lines']:
        words = txt.split(); n = len(words)
        tt = ws[k:k + n] if k + n <= len(ws) else None
        if not tt: break
        k += n
        g = []; cur = []
        for j, wd in enumerate(words):
            cur.append((wd, tt[j][0], tt[j][1]))
            if len(cur) >= 3 or wd[-1] in '.,!?:' : g.append(cur); cur = []
        if cur: g.append(cur)
        for gi, grp in enumerate(g):
            t0 = grp[0][1] - 0.04
            t1 = g[gi + 1][0][1] - 0.04 if gi + 1 < len(g) else grp[-1][2] + 0.5
            chunks.append({'t0': t0, 't1': t1, 'who': who, 'txt': ' '.join(w for w, _, _ in grp)})
for a, b in zip(chunks, chunks[1:]): a['t1'] = min(a['t1'], b['t0'])
END = CFG.get('end_dur', 2.6); TOT = SRC + END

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
HL = set(CFG.get('highlight', []))

def captions(cr, t):
    for c in chunks:
        if c['t0'] <= t < c['t1']:
            nm, col = WHO[c['who']]; size = 92; sp = tw(cr, ' ', size); words = c['txt'].split()
            lines = [words] if tw(cr, c['txt'].upper(), size) < 920 else [words[:math.ceil(len(words) / 2)], words[math.ceil(len(words) / 2):]]
            k = back((t - c['t0']) / 0.12) * 0.15 + 0.85; cy = 1330
            cr.save(); cr.translate(W / 2, cy); cr.scale(k, k); cr.translate(-W / 2, -cy)
            cr.select_font_face('Anton'); cr.set_font_size(34); e = cr.text_extents(nm)
            top = cy - (len(lines) - 1) * 55 - 130
            rrect(cr, W / 2 - e[4] / 2 - 22, top, e[4] + 44, 52, 26); cr.set_source_rgba(*hexc(col)); cr.fill_preserve()
            cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(5); cr.stroke(); cr.move_to(W / 2 - e[4] / 2, top + 39); cr.show_text(nm)
            for li, ln in enumerate(lines):
                lw = sum(tw(cr, w.upper(), size) for w in ln) + sp * (len(ln) - 1); x = W / 2 - lw / 2
                y = cy + (li - (len(lines) - 1) / 2) * 110 + 35
                for w in ln:
                    outl(cr, w.upper(), x, y, size, col if w.strip('.,!?:…').lower() in HL else '#ffffff', 18); x += tw(cr, w.upper(), size) + sp
            cr.restore(); return

def title(cr, t):
    if t >= 2.8: return
    k = max(0.01, back(t / 0.35) * min(1, (2.8 - t) / 0.25))
    cr.save(); cr.translate(W / 2, 330); cr.scale(k, k); cr.translate(-W / 2, -330)
    s = CFG.get('tag', '')
    if s:
        w = tw(cr, s, 40)
        rrect(cr, W / 2 - w / 2 - 26, 236, w + 52, 62, 31); cr.set_source_rgba(*hexc('#ff5a5f')); cr.fill_preserve()
        cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(6); cr.stroke(); cr.set_source_rgba(1, 1, 1, 1); cr.move_to(W / 2 - w / 2, 283); cr.show_text(s)
    for s, y, size, col in [('O DESAFIO DO', 380, 72, '#ffffff'), ('GALO CROMADO', 480, 104, '#ffd23f')]:
        w = tw(cr, s, size); outl(cr, s, W / 2 - w / 2, y, size, col, 20)
    cr.restore()

def endcard(cr, t):
    lt = t - SRC; k = back(lt / 0.4)
    cr.save(); cr.translate(W / 2, 760); cr.scale(k, k); cr.translate(-W / 2, -760)
    for i, (s, size, col) in enumerate(CFG['end_lines']):
        w = tw(cr, s, size); outl(cr, s, W / 2 - w / 2, 690 + i * 160, size, col, 22)
    cr.restore()
    if not CFG.get('follow', True): return
    k2 = back((lt - 0.35) / 0.4)
    cr.save(); cr.translate(W / 2, 1080); cr.scale(k2, k2); cr.translate(-W / 2, -1080)
    rrect(cr, W / 2 - 430 + 8, 1000, 860, 190, 36); cr.set_source_rgba(0, 0, 0, 0.35); cr.fill()
    rrect(cr, W / 2 - 430, 990, 860, 190, 36); cr.set_source_rgba(1, 1, 1, 1); cr.fill_preserve()
    cr.set_source_rgba(*hexc('#111111')); cr.set_line_width(8); cr.stroke()
    cr.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(50)
    for i, s in enumerate(['Segue o @bernchick', 'pra não perder']):
        e = cr.text_extents(s); cr.set_source_rgba(*hexc('#111111')); cr.move_to(W / 2 - e[4] / 2, 1068 + i * 68); cr.show_text(s)
    cr.restore()

# 3) desenhar por cima de cada quadro
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', 'base.mkv', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', 'over.mp4'], stdin=subprocess.PIPE)
def draw(img, t):
    rgba = np.ascontiguousarray(cv2.cvtColor(img, cv2.COLOR_BGR2BGRA))
    surf = cairo.ImageSurface.create_for_data(memoryview(rgba.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4); cr = cairo.Context(surf)
    if t < SRC:
        title(cr, t)
        if CFG.get('captions', True): captions(cr, t)
    else: endcard(cr, t)
    surf.flush(); return rgba
i = 0; hold = None
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    img = np.frombuffer(b, np.uint8).reshape(H, W, 3); t = i / FPS
    if t >= SRC - 0.6 and hold is None: hold = img.copy()
    enc.stdin.write(draw(img, t).tobytes()); i += 1
blur = cv2.addWeighted(cv2.GaussianBlur(hold, (0, 0), 18), 0.55, np.zeros_like(hold), 0, 0)
for j in range(int(END * FPS)):
    f = min(1, j / (0.3 * FPS)); enc.stdin.write(draw(cv2.addWeighted(hold, 1 - f, blur, f, 0), SRC + j / FPS).tobytes())
enc.stdin.close(); enc.wait()

# 4) áudio: vozes do Gemini + trilha baixa sob tudo (abaixando na fala) + impacto no final
v, _ = sf.read('base.wav'); N = int((TOT + 0.2) * SR); v = np.pad(v, (0, N - len(v)))[:N]
subprocess.run(['python3', '/home/claude/bv/repo/ferramentas/musica.py', str(CFG.get('bpm', 118)), str(CFG.get('seed', 3)), str(TOT + 1), 'mus.wav'], check=True)
mu, _ = sf.read('mus.wav'); mu = mu.mean(axis=1) if mu.ndim > 1 else mu; mu = np.pad(mu, (0, max(0, N - len(mu))))[:N]
lvl = np.convolve((np.abs(v) > 0.03).astype(float), np.ones(int(0.3 * SR)) / int(0.3 * SR), 'same'); lvl = np.clip(lvl * 3, 0, 1)
tt = np.arange(N) / SR
g = 0.10 * (1 - lvl * 0.7) * np.minimum(1, tt / 0.5); g[tt >= SRC] = 0.22 * np.clip((TOT - tt[tt >= SRC]) / 1.0, 0, 1)
x = np.arange(int(2.4 * SR)) / SR; f = 50 + 70 * np.exp(-x * 20)
boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 3) * 0.5
mix = v + mu * g; i0 = int(SRC * SR); mix[i0:i0 + len(boom)] += boom[:N - i0]
sf.write('mix.wav', (mix / np.max(np.abs(mix)) * 0.8).astype(np.float32), SR)
def loud(gain):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'mix.wav', '-af', f'aresample=176400,volume={gain}dB,alimiter=limit=0.74:attack=1:release=80:level=false,aresample={SR}', 'mixn.wav'], check=True)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'mixn.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    s = r[r.rindex('Summary'):]; I = float(s.split('I:')[1].split()[0]); P = float(s.split('Peak:')[1].split()[0]); return I, P
gain = 6.0
for _ in range(4):
    I, P = loud(gain)
    if abs(I + 14) < 0.4: break
    gain += (-14 - I) * 1.2
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'over.mp4', '-i', 'mixn.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], check=True)
print('pronto', OUT, 'duração', round(TOT, 2), 'LUFS', I, 'pico', P)
for c in chunks: print(round(c['t0'], 2), round(c['t1'], 2), c['who'], c['txt'])
