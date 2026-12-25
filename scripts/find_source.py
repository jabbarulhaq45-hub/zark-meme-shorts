"""Search YouTube many ways at once for the original video.   python find_source.py --link LINK "search 1" "search 2" ... [--out found.jpg] [--each 12]
Prints every result, and makes a picture: the link's own pictures in the top row, the results below with their numbers. LOOK at it."""
import argparse, io, json, re, subprocess, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
from source_guard import link_pictures, same
ap = argparse.ArgumentParser(); ap.add_argument('searches', nargs='+'); ap.add_argument('--link', required=True); ap.add_argument('--out', default='found.jpg'); ap.add_argument('--each', type=int, default=12)
a = ap.parse_args(); sys.stdout.reconfigure(encoding='utf-8')

def search(x):
    q, shorts = x
    if shorts: return search_shorts(q)
    r = subprocess.run([sys.executable, '-m', 'yt_dlp', '--flat-playlist', '-J', 'ytsearch%d:%s' % (a.each, q)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    try: return json.loads(r.stdout).get('entries') or []
    except ValueError: print('SEARCH FAILED: %s | %s' % (q, r.stderr.strip()[-200:])); return []

def search_shorts(q):
    """YouTube's Shorts results; the normal search leaves them out."""
    u = 'https://www.youtube.com/results?hl=en&search_query=%s&sp=EgIQCQ%%253D%%253D' % urllib.parse.quote_plus(q); L = []
    def walk(o):
        if isinstance(o, dict):
            s = o.get('shortsLockupViewModel')
            if isinstance(s, dict):
                v = str(s.get('entityId', ''))[-11:]; t = (s.get('accessibilityText') or '').replace(' - play Short', '')
                m = re.search(r', ([\w. ]+) views, ', t); L.append({'id': v, 'title': t.split(', ' + m.group(1) + ' views')[0] if m else t, 'view_count': m.group(1) if m else '?', 'channel': 'SHORT', 'short': True})
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    for go in range(2):
        try:
            h = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)', 'Accept-Language': 'en'}), timeout=25).read().decode('utf-8', 'replace')
            walk(json.loads(re.search(r'var ytInitialData = (\{.*?\});</script>', h, re.S).group(1)))
        except Exception as e: print('SHORTS SEARCH FAILED: %s | %s' % (q, e))
        if L: break
        u = u.split('&sp=')[0]   # nothing with the Shorts filter: the normal page often shows a few
    return L[:a.each]

def picture(u):
    try: return Image.open(io.BytesIO(u if isinstance(u, bytes) else urllib.request.urlopen(u, timeout=15).read())).convert('RGB')
    except Exception: return None

with ThreadPoolExecutor(3) as ex: R = list(ex.map(search, [(q, k) for q in a.searches for k in (1, 0)]))
seen = {}
for i in range(a.each):   # best results of every search first
    for L in R:
        if i < len(L) and L[i].get('id') and not same('https://youtu.be/' + L[i]['id'], a.link): seen.setdefault(L[i]['id'], L[i])
E = list(seen.values())[:56]
for i, e in enumerate(E):
    print('%2d  https://www.youtube.com/watch?v=%s | %s | %s s | %s views | %s' % (i, e['id'], (e.get('title') or '')[:80], round(e.get('duration') or 0), e.get('view_count') or '?', e.get('channel') or e.get('uploader') or '?'))
with ThreadPoolExecutor(12) as ex: T = list(ex.map(picture, ['https://i.ytimg.com/vi/%s/%s.jpg' % (e['id'], 'oar2' if e.get('short') else 'mqdefault') for e in E]))
top = [p for p in map(picture, link_pictures(a.link)) if p]
W, H, C = 200, 116, 7; im = Image.new('RGB', (C * W, 300 + (len(E) + C - 1) // C * H), 'black'); d = ImageDraw.Draw(im)
for i, p in enumerate(top[:7]): p.thumbnail((196, 296)); im.paste(p, (i * W, 0))
d.text((len(top[:7]) * W + 10, 10), 'TOP ROW = the link. Below = results.', fill='yellow')
for i, p in enumerate(T):
    x, y = i % C * W, 300 + i // C * H
    if p: p.thumbnail((196, 112)); im.paste(p, (x, y))
    d.rectangle([x, y, x + 22, y + 13], fill='black'); d.text((x + 3, y + 1), str(i), fill='yellow')
im.save(a.out); print('%d results. PICTURE: %s (look at it and compare)' % (len(E), a.out))
if not E: sys.exit(1)
