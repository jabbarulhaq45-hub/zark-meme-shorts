"""Which file in the user's sound effects folder is closest to a sound in the link?
python match_sound.py heard.txt [sfx folder] [part of a subfolder or file name to search in]
heard.txt comes from the sound snippet in references/full-method.md. Prints the 6 best files for every sound."""
import os, subprocess, sys, json, hashlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = os.path.join(H, 'my_assets', 'settings.json')
R = sys.argv[2] if len(sys.argv) > 2 else (json.load(open(S, encoding='utf-8')).get('sfx_folder') if os.path.exists(S) else '')
if not R or not os.path.isdir(R): sys.exit('Sound effects folder not found. Give it as the second argument.')
only = sys.argv[3].lower() if len(sys.argv) > 3 else ''
F = [os.path.join(d, f) for d, _, fs in os.walk(R) for f in fs if f.lower().endswith(('.wav', '.mp3', '.m4a', '.ogg')) and only in os.path.join(d, f).lower()]
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'; E = 80 * 100 ** (np.arange(31) / 30); hz = 48000 / 2048; win = np.blackman(2048)
def bands(f):
    try: a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-t', '2.5', '-i', f, '-vn', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, timeout=20).stdout, np.float32)
    except Exception: return None
    if len(a) < 2400: return None
    a = np.concatenate([np.zeros(4800, np.float32), a, np.zeros(24000, np.float32)]); n = (len(a) - 2048) // 960
    P = (np.abs(np.fft.rfft(a[np.arange(n)[:, None] * 960 + np.arange(2048)] * win, axis=1)) / 1024) ** 2
    return (10 * np.log10(np.stack([P[:, max(1, int(E[b] // hz)):int(np.ceil(E[b + 1] / hz)) + 1].mean(1) for b in range(30)], 1) + 1e-9)).astype(np.float32)
C = os.path.join(H, 'my_assets', 'sounds_%s.npz' % hashlib.md5((R + '|' + only + '|%d' % len(F)).encode()).hexdigest()[:8])
if os.path.exists(C): z = np.load(C); L = [z[str(i)] if str(i) in z else None for i in range(len(F))]
else:
    with ThreadPoolExecutor(4) as x: L = list(x.map(bands, F))
    os.makedirs(os.path.dirname(C), exist_ok=True); np.savez_compressed(C, **{str(i): b for i, b in enumerate(L) if b is not None})
W = {}; k = None
for l in open(sys.argv[1], encoding='utf-8'):
    l = l.strip()
    if not l: continue
    if l.startswith('#'): k = l[1:].strip(); W[k] = []
    elif k is not None and len(l.split()[-1]) == 30: W[k].append([A.index(ch) / .6 - 105 for ch in l.split()[-1]])
sq = lambda x: np.log(np.exp(x / 20 * 1.533) + 1e-3)
for k, r in W.items():
    if len(r) < 3: print(k, 'too short'); continue
    r = sq(np.array(r)); r -= r.mean(); r /= np.linalg.norm(r); off = np.arange(len(r)) * 3; o = []
    for f, B in zip(F, L):
        if B is None or len(B) <= off[-1]: continue
        st = np.arange(min(14, len(B) - off[-1])); G = sq(B[st[:, None] + off]); G = G - G.mean((1, 2), keepdims=True)
        c = np.nan_to_num((G * r).sum((1, 2)) / (np.linalg.norm(G.reshape(len(st), -1), axis=1) + 1e-9)); o.append((float(c.max()), os.path.relpath(f, R)))
    print(k); [print('   %.3f  %s' % q) for q in sorted(o, reverse=True)[:6]]
print(len(F), 'files compared. Above 0.90 is probably the same sound; lower is only the closest. Listen if you can.')
