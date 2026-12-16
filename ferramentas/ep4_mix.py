# Mixagem do Ep. 4 (embreagem). Uso: python3 ep3_mix.py WORKDIR SAIDA.mp4  (WORKDIR com scene*.mp4, list.txt, D.json, v*.wav, trilha.wav)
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
def thud():   # pisão no pedal
    n = int(0.3 * sr); t = np.arange(n) / sr
    return (np.sin(2 * np.pi * 90 * t) * np.exp(-t * 22) + rng.standard_normal(n) * 0.25 * np.exp(-t * 60)) * 0.8
def clack():   # platô soltando
    n = int(0.15 * sr); t = np.arange(n) / sr
    return (np.sin(2 * np.pi * 420 * t) * np.exp(-t * 50) + rng.standard_normal(n) * 0.3 * np.exp(-t * 90)) * 0.5
def hiss(dur, g=0.12):   # patinando / chiando
    n = int(dur * sr); t = np.arange(n) / sr
    x = np.convolve(rng.standard_normal(n), np.ones(3) / 3, 'same')
    return x * g * np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.4)
for sc, tt, sig in [(0, 1.9, thud()), (0, 2.9, thud()), (0, 3.9, thud()), (0, 5.5, thud()), (2, 1.9, clack()),
                    (3, 2.8, hiss(3.6, 0.10)), (3, 6.9, clack()), (4, 1.2, hiss(7.5, 0.13)), (5, 1.8, hiss(5.0, 0.06))]:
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
