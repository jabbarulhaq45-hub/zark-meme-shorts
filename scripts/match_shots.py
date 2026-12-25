"""Find which second of the source every moment of the link comes from, with speed, crop and mirroring.
  python match_shots.py src.mp4 grid1.png:0:0.33:24:6 [grid2.png:...]
Each picture is a screenshot of the GRID in the browser (references/full-method.md, part 3). After its name come the values GRID
returned: first time, step, count, columns.
Second pass, for the exact cuts: the same with pictures every 0.1 s, plus --size X:WIDTH[:MIRRORED] = the crop's x and width that most
moments of the first pass show. It prints a ready cut list."""
import subprocess, sys
import cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
SIZE = None
if '--size' in sys.argv: k = sys.argv.index('--size'); SIZE = sys.argv[k + 1].split(':'); del sys.argv[k:k + 2]
cv2.setNumThreads(1); src = sys.argv[1]; bf = cv2.BFMatcher()
cap = cv2.VideoCapture(src); fps = cap.get(5); N = int(cap.get(7)); SW, SH = int(cap.get(3)), int(cap.get(4)); K = 640 / max(SW, SH); STEP = max(1, round(fps / 6)); raw = {}
for i in range(N):   # small grey copies of the source
    ok, f = cap.read()
    if not ok: break
    raw[i] = cv2.cvtColor(cv2.resize(f, None, fx=K, fy=K, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
FE = {}
def feat(i):
    if i not in FE and i in raw:
        p, d = cv2.SIFT_create(500).detectAndCompute(raw[i], None); FE[i] = (np.float32([q.pt for q in p]) / K if p else None, d)
    return FE.get(i, (None, None))
def score(P, d, i, wh):
    q, e = feat(i)
    if d is None or e is None or len(e) < 8: return None
    r = [a for a, b in (z for z in bf.knnMatch(d, e, k=2) if len(z) == 2) if a.distance < .75 * b.distance]
    if len(r) < 6: return None
    A, inl = cv2.estimateAffine2D(P[[x.queryIdx for x in r]], q[[x.trainIdx for x in r]], ransacReprojThreshold=5)
    if A is None or abs(A[0, 1]) > .15 * abs(A[0, 0]) or A[0, 0] <= 0 or A[1, 1] <= 0: return None
    x0, y0 = A @ [0, 0, 1]; x1, y1 = A @ [*wh, 1]; m = .09   # the crop must lie inside the source
    if x0 < -m * SW or y0 < -m * SH or x1 > (1 + m) * SW or y1 > (1 + m) * SH or not .5 < A[1, 1] / A[0, 0] < 2: return None
    return int(inl.sum()), i, A
def find(cell, flip):
    g = cv2.cvtColor(cv2.resize(cell[:, ::-1] if flip else cell, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2GRAY)
    p, d = cv2.SIFT_create(600).detectAndCompute(g, None)
    if not p or len(p) < 8: return None
    P = np.float32([q.pt for q in p]) / 3; wh = cell.shape[1::-1]; ix, ds = INDEX.knnSearch(d, 8, params=dict(checks=48))
    V = np.zeros(N); np.add.at(V, OWNER[ix.ravel()], np.repeat(1 / (1 + ds[:, :1]), 8, 1).ravel() * (ds <= ds[:, :1] * 1.6).ravel())   # every point votes for the frames that look like it
    R = [q for q in (score(P, d, i, wh) for i in np.argsort(-V)[:14] if V[i] > 0) if q]
    if not R: return None
    b = max(R, key=lambda r: r[0]); R = [q for q in (score(P, d, i, wh) for i in range(b[1] - STEP, b[1] + STEP + 1)) if q]
    n, i, A = max(R + [b], key=lambda r: r[0]); top = int(cell.shape[0] * .2)   # below the subtitle
    k = 4 / 5; c = norm(cv2.GaussianBlur(cv2.resize(cv2.cvtColor(cell[:, ::-1] if flip else cell, cv2.COLOR_BGR2GRAY), None, fx=k, fy=k), (0, 0), 1.2)[int(top * k):]); M = A * K; M[:, :2] /= k
    best = (-1, i)
    for j in range(max(0, i - round(3 * fps)), min(N, i + round(3 * fps) + 1)):   # same place, but which exact moment: compare the people too
        if j in raw:
            w = cv2.warpAffine(raw[j], M, (c.shape[1], c.shape[0] + int(top * k)), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)[int(top * k):]
            best = max(best, (float((norm(w) * c).mean()), j))
    q = score(P, d, best[1], wh)
    return (n, best[1], q[2] if q and q[0] > n * .6 else A, flip)
def norm(a): a = a.astype(np.float32); return (a - a.mean()) / (a.std() + 1e-6)
def one(z):
    T, cell = z
    if cell.std() < 6: return T, None
    L = [b for b in (find(cell, 0), find(cell, 1)) if b]; b = max(L, key=lambda b: b[0]) if L else None
    return T, b and (*b, cell.shape)
Z = []
for a in sys.argv[2:]:
    f, start, step, count, cols = a.rsplit(':', 4); g = cv2.imread(f); cols, count = int(cols), int(count)
    if g is None: sys.exit('cannot open ' + f)
    b, gr, r = (g[..., c].astype(int) for c in range(3)); pink = (b > 190) & (r > 190) & (gr < 90)   # GRID draws a pink frame around the picture
    C = np.where(pink.mean(0) > .25)[0]; R = np.where(pink.mean(1) > .5)[0]; bad = f + ': the pink frame is not complete. Make the picture smaller (fewer moments) and take the screenshot again.'
    if len(C) < 4 or len(R) < 4: sys.exit(bad)
    gc, gr = int(np.diff(C).argmax()), int(np.diff(R).argmax()); L, Rr, Tp, Bt = C[gc] + 1, C[gc + 1], R[gr] + 1, R[gr + 1]
    if Rr - L < 200 or Bt - Tp < 60: sys.exit(bad)
    w = (Rr - L) / cols; h = (Bt - Tp) / -(-count // cols)
    for k in range(count):
        x, y = L + k % cols * w, Tp + k // cols * h; Z.append((float(start) + k * float(step), g[int(y) + 2:int(y + h) - 3, int(x) + 2:int(x + w) - 3]))
if SIZE:   # second pass: size and side are known, slide every moment over every frame
    x0, cw = float(SIZE[0]), float(SIZE[1]); flip = len(SIZE) > 2; q = 120 / SW; small = np.array([cv2.GaussianBlur(cv2.resize(raw[i], (120, round(SH * q)), interpolation=cv2.INTER_AREA), (0, 0), .7) for i in sorted(raw)])
    def exact(z):
        T, cell = z
        if cell.std() < 14: return T, None
        g = cv2.cvtColor(cell, cv2.COLOR_BGR2GRAY); xs = x0 if not flip else SW - x0 - cw
        k = cw / g.shape[1] * q; g = cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        if flip: g = g[:, ::-1]; xx = x0
        else: xx = x0
        a = max(0, round(-xx * q)) + 2; b = min(g.shape[1], a + 116 - max(0, round(xx * q))); top = int(g.shape[0] * .2); t = g[top:g.shape[0] - 3, a:b]
        R = [cv2.minMaxLoc(cv2.matchTemplate(F, t, cv2.TM_CCOEFF_NORMED)) for F in small]; V = np.array([m[1] for m in R]); i = int(V.argmax())
        return T, (V, i, [(m[3][1] - top) / q for m in R])
    with ThreadPoolExecutor(4) as ex: E = list(ex.map(exact, Z))
    # best path: stay in the same shot (speed about 1) unless a cut is clearly better
    path, prev = [], None
    for T, b in E:
        if b is None or b[0].max() < .6: path.append((T, None, 0, 0)); prev = None; continue
        V, i, Y = b
        if prev:
            e = prev[1] + (T - prev[0]) * fps; lo, hi = max(0, int(e - 3)), min(len(V), int(e + 4))
            if lo < hi and V[lo:hi].max() > V[i] - .03: i = lo + int(V[lo:hi].argmax())
        path.append((T, i / fps, V[i], Y[i])); prev = (T, i)
    seg = []
    for T, t, v, y in path:
        if t is None: seg.append([T, None]); continue
        if seg and seg[-1][1] is not None and abs((t - T) - np.median([b - a for a, b, *_ in seg[-1][1][-6:]])) < .13 and abs(y - seg[-1][1][-1][3]) < 40: seg[-1][1].append((T, t, v, y))
        else: seg.append([T, [(T, t, v, y)]])
    print('link from-to -> source from-to | speed | crop y | likeness')
    for T, L in seg:
        if L is None: print('%6.2f  face, flash or not in this source' % T); continue
        a, b = L[0], L[-1]; print('%6.2f-%.2f -> %.3f-%.3f | %.2f | y %d | %.2f' % (a[0], b[0], a[1], b[1], np.polyfit([p[0] for p in L], [p[1] for p in L], 1)[0] if len(L) > 5 else 1, np.median([p[3] for p in L]), np.median([p[2] for p in L])))
    sys.exit()
with ThreadPoolExecutor(4) as ex: list(ex.map(feat, range(0, N, STEP)))
C = [i for i in range(0, N, STEP) if feat(i)[1] is not None]; OWNER = np.concatenate([np.full(len(feat(i)[1]), i) for i in C])
INDEX = cv2.flann.Index(np.concatenate([feat(i)[1] for i in C]), dict(algorithm=1, trees=4))
print('source %dx%d %.2f fps | link time -> source time | matching points (under 12 = not sure) | crop of the source (after mirroring) | stretch' % (SW, SH, fps))
with ThreadPoolExecutor(4) as ex:
    for T, b in ex.map(one, Z):
        if not b or b[0] < 7: print('%6.2f  no match (reaction picture, flash, or not in this source)' % T, flush=True); continue
        n, i, A, flip, (h, w, _) = b; x0, y0 = A @ [0, 0, 1]; x1, y1 = A @ [w, h, 1]
        if flip: x0, x1 = SW - x1, SW - x0
        print('%6.2f -> %7.3f | %3d | [%d,%d,%d,%d]%s | %.3f' % (T, i / fps, n, x0, y0, x1 - x0, y1 - y0, ' MIRRORED' if flip else '', A[1, 1] / A[0, 0]), flush=True)
