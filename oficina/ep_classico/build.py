# Processa as vozes (um timbre por personagem), mede tempos de palavra e monta timeline.json + faixa de voz.
import json, subprocess, numpy as np, soundfile as sf
from faster_whisper import WhisperModel

FX = {'bern': 'rubberband=pitch=1.24:formant=shifted,highpass=f=120',
      'bora': 'highpass=f=70',
      'paraf': 'rubberband=pitch=1.1,flanger=delay=1.5:depth=1.5:speed=6,aecho=0.8:0.55:7:0.45,acrusher=bits=11:mix=0.25,highpass=f=180'}
TRIM = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse'
rows = [l.rstrip('\n').split('\t') for l in open('falas.tsv', encoding='utf-8') if l.strip()]
SR = 44100
dur = []
for i, (who, txt) in enumerate(rows):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'l_{i+1}.wav', '-af', f'{TRIM},{FX[who]},loudnorm=I=-18:TP=-2', '-ar', str(SR), '-ac', '1', f'v_{i+1}.wav'], check=True)
    a, _ = sf.read(f'v_{i+1}.wav'); dur.append(len(a) / SR)
print('durações', [round(d, 2) for d in dur])

# --- tempos de palavra (texto do roteiro, tempos do whisper alinhados por proporção quando a contagem difere)
m = WhisperModel('small', device='cpu', compute_type='int8')
words = []
for i, (who, txt) in enumerate(rows):
    a, _ = sf.read(f'v_{i+1}.wav')
    x = np.interp(np.arange(int(len(a) * 16000 / SR)) * SR / 16000, np.arange(len(a)), a).astype(np.float32)
    segs, _ = m.transcribe(x, language='pt', word_timestamps=True)
    ws = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    sw = txt.split()
    if len(ws) == len(sw):
        words.append([(s, a_, b_) for s, (_, a_, b_) in zip(sw, ws)])
    else:   # distribui pelos caracteres dentro do trecho falado
        t0 = ws[0][1] if ws else 0; t1 = ws[-1][2] if ws else dur[i]
        tot = sum(len(s) for s in sw); acc = 0; lst = []
        for s in sw:
            a_ = t0 + (t1 - t0) * acc / tot; acc += len(s); lst.append((s, a_, t0 + (t1 - t0) * acc / tot))
        words.append(lst)
    print(i + 1, who, [w[0] for w in ws])

# --- linha do tempo
GAP, LEAD = 0.22, 0.25
scene_lines = [('c1', [0, 1]), ('c2', [2, 3]), ('c3', [4, 5]), ('c4', [6, 7])]
t = 0.0; starts = {}; scenes = []; cuts = []
pre = {'c1': 0.35, 'c2': 0.25, 'c3': 0.6, 'c4': 1.0}
post_last = {'c1': 0.35, 'c2': 0.35, 'c3': 0.35, 'c4': 0.2}
for img, ls in scene_lines:
    s0 = t; t += pre[img]
    for j, li in enumerate(ls):
        starts[li] = t; t += dur[li] + (GAP if j < len(ls) - 1 else post_last[img])
    if img == 'c4': t += 1.1   # Parafusinho desmaiado
    scenes.append({'img': img, 'start': s0, 'end': t}); cuts.append(s0) if s0 > 0 else None
end_t = t; t += 2.6
scenes[-1]['end'] = t
TOTAL = t

FOCUS = {  # (cx, cy, zoom) nas imagens 1170x2080
    'c1': {'wide': (585, 1040, 1.0), 'bora': (860, 860, 1.65), 'bern': (390, 1430, 1.75)},
    'c2': {'wide': (585, 1150, 1.15), 'paraf': (690, 1350, 1.45), 'bern': (370, 1420, 1.7)},
    'c3': {'wide': (585, 1150, 1.1), 'spark': (580, 1360, 1.7), 'bora': (880, 930, 1.75), 'bern': (390, 1420, 1.7)},
    'c4': {'wide': (585, 1040, 1.0), 'bern': (430, 1440, 1.5), 'bora': (740, 1240, 1.85), 'paraf': (930, 1690, 2.0), 'end': (585, 1100, 1.08)},
}
def k(tt, f, mv=0.45): return [tt, f[0], f[1], f[2], mv]
F = FOCUS
sc = {s['img']: s for s in scenes}
sc['c1']['cam'] = [k(0, F['c1']['wide']), k(starts[0], F['c1']['bora'], 0.6), k(starts[1] - 0.05, F['c1']['bern'], 0.18), k(sc['c1']['end'], F['c1']['bern'])]
sc['c2']['cam'] = [k(sc['c2']['start'], F['c2']['wide']), k(starts[2], F['c2']['paraf'], 0.5), k(starts[3] - 0.05, F['c2']['bern'], 0.3), k(sc['c2']['end'], F['c2']['bern'])]
sc['c3']['cam'] = [k(sc['c3']['start'], F['c3']['spark']), k(starts[4] - 0.05, F['c3']['bora'], 0.35), k(starts[5] - 0.05, F['c3']['bern'], 0.25), k(sc['c3']['end'], F['c3']['bern'])]
c4 = sc['c4']; faint = starts[7] + dur[7] + 0.15
c4['cam'] = [k(c4['start'], F['c4']['wide']), k(starts[6] - 0.05, F['c4']['bern'], 0.4), k(starts[7] - 0.05, F['c4']['bora'], 0.25),
             k(faint, F['c4']['paraf'], 0.2), k(end_t, F['c4']['end'], 0.6), k(c4['end'], F['c4']['end'])]

chunks = []
FUNC = {'a', 'o', 'e', 'de', 'em', 'um', 'só', 'é', 'se', 'há', 'não'}
for li, ws in enumerate(words):
    who = rows[li][0]; base = starts[li]; groups = []; cur = []
    for j, (s, a_, b_) in enumerate(ws):
        cur.append((s, a_, b_)); nxt = ws[j + 1] if j + 1 < len(ws) else None
        gap = (nxt[1] - b_) if nxt else 9
        if (s[-1] in '.,!?:…' and len(cur) >= 1 and (b_ - cur[0][1]) > 0.25) or gap > 0.3 or (len(cur) >= 3 and s.lower() not in FUNC):
            groups.append(cur); cur = []
    if cur:
        if groups and len(cur) == 1 and len(cur[0][0]) <= 3: groups[-1] += cur
        else: groups.append(cur)
    for gi, g in enumerate(groups):
        t0 = base + g[0][1] - 0.04
        t1 = base + groups[gi + 1][0][1] - 0.04 if gi + 1 < len(groups) else base + dur[li] + 0.18
        chunks.append({'t0': t0, 't1': t1, 'who': who, 'words': [w[0] for w in g]})

timeline = {
    'total': TOTAL, 'scenes': scenes, 'cuts': cuts, 'end': end_t,
    'hook': [0.0, starts[1] - 0.05],
    'hook_text': [[['POV: seu amigo comprou', '#111111']], [['um ', '#111111'], ['"clássico"', '#e63946']]],
    'chunks': chunks,
    'highlight': ['leve', 'furacão', 'ferrugem', 'coragem', 'zero', 'óleo', 'correia', 'voando', 'conta', 'oito', 'mil', 'pix', 'quarenta', 'oito'],
    'shakes': [[0.0, 0.8, 0.6], [starts[1], 0.5, 1.0], [c4['start'], 0.5, 0.7], [faint, 0.4, 1.2]],
    'starts': starts, 'dur': dur, 'faint': faint, 'lands': {},
}
json.dump(timeline, open('timeline.json', 'w'), ensure_ascii=False, indent=1)
voz = np.zeros(int((TOTAL + 1) * SR))
for li in range(len(rows)):
    a, _ = sf.read(f'v_{li+1}.wav'); i0 = int(starts[li] * SR); voz[i0:i0 + len(a)] += a[:len(voz) - i0]
sf.write('voz.wav', voz.astype(np.float32), SR)
print('total', round(TOTAL, 2), 'fim', round(end_t, 2))
for c in chunks: print(round(c['t0'], 2), round(c['t1'], 2), c['who'], ' '.join(c['words']))
