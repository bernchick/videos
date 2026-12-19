# Trilha original do Ep. 8 (alternador e bateria): bpm 98, acordes G-Em-C-D, semente 808
import numpy as np, soundfile as sf
sr=44100; bpm=98; beat=60/bpm; bars=36; L=int(sr*beat*4*bars)
out=np.zeros((L,2))
rng=np.random.default_rng(808)
def add(sig,t,pan=0.0,g=1.0):
    i=int(t*sr); n=min(len(sig),L-i)
    if n<=0: return
    out[i:i+n,0]+=sig[:n]*g*(1-pan); out[i:i+n,1]+=sig[:n]*g*(1+pan)
def env(n,a=0.005,d=0.2):
    t=np.arange(n)/sr; return np.minimum(1,t/a)*np.exp(-t/d)
def kick():
    n=int(0.35*sr); t=np.arange(n)/sr; f=50+90*np.exp(-t*30)
    return np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*9)
def snare():
    n=int(0.25*sr); t=np.arange(n)/sr
    return rng.standard_normal(n)*0.6*np.exp(-t*18)+np.sin(2*np.pi*190*t)*0.4*np.exp(-t*25)
def hat(open_=False):
    n=int((0.18 if open_ else 0.05)*sr); x=rng.standard_normal(n); x=np.diff(np.concatenate([[0],x]))
    return x*np.exp(-np.arange(n)/sr*(12 if open_ else 60))*0.5
def pluck(f,dur=0.3):
    n=int(dur*sr); t=np.arange(n)/sr
    s=np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*2*f*t)*np.exp(-t*8)+0.25*np.sin(2*np.pi*3*f*t)*np.exp(-t*14)
    return s*env(n,0.003,0.18)
def bass(f,dur):
    n=int(dur*sr); t=np.arange(n)/sr
    s=np.tanh(2.2*np.sin(2*np.pi*f*t))+0.3*np.sin(2*np.pi*f/2*t)
    return s*np.minimum(1,t/0.01)*np.minimum(1,(dur-t)/0.03)
def m2f(m): return 440*2**((m-69)/12)
chords=[(43,[55,59,62]),(40,[55,59,64]),(36,[55,60,64]),(38,[54,57,62])]
bassline=[0,0,12,7,0,0,10,7]
mel=[67,71,74,71,72,67,64,67,67,71,74,76,74,72,69,66]
for b in range(bars):
    t0=b*4*beat; root,ch=chords[b%4]; intro=b<2
    for q in range(4):
        tq=t0+q*beat
        if not intro or q in (0,2):
            if q in (0,2) or (q==3 and b%2): add(kick(),tq,0,0.9)
        if q in (1,3) and not intro: add(snare(),tq,0.1,0.45)
        for e8 in range(2):
            add(hat(open_=(e8==1 and q==3)),tq+e8*beat/2,-0.3,0.25 if e8 else 0.18)
    for k,st in enumerate(bassline):
        if k in (1,5): continue
        add(bass(m2f(root-12+st),beat/2*0.9),t0+k*beat/2,0,0.22)
    for q in range(4):
        for n in ch: add(pluck(m2f(n),0.22),t0+q*beat+beat/2,0.35,0.09)
    if (b//4)%2==1:
        for k in range(4):
            add(pluck(m2f(mel[(b%4)*4+k]),0.4),t0+k*beat+(beat/2 if k%2 else 0),-0.2,0.13)
out=np.tanh(out*1.1); out/=np.max(np.abs(out))*1.12
sf.write('trilha.wav',out.astype(np.float32),sr)
print(L/sr)
