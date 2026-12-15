# Trilha original leve para "O parafuso que sobrou". Uso: python3 musica.py BPM SEMENTE SEGUNDOS saida.wav
import sys, numpy as np, soundfile as sf
bpm, seed, secs, outp = float(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
sr = 44100; beat = 60 / bpm; L = int(sr * (secs + 2)); out = np.zeros((L, 2)); rng = np.random.default_rng(seed)
def add(sig, t, pan=0.0, g=1.0):
    i = int(t * sr); n = min(len(sig), L - i)
    if n > 0: out[i:i+n, 0] += sig[:n]*g*(1-pan); out[i:i+n, 1] += sig[:n]*g*(1+pan)
def env(n, a, d): t = np.arange(n)/sr; return np.minimum(1, t/a)*np.exp(-t/d)
def kick():
    n=int(0.3*sr); t=np.arange(n)/sr; f=48+80*np.exp(-t*30); return np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*10)
def snap():
    n=int(0.12*sr); return rng.standard_normal(n)*np.exp(-np.arange(n)/sr*35)*0.5
def hat():
    n=int(0.04*sr); x=np.diff(np.concatenate([[0], rng.standard_normal(n)])); return x*np.exp(-np.arange(n)/sr*70)*0.4
def bell(f, d=0.6):
    n=int(d*sr); t=np.arange(n)/sr
    return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*6)+0.2*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*12))*env(n,0.002,0.35)
def keys(f, d):
    n=int(d*sr); t=np.arange(n)/sr
    return (np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2*f*t))*np.minimum(1,t/0.01)*np.exp(-t*1.8)
def bass(f, d):
    n=int(d*sr); t=np.arange(n)/sr; return np.sin(2*np.pi*f*t)*np.minimum(1,t/0.01)*np.minimum(1,(d-t)/0.04)
m2f = lambda m: 440*2**((m-69)/12)
progs = [[(41,[57,60,65]),(36,[55,60,64]),(38,[57,62,65]),(34,[58,62,65])],
         [(36,[55,60,64]),(43,[55,59,62]),(45,[57,60,64]),(41,[57,60,65])],
         [(38,[57,62,65]),(34,[58,62,65]),(41,[57,60,65]),(36,[55,60,64])]]
prog = progs[seed % 3]
scale = [60,62,64,65,67,69,72,74,76]
bars = int(secs / (4*beat)) + 2
for b in range(bars):
    t0 = b*4*beat; root, ch = prog[b % 4]
    for q in range(4):
        tq = t0 + q*beat
        if q in (0, 2): add(kick(), tq, 0, 0.55)
        if q in (1, 3) and b > 0: add(snap(), tq, 0.15, 0.35)
        add(hat(), tq + beat/2, -0.3, 0.3)
    add(bass(m2f(root-12), beat*1.9), t0, 0, 0.3); add(bass(m2f(root-12+7), beat*1.9), t0+2*beat, 0, 0.25)
    for n in ch: add(keys(m2f(n), beat*3.8), t0, 0.2, 0.08)
    if b % 2 == 1 or b > 3:
        for k in range(4):
            if rng.random() < 0.75:
                add(bell(m2f(scale[rng.integers(0, len(scale))] + 12), 0.5), t0 + k*beat + (beat/2 if rng.random() < 0.4 else 0), -0.25, 0.09)
out = np.tanh(out*1.2); out /= np.max(np.abs(out))*1.1
sf.write(outp, out[:int(sr*secs)].astype(np.float32), sr)
