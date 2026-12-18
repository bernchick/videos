# Mixagem "A vara de pesca, se ela falasse" Ep. 2. Uso: python3 vara_mix.py WORKDIR BPM SEMENTE SAIDA.mp4
import sys, os, json, subprocess, numpy as np, soundfile as sf
d, bpm, seed, outp = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
here = os.path.dirname(os.path.abspath(__file__)); sr = 44100
sys.argv = ['x', 'x', d]
import importlib.util
spec = importlib.util.spec_from_file_location('b', f'{here}/vara2_pesqueiro.py'); b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
D = b.D; tot = sum(D); starts = np.cumsum([0] + D[:-1])
json.dump(D, open(f'{d}/D.json', 'w'))
subprocess.run(['python3', f'{here}/musica.py', bpm, seed, str(tot), f'{d}/trilha.wav'], check=True)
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
def splash():
    n = int(0.6 * sr); t = np.arange(n) / sr; x = rng.standard_normal(n)
    x = np.convolve(x, np.ones(6) / 6, 'same'); return x * np.exp(-t * 7) * np.minimum(1, t / 0.01) * 0.7
def plec():
    n = int(0.15 * sr); t = np.arange(n) / sr
    return (np.sin(2 * np.pi * 1800 * t) * 0.5 + rng.standard_normal(n) * 0.5) * np.exp(-t * 40) * 0.9
def zzz(dur=3.6):
    n = int(dur * sr); t = np.arange(n) / sr
    clk = (np.sin(2 * np.pi * 38 * t) > 0.9).astype(float)
    return np.convolve(clk * rng.standard_normal(n), np.ones(20) / 20, 'same') * 0.6 * np.minimum(1, t / 0.1) * np.minimum(1, (dur - t) / 0.3)
for sc, tt, sig in [(0, 3.0, thump() * 0.6), (0, 3.4, thump() * 0.6), (2, 1.9, thump()), (2, 2.25, thump()), (2, 2.6, thump()),
                    (2, 2.95, thump()), (2, 2.5, splash() * 0.6), (3, 2.6, plec() * 0.5), (3, 4.3, swish(0.8) * 0.6),
                    (4, 4.4, splash()), (4, 5.2, swish(0.3)), (5, 0.8, plec()), (5, 0.85, swish(0.15) * 0.8)]:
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
