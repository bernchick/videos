import json, subprocess, re, numpy as np, soundfile as sf
sr = 44100
T = json.load(open('timing.json')); ST, DUR = T['ST'], T['DUR']
SW = json.load(open('script_words.json', encoding='utf-8'))
tot = sum(DUR); N = int((tot + 0.5) * sr)
voz = np.zeros(N); fx = np.zeros(N); rng = np.random.default_rng(3)
def put(buf, sig, t):
    i = int(round(t * sr)); n = min(len(sig), len(buf) - i)
    if n > 0: buf[i:i + n] += sig[:n]
for i in range(6):
    s, r = sf.read(f'f{i+1}.wav')
    if s.ndim > 1: s = s.mean(axis=1)
    s = np.interp(np.arange(int(len(s) * sr / r)) * r / sr, np.arange(len(s)), s)
    put(voz, s, ST[i] + 0.3)
def kw(i, w, end=False):
    for (s, a, b) in SW[i]:
        if s.strip('.,!?:').lower() == w.lower(): return ST[i] + 0.3 + (b if end else a)
def thud(g):
    n = int(0.35 * sr); t = np.arange(n) / sr; f = 70 + 90 * np.exp(-t * 25)
    return (np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 11) + np.convolve(rng.standard_normal(n), np.ones(40) / 40, 'same') * 3 * np.exp(-t * 30)) * g
def boing(g):
    n = int(0.6 * sr); t = np.arange(n) / sr; f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)
    return np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 5) * g
def putt(d, g):
    n = int(d * sr); t = np.arange(n) / sr; p = (np.sin(2 * np.pi * 7 * t) > 0.6).astype(float)
    x = np.tanh(3 * np.sin(2 * np.pi * 55 * t)) * p + np.convolve(rng.standard_normal(n), np.ones(20) / 20, 'same') * p * 2
    return x * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.6) * g
def ding(g):
    n = int(0.9 * sr); t = np.arange(n) / sr
    return (np.sin(2 * np.pi * 1318 * t) + 0.5 * np.sin(2 * np.pi * 1976 * t)) * np.exp(-t * 4.5) * g
def pop(g):
    n = int(0.08 * sr); t = np.arange(n) / sr; f = 400 + 900 * t / 0.08
    return np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 40) * g
# efeitos só onde algo acontece na tela, batendo no quadro (o ataque destes sons começa no 1º sample)
lands = [ST[1] + 0.42, kw(1, 'quantas', True), kw(1, 'malas', True), kw(2, 'árvore', True), kw(3, 'peru', True) + 0.05]
put(fx, pop(0.12), 0.05)                       # carro surgindo
for k, tl in enumerate(lands): put(fx, thud(0.5 if k < 3 else 0.65), tl)   # malas, árvore, peru pousando
put(fx, boing(0.28), lands[-1] + 0.04)         # suspensão afundando com o peru
put(fx, putt(2.6, 0.2), ST[5] + 0.9)           # carro indo embora com fumacinha
put(fx, ding(0.10), ST[6])                     # tela final
cta, rr = sf.read('f7.wav'); cta = np.interp(np.arange(int(len(cta) * sr / rr)) * rr / sr, np.arange(len(cta)), cta); put(voz, cta, ST[6] + 0.25)
m, r = sf.read('trilha.wav')
if m.ndim > 1: m = m.mean(axis=1)
m = np.pad(m, (0, max(0, N - len(m))))[:N]
# ducking de ~12 dB sob a fala, com ataque rápido e soltura lenta
lvl = (np.abs(voz) > 0.02).astype(float)
k = int(0.25 * sr); lvl = np.convolve(lvl, np.ones(k) / k, 'same'); lvl = np.clip(lvl * 4, 0, 1)
a_att, a_rel = np.exp(-1 / (0.04 * sr)), np.exp(-1 / (0.35 * sr))
env = np.zeros(N); e = 0.0
for i in range(0, N, 64):
    x = lvl[i]; c = a_att if x > e else a_rel; e = x + (e - x) * c ** 64; env[i:i + 64] = e
gain = 0.30 * (1 - env * (1 - 10 ** (-12 / 20)))
t = np.arange(N) / sr
fade_out = np.clip((ST[6] + 0.15 - t) / 0.7, 0, 1)   # música sai antes da tela final
gain *= np.minimum(1, t / 0.5) * fade_out
mix = voz + fx + m * gain
sf.write('mix2.wav', (mix / np.max(np.abs(mix)) * 0.8).astype(np.float32), sr)
open('list.txt', 'w').write(''.join(f"file 'scene{i}.mp4'\n" for i in range(7)))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'video.mp4'], check=True)
# loudnorm em duas passadas
p1 = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'mix2.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(p1[p1.rindex('{'):p1.rindex('}') + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'mix2.wav', '-af', af, '-ar', '44100', 'mix2n.wav'], check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'video.mp4', '-i', 'mix2n.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'natal1_viagem_v2.mp4'], check=True)
