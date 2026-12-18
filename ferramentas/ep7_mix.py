# Mixagem do Ep. 7 (injeção). Uso: python3 ep7_mix.py WORKDIR SAIDA.mp4  (WORKDIR com scene*.mp4, list.txt, D.json, v*.wav, trilha.wav)
import sys, os, json, subprocess, numpy as np, soundfile as sf
d, outp = sys.argv[1], sys.argv[2]; sr = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
FALAS = [l.strip() for l in open(f'{HERE}/ep7_falas.txt', encoding='utf-8') if l.strip()]
D = json.load(open(f'{d}/D.json')); tot = sum(D); starts = np.cumsum([0] + D[:-1])
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{d}/list.txt', '-c', 'copy', f'{d}/video.mp4'], check=True)
voz = np.zeros(int((tot + 1) * sr)); fx = np.zeros_like(voz); rng = np.random.default_rng(7)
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
def tick():   # clique do solenoide do bico
    n = int(0.03 * sr); t = np.arange(n) / sr
    return (np.sin(2 * np.pi * 2600 * t) * 0.5 + rng.standard_normal(n) * 0.3) * np.exp(-t * 200) * 0.25
def psst(g=0.03):   # borrifo
    n = int(0.15 * sr); t = np.arange(n) / sr
    x = np.diff(np.concatenate([[0], rng.standard_normal(n)]))
    return x * g * np.exp(-t * 18)
def cough():   # motor engasgando
    out = np.zeros(int(1.4 * sr))
    for k, tt in enumerate((0.0, 0.18, 0.5, 0.62, 1.0)):
        n = int(0.12 * sr); t = np.arange(n) / sr
        x = (np.sin(2 * np.pi * 70 * t) + 0.6 * np.convolve(rng.standard_normal(n), np.ones(20) / 20, 'same') * 4) * np.exp(-t * 25)
        put(out, x * 0.35, tt)
    return out
def ding():
    n = int(0.6 * sr); t = np.arange(n) / sr
    return (np.sin(2 * np.pi * 988 * t) + 0.4 * np.sin(2 * np.pi * 1976 * t)) * np.exp(-t * 6) * 0.12
# cliques do bico no começo da cena 1 (período visual 0.62 s)
for k in range(6):
    put(fx, tick(), starts[1] + 1.0 + k * 0.62); put(fx, psst(), starts[1] + 1.0 + k * 0.62)
put(fx, cough(), kw(0, 'batizado') + 0.3)
put(fx, cough(), kw(4, 'engasga'))
put(fx, cough(), kw(4, 'arrancada'))
put(fx, ding(), kw(5, 'a luz'))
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
