"""Copy the link's exact crop, mirror and colour grading.
  python match_link.py src.mp4 look.cube TIME=link1.jpg [TIME=link2.jpg ...] [--panel-top 0.30] [--panel-bottom 1.0]
TIME = second in the source that shows the same moment as the picture. The pictures are still images of the link:
its public thumbnails (for YouTube: i.ytimg.com/vi/<id>/oar1.jpg, oar2.jpg, oar3.jpg) or browser screenshots of only the video.
--panel-top / --panel-bottom = where the video starts and ends in the picture, as a part of its height (without white or black bars).
Prints the crop for edit.json and writes a colour file for the "lut" option."""
import subprocess, sys, cv2, numpy as np
A = sys.argv[1:]; top, bottom = .3, 1.0
if '--panel-top' in A: i = A.index('--panel-top'); top = float(A[i + 1]); del A[i:i + 2]
if '--panel-bottom' in A: i = A.index('--panel-bottom'); bottom = float(A[i + 1]); del A[i:i + 2]
src, cube, pairs = A[0], A[1], [a.split('=', 1) for a in A[2:]]
a, b = [], []
def frame(t):   # ffmpeg, not OpenCV: OpenCV mixes up the colour standard of HD videos, and the video maker uses ffmpeg too
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', 'format=gbrp', '-c:v', 'png', '-f', 'image2pipe', '-'], capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(r, np.uint8), 1) if r else None
def fit(img, ref):
    s = cv2.SIFT_create(5000); k1, d1 = s.detectAndCompute(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), None); k2, d2 = s.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), None)
    if d1 is None or d2 is None: return 0, None
    g = [m[0] for m in cv2.BFMatcher().knnMatch(d2, d1, k=2) if len(m) == 2 and m[0].distance < .72 * m[1].distance]
    if len(g) < 8: return 0, None
    # sizes and position only (separate width/height because some links are squashed)
    p, q = np.float32([k2[m.queryIdx].pt for m in g]), np.float32([k1[m.trainIdx].pt for m in g])
    M, ok = cv2.estimateAffine2D(p, q, ransacReprojThreshold=4); return (int(ok.sum()), M) if M is not None else (0, None)
for t, f in pairs:
    fr = frame(float(t)); ok = fr is not None; im = cv2.imread(f)
    if not ok or im is None: raise SystemExit('Cannot read %s or second %s' % (f, t))
    ref = im[round(im.shape[0] * top):round(im.shape[0] * bottom)]; H, W = ref.shape[:2]
    n, M, flip = max(((*fit(fr, ref), False), (*fit(fr[:, ::-1].copy(), ref), True)), key=lambda r: r[0])
    if n < 12: print('%s: NO MATCH (%d points). Try another second; the moment must be the same.' % (f, n)); continue
    x, y = M[:, 2]; w, h = M[0, 0] * W, M[1, 1] * H
    print('%s: crop [%d, %d, %d, %d]%s%s  (%d points)' % (f, x, y, w, h, '  mirror: true (crop is measured after mirroring)' if flip else '', '  squash: true' if abs(w / h / (W / H) - 1) > .03 else '', n))
    if w < 20 or h < 20: continue
    g = cv2.warpAffine(fr[:, ::-1] if flip else fr, M, (W, H), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderValue=(0, 0, 0))
    s = lambda i: cv2.resize(cv2.GaussianBlur(i, (0, 0), 5), (90, 84), interpolation=cv2.INTER_AREA).reshape(-1, 3)[:, ::-1].astype(np.float32) / 255
    a.append(s(g)); b.append(s(ref))
if not a: raise SystemExit('No colours copied.')
a, b = np.vstack(a), np.vstack(b); k = (b.max(1) < .97) & (b.min(1) > .01) & (a.max(1) > .01); a, b = a[k], b[k]
X = lambda c: np.c_[c, np.ones(len(c))]; cw = .3 + 3 * (b.max(1) - b.min(1)); w = cw.copy()   # strong colours are few but they make the look
before = np.median(np.abs(a - b))
for _ in range(20):   # ignores subtitles and other added things
    # small pull towards "no change" keeps colours that are missing in the pictures natural
    R = np.vstack([X(a) * w[:, None], np.eye(4) * len(a) ** .5 * .05]); Y = np.vstack([b * w[:, None], np.eye(4)[:, :3] * len(a) ** .5 * .05])
    T = np.linalg.lstsq(R, Y, rcond=None)[0]; e = np.abs(X(a) @ T - b).max(1); w = cw / np.sqrt(np.maximum(e, .06))
n = 33; g = np.linspace(0, 1, n); c = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3)[:, ::-1]
open(cube, 'w').write('LUT_3D_SIZE %d\n' % n + '\n'.join('%.5f %.5f %.5f' % tuple(v) for v in np.clip(X(c) @ T, 0, 1)))
o = np.clip(X(a) @ T, 0, 1); st = lambda c: (c.max(1) - c.min(1)).mean()
print('COLOURS -> %s | colour difference to the link: before %.3f, after %.3f | colour strength: link %.3f, source %.3f, ours %.3f (ours must be close to the link)' % (cube, before, np.median(np.abs(o - b)), st(b), st(a), st(o)))
