# Mixagem: voz + trilha (abaixa sob a voz) + efeitos. Uso: python3 parafuso_mix.py EP WORKDIR SAIDA.mp4
import sys, os, json, subprocess, numpy as np, soundfile as sf
ep, work, outp = int(sys.argv[1]), sys.argv[2], sys.argv[3]
d = f'{work}/ep{ep}'; D = json.load(open(f'{d}/D.json')); tot = sum(D); sr = 44100
starts = np.cumsum([0] + D[:-1])
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run(['python3', f'{here}/musica.py', str([92, 100, 96, 104, 88][ep - 1]), str(ep + 10), str(tot), f'{d}/trilha.wav'], check=True)
fx = np.zeros(int((tot + 1) * sr)); rng = np.random.default_rng(1)
def put(sig, t):
    i = int(t * sr); n = min(len(sig), len(fx) - i); fx[i:i + n] += sig[:n]
def lp(x, a):
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def vrum(dur=2.2):
    n = int(dur * sr); t = np.arange(n) / sr; f = 45 + 40 * np.minimum(1, t / 0.5) + 6 * np.sin(2 * np.pi * 7 * t)
    ph = 2 * np.pi * np.cumsum(f) / sr; s = np.sign(np.sin(ph)) * 0.5 + np.sin(ph * 2) * 0.3
    return lp(s, 0.08) * np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.6) * 1.2
def boom():
    n = int(1.2 * sr); t = np.arange(n) / sr; x = lp(np.cumsum(rng.standard_normal(n)) * 0.02, 0.05)
    x = x / (np.max(np.abs(x)) + 1e-9); return (x + np.sin(2 * np.pi * 50 * t) * 0.6) * np.exp(-t * 3.5)
def sizzle(dur=2.5):
    n = int(dur * sr); t = np.arange(n) / sr; x = np.diff(np.concatenate([[0], rng.standard_normal(n)]))
    return x * 0.25 * np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.5)
def bzzt(dur=1.6):
    n = int(dur * sr); t = np.arange(n) / sr
    return np.sign(np.sin(2 * np.pi * 120 * t)) * 0.25 * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * t)) * np.exp(-t * 1.2)
def tink():
    n = int(0.8 * sr); t = np.arange(n) / sr
    return (np.sin(2 * np.pi * 2093 * t) + 0.5 * np.sin(2 * np.pi * 3136 * t)) * np.exp(-t * 6) * 0.35
cues = {1: [(2, 0.8, vrum())], 2: [(3, 0.6, sizzle())], 4: [(3, 1.5, boom()), (4, 0.1, bzzt())], 5: [(4, 2.4, tink())]}
for sc, tt, sig in cues.get(ep, []): put(sig, starts[sc] + tt)
sf.write(f'{d}/fx.wav', fx, sr)
fc = ("[1:a]aresample=44100,aformat=channel_layouts=stereo,asplit=2[v1][v2];"
      "[2:a]volume=0.32,afade=t=in:d=1,afade=t=out:st=%.2f:d=1.5[m];"
      "[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];"
      "[3:a]aformat=channel_layouts=stereo,volume=0.8[f];"
      "[md][v2][f]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]") % (tot - 1.5)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{d}/video.mp4', '-i', f'{d}/voz.wav', '-i', f'{d}/trilha.wav',
                '-i', f'{d}/fx.wav', '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac',
                '-b:a', '192k', '-ar', '44100', '-t', f'{tot:.2f}', '-movflags', '+faststart', outp], check=True)
print(outp, tot)
