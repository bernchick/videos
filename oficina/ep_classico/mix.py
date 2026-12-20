import json, subprocess, numpy as np, soundfile as sf
SR = 44100
T = json.load(open('timeline.json', encoding='utf-8')); S = {int(k): v for k, v in T['starts'].items()}; Dd = T['dur']
TOT = T['total']; N = int((TOT + 0.3) * SR); rng = np.random.default_rng(5)
voz, _ = sf.read('voz.wav'); voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]
fx = np.zeros(N)
def put(sig, t, g=1.0):
    i = int(t * SR); n = min(len(sig), N - i)
    if n > 0: fx[i:i + n] += sig[:n] * g
def tt(d): return np.arange(int(d * SR)) / SR
def noise(n, k=1): return np.convolve(rng.standard_normal(n), np.ones(k) / k, 'same')
def sputter(d=1.6):   # motor velho engasgando
    t = tt(d); p = (np.sin(2 * np.pi * 6 * t + 2 * np.sin(2 * np.pi * 1.3 * t)) > 0.3).astype(float)
    x = np.tanh(4 * np.sin(2 * np.pi * 48 * t)) * p + noise(len(t), 25) * 3 * p
    return x * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.4) * 0.35
def bang():   # estouro do escapamento
    t = tt(0.4); return (noise(len(t), 6) * 4 + np.sin(2 * np.pi * 60 * t)) * np.exp(-t * 14) * 0.5
def sting():   # "dun!" de susto
    t = tt(0.7); return sum(np.sin(2 * np.pi * f * t) for f in (110, 138.6, 164.8)) * np.exp(-t * 4) * 0.12
def beep(f=1400, d=0.07):
    t = tt(d); return np.sin(2 * np.pi * f * t) * np.minimum(1, (d - t) / 0.01) * 0.12
def weld(d):
    t = tt(d); x = rng.standard_normal(len(t)) * (rng.random(len(t)) < 0.02) * 3 + noise(len(t), 3) * 0.6
    return x * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t) ** 2) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.2) * 0.22
def ratchet():
    out = np.zeros(int(0.5 * SR))
    for k in range(6):
        t = tt(0.02); c = (rng.standard_normal(len(t)) + np.sin(2 * np.pi * 3000 * t)) * np.exp(-t * 300) * 0.25
        i = int(k * 0.07 * SR); out[i:i + len(c)] += c
    return out
def shimmer():
    t = tt(1.4); x = np.zeros(len(t))
    for k, f in enumerate([1047, 1319, 1568, 2093, 2637]):
        s = np.zeros(len(t)); i = int(k * 0.08 * SR); tk = t[:len(t) - i]
        s[i:] = np.sin(2 * np.pi * f * tk) * np.exp(-tk * 3); x += s
    return x * 0.06 + noise(len(t), 2) * np.exp(-t * 6) * np.minimum(1, t / 0.1) * 0.05
def kaching():
    t = tt(0.9); bell = (np.sin(2 * np.pi * 2637 * t) + 0.6 * np.sin(2 * np.pi * 3520 * t)) * np.exp(-t * 5) * 0.12
    clk = np.zeros(len(t)); c = rng.standard_normal(int(0.03 * SR)) * 0.4; clk[:len(c)] = c
    return bell + clk
def boing():
    t = tt(0.7); f = 160 + 140 * np.sin(2 * np.pi * 8 * t) * np.exp(-t * 4)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5) * 0.28
def thud():
    t = tt(0.35); f = 70 + 80 * np.exp(-t * 25); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11) + noise(len(t), 40) * 3 * np.exp(-t * 30)) * 0.5
def ding():
    t = tt(0.9); return (np.sin(2 * np.pi * 1318 * t) + 0.5 * np.sin(2 * np.pi * 1976 * t)) * np.exp(-t * 4.5) * 0.12
sc = {s['img']: s for s in T['scenes']}
put(sputter(1.8), 0.0); put(bang(), 0.55); put(bang(), 1.25, 0.7)
put(sting(), S[1])
for k in range(int(Dd[2] / 0.28)): put(beep(1400 if k % 2 == 0 else 1800), S[2] + k * 0.28)
put(weld(sc['c3']['end'] - sc['c3']['start']), sc['c3']['start']); put(ratchet(), sc['c3']['start'] + 0.15)
put(shimmer(), sc['c4']['start'])
w = [x for x in T['chunks'] if 'R$' in ' '.join(x['words'])][0]; put(kaching(), w['t0'] + 0.1)
put(boing(), T['faint'] - 0.05); put(thud(), T['faint'] + 0.25)
put(ding(), T['end'])
m, _ = sf.read('trilha.wav')
if m.ndim > 1: m = m.mean(axis=1)
m = np.pad(m, (0, max(0, N - len(m))))[:N]
lvl = np.convolve((np.abs(voz) > 0.02).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same'); lvl = np.clip(lvl * 4, 0, 1)
env = np.zeros(N); e = 0.0; aa, ar = np.exp(-64 / (0.04 * SR)), np.exp(-64 / (0.35 * SR))
for i in range(0, N, 64): x = lvl[i]; e = x + (e - x) * (aa if x > e else ar); env[i:i + 64] = e
t = np.arange(N) / SR
gain = 0.26 * (1 - env * (1 - 10 ** (-12 / 20))) * np.minimum(1, t / 0.4) * np.clip((TOT - t) / 1.0, 0, 1)
mix = voz * 0.9 + fx + m * gain
sf.write('mix.wav', (mix / np.max(np.abs(mix)) * 0.8).astype(np.float32), SR)
