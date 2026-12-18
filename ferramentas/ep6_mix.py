# Mixagem do Ep. 6 (radiador). Uso: python3 ep6_mix.py WORKDIR SAIDA.mp4  (WORKDIR com scene*.mp4, list.txt, D.json, v*.wav, trilha.wav)
import sys, json, subprocess, numpy as np, soundfile as sf
d, outp = sys.argv[1], sys.argv[2]; sr = 44100
D = json.load(open(f'{d}/D.json')); tot = sum(D); starts = np.cumsum([0] + D[:-1])
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{d}/list.txt', '-c', 'copy', f'{d}/video.mp4'], check=True)
voz = np.zeros(int((tot + 1) * sr)); fx = np.zeros_like(voz); rng = np.random.default_rng(5)
def put(buf, sig, t):
    i = int(t * sr); n = min(len(sig), len(buf) - i); buf[i:i + n] += sig[:n]
for i in range(7):
    s, r = sf.read(f'{d}/v{i}.wav')
    if s.ndim > 1: s = s.mean(axis=1)
    if r != sr: s = np.interp(np.arange(int(len(s) * sr / r)) * r / sr, np.arange(len(s)), s)
    put(voz, s, starts[i] + 0.3)
def hiss(dur, g=0.08):   # vapor escapando
    n = int(dur * sr); t = np.arange(n) / sr
    x = np.diff(np.concatenate([[0], rng.standard_normal(n)]))
    return x * g * np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.8)
def pop():   # tampa estourando
    n = int(0.25 * sr); t = np.arange(n) / sr
    return (np.sin(2 * np.pi * 180 * t) * np.exp(-t * 30) + rng.standard_normal(n) * 0.6 * np.exp(-t * 45)) * 0.8
def burble(dur, g=0.10):   # líquido fervendo
    n = int(dur * sr); x = np.zeros(n)
    for k in range(int(dur * 18)):
        i = int(rng.uniform(0, n - 3000)); f = rng.uniform(250, 700); m = 2500
        tt = np.arange(m) / sr; x[i:i + m] += np.sin(2 * np.pi * f * (1 + 2 * tt) * tt) * np.exp(-tt * 60)
    t = np.arange(n) / sr
    return x * g * np.minimum(1, (dur - t) / 0.6)
def whoosh(dur, g=0.06):   # ventoinha ligando
    n = int(dur * sr); t = np.arange(n) / sr
    x = np.convolve(rng.standard_normal(n), np.ones(30) / 30, 'same') * (1 + 0.3 * np.sin(2 * np.pi * 22 * t))
    return x * g * 4 * np.minimum(1, t / 0.8) * np.minimum(1, (dur - t) / 0.6)
def click():
    n = int(0.06 * sr); t = np.arange(n) / sr
    return np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 90) * 0.4
def beeps(dur, g=0.06):   # alerta de temperatura
    n = int(dur * sr); t = np.arange(n) / sr
    return np.sin(2 * np.pi * 1320 * t) * ((t * 3) % 1 < 0.45) * g
for sc, tt, sig in [(0, 2.4, hiss(5.0, 0.03)), (2, 6.8, whoosh(3.0)), (3, 7.0, click()),
                    (4, 6.4, pop()), (4, 6.4, hiss(4.0, 0.12)), (4, 6.4, burble(3.2))]:
    put(fx, sig, starts[sc] + tt)
put(fx, beeps(1.6), starts[5] + 7.2)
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
