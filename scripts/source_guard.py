"""Makes sure the video being edited is the ORIGINAL and not the linked Short. Used by get_source.py and make_short.py."""
import os, re, subprocess, sys, urllib.request
STOP = ('STOPPED: %s is the linked Short itself (joke box, subtitles, watermark). Never edit from it.\n'
        'Find the original video: references/find-original.md, all rounds. Then download it with get_source.py.')

def video_id(u):
    m = re.search(r'(?:youtu\.be/|[?&]v=|/shorts/|/embed/|/live/)([\w-]{11})', u or '') or re.search(r'(?:/video/|/reels?/|/p/)([\w-]+)', u or '')
    return m.group(1) if m else (u or '').split('?')[0].rstrip('/').lower()

def same(a, b): return bool(a and b) and video_id(a) == video_id(b)

def link_pictures(link):
    """The link's public thumbnails as raw image bytes."""
    if re.search(r'youtu\.?be', link): urls = ['https://i.ytimg.com/vi/%s/oar%d.jpg' % (video_id(link), i) for i in (1, 2, 3)]
    else:
        r = subprocess.run([sys.executable, '-m', 'yt_dlp', '--skip-download', '--no-playlist', '--print', 'thumbnail', link], capture_output=True, text=True)
        urls = [x for x in r.stdout.split() if x.startswith('http')]
    L = []
    for u in urls:
        try: L.append(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=15).read())
        except Exception: pass
    return L

def is_short(path, link):
    """True: the file shows the link's own pictures. False: it does not. None: could not compare."""
    import cv2, numpy as np
    T = [cv2.imdecode(np.frombuffer(b, np.uint8), 0) for b in link_pictures(link)]; T = [t for t in T if t is not None]
    if not T: return None
    norm = lambda a: (a - a.mean()) / (a.std() + 1e-6)
    T = [(t.shape[1] / t.shape[0], norm(cv2.resize(t, (90, 160), interpolation=cv2.INTER_AREA).astype(np.float32))) for t in T]
    p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
    a = int(p[0]) / int(p[1]); T = [t for r, t in T if abs(r - a) < .06]
    if not T: return False   # another shape than the link's pictures
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-t', '180', '-i', path, '-vf', 'fps=6,scale=90:160:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8)[:len(raw) // 14400 * 14400].reshape(-1, 160, 90).astype(np.float32)
    best = max((float((norm(f) * t).mean()) for f in F for t in T), default=0)
    if os.environ.get('GUARD_DEBUG'): print('best likeness %.3f' % best)
    return best > .9   # the Short itself scores about .98, real originals .3-.7

def check(path, link, name=None):
    r = is_short(path, link)
    if r: raise SystemExit(STOP % (name or path))
    if r is None: print('NOTE: could not compare with the link\'s pictures. Look at the source yourself: no joke box, no subtitles, no watermark.')
