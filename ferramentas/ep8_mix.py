# Mixagem do Ep. 8 (alternador e bateria). Uso: python3 ep7_mix.py WORKDIR SAIDA.mp4  (WORKDIR com scene*.mp4, list.txt, D.json, v*.wav, trilha.wav)
import sys, os, json, subprocess, numpy as np, soundfile as sf
d, outp = sys.argv[1], sys.argv[2]; sr = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
FALAS = [l.strip() for l in open(f'{HERE}/ep8_falas.txt', encoding='utf-8') if l.strip()]
D = json.load(open(f'{d}/D.json')); tot = sum(D); starts = np.cumsum([0] + D[:-1])
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{d}/list.txt', '-c', 'copy', f'{d}/video.mp4'], check=True)
voz = np.zeros(int((tot + 1) * sr)); fx = np.zeros_like(voz); rng = np.random.default_rng(8)
VOICE = []
def put(buf, sig, t):
    i = int(t * sr); n = min(len(sig), len(buf) - i); buf[i:i + n] += sig[:n]
for i in range(7):
    s, r = sf.read(f'{d}/v{i}.wav')
    if s.ndim > 1: s = s.mean(axis=1)
    VOICE.append(len(s) / r)
    if r != sr: s = np.interp(np.arange(int(len(s) * sr / r)) * r / sr, np.arange(len(s)), s)
    put(voz, s, starts[i] + 0.3)
def kw(i, w): return starts[i] + 0.3 + VOICE[i] * FALAS[i].find(w) / len(FALAS[i])
def crank(dur, rate=6.0, g=0.3):   # motor de arranque girando: "rec-rec"
    n = int(dur * sr); t = np.arange(n) / sr
    buzz = np.sign(np.sin(2 * np.pi * 95 * t)) * 0.4 + np.convolve(rng.standard_normal(n), np.ones(8) / 8, 'same') * 1.5
    am = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * rate * t)) ** 2
    e = np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.08)
    return buzz * am * e * g
def click():   # solenoide do arranque sem força: "tec"
    n = int(0.05 * sr); t = np.arange(n) / sr
    return (np.sin(2 * np.pi * 1800 * t) * 0.5 + rng.standard_normal(n) * 0.5) * np.exp(-t * 120) * 0.35
def vroom(dur=1.6):   # motor pegando
    n = int(dur * sr); t = np.arange(n) / sr
    f = 45 + 35 * np.minimum(1, t / 0.4) * np.exp(-np.maximum(0, t - 0.5) * 1.5) + 10
    x = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / sr)) + 0.3 * np.convolve(rng.standard_normal(n), np.ones(30) / 30, 'same') * 5
    return x * np.minimum(1, t / 0.05) * np.exp(-t * 1.2) * 0.3
def ding():
    n = int(0.6 * sr); t = np.arange(n) / sr
    return (np.sin(2 * np.pi * 988 * t) + 0.4 * np.sin(2 * np.pi * 1976 * t)) * np.exp(-t * 6) * 0.12
for t0 in (starts[0] + 1.0, kw(0, 'pode olhar')):
    put(fx, crank(1.0, 3.5, 0.22), t0)
    for j in range(3): put(fx, click(), t0 + 1.0 + j * 0.12)
a2, b2 = kw(2, 'O motor de arranque'), kw(2, 'Isso ninguém')
put(fx, crank(b2 - a2, 7.0, 0.3), a2)
put(fx, vroom(), b2 - 0.05)
for j in range(5): put(fx, click(), kw(4, 'nem pra partida') + j * 0.14)
put(fx, ding(), kw(5, 'E se a luz'))
sf.write(f'{d}/voz.wav', voz, sr); sf.write(f'{d}/fx.wav', fx, sr)
fc = ("[1:a]aformat=channel_layouts=stereo,asplit=2[v1][v2];"
      "[2:a]volume=0.32,afade=t=in:d=1,afade=t=out:st=%.2f:d=1.5[m];"
      "[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];"
      "[3:a]aformat=channel_layouts=stereo,volume=0.8[f];"
      "[md][v2][f]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]") % (tot - 1.5)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{d}/video.mp4', '-i', f'{d}/voz.wav', '-i', f'{d}/trilha.wav',
                '-i', f'{d}/fx.wav', '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac',
                '-b:a', '192k', '-ar', '44100', '-t', f'{tot:.2f}', '-movflags', '+faststart', outp], check=True)
print(outp, tot)
