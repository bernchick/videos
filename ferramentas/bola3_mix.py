# Mixagem "A bola, se ela falasse" Ep. 3 (pênalti). Uso: python3 bola2_mix.py WORKDIR SAIDA.mp4
import sys, os, json, subprocess, numpy as np, soundfile as sf
d, outp = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__)); sr = 44100
sys.argv = ['x', 'x', d]
import importlib.util
spec = importlib.util.spec_from_file_location('b', f'{here}/bola3_penalti.py'); b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
D = b.D; tot = sum(D); starts = np.cumsum([0] + D[:-1])
json.dump(D, open(f'{d}/D.json', 'w'))
subprocess.run(['python3', f'{here}/trilha_bola3.py', f'{d}/trilha.wav'], check=True)
voz = np.zeros(int((tot + 1) * sr)); fx = np.zeros_like(voz); rng = np.random.default_rng(3)
def put(buf, sig, t):
    i = int(t * sr); n = min(len(sig), len(buf) - i); buf[i:i + n] += sig[:n]
for i in range(7):
    s, r = sf.read(f'{d}/v{i}.wav')
    if s.ndim > 1: s = s.mean(axis=1)
    if r != sr: s = np.interp(np.arange(int(len(s) * sr / r)) * r / sr, np.arange(len(s)), s)
    put(voz, s, starts[i] + 0.3)
def thump():
    n = int(0.3 * sr); t = np.arange(n) / sr; f = 70 + 120 * np.exp(-t * 40)
    return (np.sin(2 * np.pi * np.cumsum(f) / sr) + rng.standard_normal(n) * 0.3 * np.exp(-t * 60)) * np.exp(-t * 14) * 0.8
def swish(dur=0.7):
    n = int(dur * sr); t = np.arange(n) / sr; x = rng.standard_normal(n)
    x = np.convolve(x, np.ones(12) / 12, 'same'); return x * np.sin(np.pi * t / dur) * 0.5
def whistle():
    n = int(0.9 * sr); t = np.arange(n) / sr
    return np.sin(2 * np.pi * (2800 + 120 * np.sin(2 * np.pi * 30 * t)) * t) * 0.12 * np.minimum(1, t / 0.02) * np.minimum(1, (0.9 - t) / 0.1)
def splash():
    n = int(0.6 * sr); t = np.arange(n) / sr; x = rng.standard_normal(n); x = x - np.convolve(x, np.ones(6) / 6, 'same')
    return x * np.exp(-t * 7) * 0.6
def puff():
    n = int(0.25 * sr); t = np.arange(n) / sr; x = np.convolve(rng.standard_normal(n), np.ones(8) / 8, 'same')
    return x * np.sin(np.pi * t / 0.25) * 0.35
def net():
    n = int(0.5 * sr); t = np.arange(n) / sr; x = np.convolve(rng.standard_normal(n), np.ones(20) / 20, 'same')
    return x * np.exp(-t * 6) * 0.7
ev = [(0, 0.2, whistle()), (1, 1.2, thump()), (1, 1.2, swish(2.4)), (1, 3.6, net()), (2, 2.4, thump()), (2, 3.3, net()),
      (3, 1.4, thump()), (3, 2.2, net()), (3, 4.6, thump()), (3, 4.7, swish(1.2)), (4, 3.4, thump()), (4, 4.1, net()),
      (5, 1.2, thump() * 0.5), (5, 3.8, net() * 0.6), (5, 5.4, thump() * 0.5), (5, 7.8, thump()), (6, 0.1, whistle())]
for sc, tt, sig in ev:
    put(fx, sig, starts[sc] + tt)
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
