# Mixagem "Seu PC, se ele falasse" Ep. 2. Uso: python3 pc2_mix.py WORKDIR SAIDA.mp4
import sys, os, json, subprocess, numpy as np, soundfile as sf
d, outp = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__)); sr = 44100
D = json.load(open(f'{d}/D.json')); tot = sum(D); starts = np.cumsum([0] + D[:-1])
subprocess.run(['python3', f'{here}/trilha_pc2.py', f'{d}/trilha.wav'], check=True)
voz = np.zeros(int((tot + 1) * sr)); fx = np.zeros_like(voz); rng = np.random.default_rng(4)
def put(buf, sig, t):
    i = int(t * sr); n = min(len(sig), len(buf) - i); buf[i:i + n] += sig[:n]
for i in range(7):
    s, r = sf.read(f'{d}/v{i}.wav')
    if s.ndim > 1: s = s.mean(axis=1)
    if r != sr: s = np.interp(np.arange(int(len(s) * sr / r)) * r / sr, np.arange(len(s)), s)
    put(voz, s, starts[i] + 0.3)
def ding():
    n = int(0.6 * sr); t = np.arange(n) / sr
    return (np.sin(2 * np.pi * 1320 * t) + 0.5 * np.sin(2 * np.pi * 1980 * t)) * np.exp(-t * 6) * 0.35
def blip(f=880, dur=0.08):
    n = int(dur * sr); t = np.arange(n) / sr; return np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t * 30) * 0.18
def fanwhoosh(dur, up=True):
    n = int(dur * sr); t = np.arange(n) / sr; x = rng.standard_normal(n)
    k = np.convolve(x, np.ones(30) / 30, 'same')
    env = (t / dur if up else 1 - t / dur) ** 1.5
    chop = 0.6 + 0.4 * np.sin(2 * np.pi * (8 + 18 * t / dur) * t)
    return k * env * chop * 1.6
def buzz(dur=0.3):
    n = int(dur * sr); t = np.arange(n) / sr; return np.sign(np.sin(2 * np.pi * 110 * t)) * 0.12 * np.exp(-t * 4)
def air(dur=1.6):
    n = int(dur * sr); t = np.arange(n) / sr; x = rng.standard_normal(n)
    return np.convolve(x, np.ones(4) / 4, 'same') * np.sin(np.pi * t / dur) * 0.35
ev = [(0, 1.9, ding())]
ev += [(1, 1.6 + j * 0.05, blip(700 + 60 * j)) for j in range(8)]
ev += [(3, 1.2, blip(1200, 0.12)), (3, 2.2, blip(1200, 0.12)), (3, 3.6, fanwhoosh(3.0)), (3, 6.6, fanwhoosh(2.4, False))]
ev += [(4, 3.4, buzz())] + [(4, 4.4 + j * 0.8, buzz(0.2)) for j in range(5)]
ev += [(5, 2.2, air())]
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
