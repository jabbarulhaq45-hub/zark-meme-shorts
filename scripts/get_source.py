"""Download an original source clip for a Short, gently, with automatic retry.

Usage:
  python get_source.py ORIGINAL_URL OUT_DIR NAME --link LINK_OF_THE_SHORT [--section START-END] [--max-wait-min 45]

- Refuses the linked Short itself: the source must be the ORIGINAL video.
- Never downloads the same URL twice (cache file OUT_DIR/.done.txt).
- YouTube: paces requests (--sleep-requests), uses Deno if installed, optional --section
  (e.g. 38:50-39:45) so only the needed part is fetched.
- On YouTube's "confirm you're not a bot" block: waits 3, 6, 12, 24 ... minutes and retries,
  and meanwhile watches the user's Downloads folder (IDM users: Downloads\\Individual Videos) for a manually
  downloaded copy (newest .mp4 whose name contains a word from NAME or any new .mp4).
- Prints DONE <path> on success, or GAVE_UP after --max-wait-min.
No cookies, no player-client switching, no third-party downloader sites.
"""
import os, sys, time, glob, shutil, subprocess, argparse
from source_guard import STOP, check, same

ap = argparse.ArgumentParser()
ap.add_argument('url'); ap.add_argument('out_dir'); ap.add_argument('name')
ap.add_argument('--link', required=True, help='the Short that is being remade')
ap.add_argument('--section', default=None)
ap.add_argument('--max-wait-min', type=float, default=45)
a = ap.parse_args()
if same(a.url, a.link): raise SystemExit(STOP % a.url)

os.makedirs(a.out_dir, exist_ok=True)
cache = os.path.join(a.out_dir, '.done.txt')
target = os.path.join(a.out_dir, a.name + '.mp4')
done = open(cache).read().split('\n') if os.path.exists(cache) else []
if a.url in done and os.path.exists(target):
    print('DONE', target, '(cached)'); sys.exit(0)

IDM = os.path.join(os.path.expanduser('~'), 'Downloads', 'Individual Videos')
start_ts = time.time()

def finish(path, note=''):
    try: check(path, a.link)
    except SystemExit:
        os.replace(path, path + '.is_the_short'); raise
    open(cache, 'a').write(a.url + '\n'); print('DONE', path, note); sys.exit(0)

def deno():
    for p in [shutil.which('deno')] + glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\WinGet\Packages\DenoLand*\deno.exe')):
        if p and os.path.exists(p): return p
    return None

def attempt():
    cmd = [sys.executable, '-m', 'yt_dlp', '-f', 'bv*+ba/b', '-S', 'res:1080', '--merge-output-format', 'mp4',
           '--no-playlist', '-o', target, '--retries', '3']
    if 'youtube.com' in a.url or 'youtu.be' in a.url:
        cmd += ['--sleep-requests', '1.5']
        d = deno()
        if d: cmd += ['--js-runtimes', f'deno:{d}']
    if a.section: cmd += ['--download-sections', '*' + a.section]
    cmd.append(a.url)
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0 and os.path.exists(target), (r.stdout + r.stderr)[-400:]

def idm_copy():
    if not os.path.isdir(IDM): return None
    words = [w.lower() for w in a.name.replace('_', ' ').split() if len(w) > 3]
    new = [f for f in glob.glob(os.path.join(IDM, '*.mp4')) if os.path.getmtime(f) > start_ts]
    for f in sorted(new, key=os.path.getmtime, reverse=True):
        if not words or any(w in os.path.basename(f).lower() for w in words) or len(new) == 1:
            return f
    return None

wait = 3
while True:
    ok, log = attempt()
    if ok:
        finish(target)
    blocked = 'not a bot' in log or 'Sign in to confirm' in log
    print('FAILED (bot block)' if blocked else 'FAILED', log.strip().splitlines()[-1:] if log else '')
    if not blocked and a.section:   # the site refused a part: get the whole video, then cut the part here
        part, a.section, final = a.section, None, target
        target = os.path.join(a.out_dir, a.name + '_full.mp4')
        print('Section failed; downloading the whole video and cutting', part)
        if not os.path.exists(target):
            ok, log = attempt()
            if not ok: print('FAILED', log.strip()[-300:]); sys.exit(2)
        s, e = (sum(float(x) * 60 ** i for i, x in enumerate(reversed(q.split(':')))) for q in part.split('-'))
        r = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-ss', str(s), '-to', str(e), '-i', target,
                            '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '256k', final])
        if r.returncode: sys.exit(2)
        finish(final)
    if not blocked: sys.exit(2)
    deadline = time.time() + wait * 60
    while time.time() < deadline:
        f = idm_copy()
        if f:
            shutil.copy2(f, target); finish(target, '(from IDM folder)')
        if (time.time() - start_ts) / 60 > a.max_wait_min:
            print('GAVE_UP after', a.max_wait_min, 'min'); sys.exit(3)
        time.sleep(15)
    wait = min(wait * 2, 24)
