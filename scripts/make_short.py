"""Render a finished Short from a recipe.   python make_short.py edit.json     (options: references/recipe.md)"""
import numpy as np
import json, os, re, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1440, 60
AF = 'aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo'
cfg = json.load(open(sys.argv[1], encoding='utf-8')); BASE = os.path.dirname(os.path.abspath(sys.argv[1]))
sp = os.path.join(ROOT, 'my_assets', 'settings.json')
SET = json.load(open(sp, encoding='utf-8')) if os.path.exists(sp) else {}
path = lambda p: p if os.path.isabs(p) else os.path.join(BASE, p)
OUT = path(cfg['out']); TMP = os.path.splitext(OUT)[0] + '_parts'; os.makedirs(TMP, exist_ok=True)
TOP = int(SET.get('panel_top', 516)) // 2 * 2; PH = H - TOP   # the white box has ONE fixed height in every video; panel_top in the recipe is ignored on purpose
P = cfg['pieces']
if not cfg.get('own_video'):   # own_video: the user gave their own clip and there is no Short to copy
    from source_guard import STOP, check, same
    if not cfg.get('link') or not cfg.get('source'): raise SystemExit('Write "link" (the Short) and "source" (web address of the ORIGINAL video) in the recipe. No original yet? Follow references/find-original.md')
    for u in ([cfg['source']] if isinstance(cfg['source'], str) else cfg['source']):
        if same(u, cfg['link']): raise SystemExit(STOP % u)
    for f in sorted({p['clip'] for p in P if 'clip' in p}):
        if os.path.exists(path(f)): check(path(f), cfg['link'], f)

def run(a):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin', '-y'] + a, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode: raise SystemExit('ffmpeg failed: ' + r.stderr[-1500:])

def probe(p, what):
    return subprocess.run(['ffprobe', '-v', 'error', *what, '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip()

SFX = {}
def sound(n):
    """A path, or a file name somewhere inside the user's sfx_folder."""
    if not n: return None
    if os.path.exists(path(n)): return path(n)
    if not SFX and SET.get('sfx_folder'):
        for r, _, fs in os.walk(SET['sfx_folder']):
            for f in fs: SFX.setdefault(f.lower(), os.path.join(r, f))
    if n.lower() in SFX: return SFX[n.lower()]
    raise SystemExit('Sound not found: ' + n)

def emoji(ch):
    code = '-'.join('%x' % ord(c) for c in ch if ord(c) != 0xfe0f)
    d = os.path.join(ROOT, 'my_assets', 'emoji'); os.makedirs(d, exist_ok=True)
    for f in sorted(os.listdir(d)):
        if re.search(r'(^|_)%s(-fe0f)?\.png$' % code, f): return os.path.join(d, f)
    f = os.path.join(d, code + '.png')
    try:   # free Google Noto emoji
        u = 'https://raw.githubusercontent.com/googlefonts/noto-emoji/main/png/512/emoji_u%s.png' % code.replace('-', '_')
        b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=15).read(); open(f, 'wb').write(b); return f
    except Exception: pass
    for ff, s in (('C:/Windows/Fonts/seguiemj.ttf', 200), ('/System/Library/Fonts/Apple Color Emoji.ttc', 160), ('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)):
        if os.path.exists(ff):   # no internet: draw it with the computer's own emoji font
            im = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); ImageDraw.Draw(im).text((60, 60), ch, font=ImageFont.truetype(ff, s), embedded_color=True)
            im = im.crop(im.getbbox()); n = max(im.size); q = Image.new('RGBA', (n, n), (0, 0, 0, 0)); q.paste(im, ((n - im.width) // 2, (n - im.height) // 2)); q.save(f); return f
    raise SystemExit('No picture for the emoji %s. Put a PNG named %s.png in my_assets/emoji' % (ch, code))

def font(s, w):
    f = ImageFont.truetype(os.path.join(ROOT, 'assets', 'fonts', 'Montserrat.ttf'), s); f.set_variation_by_name(w); return f

EMO = [Image.open(emoji(e)).convert('RGBA').resize((124, 124), Image.LANCZOS) for e in cfg.get('emojis', [])]

def overlay(i, sub, tag=''):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, TOP - 1], fill='white')
    L = cfg['caption']; s = 88   # same text size every time; only long text shrinks
    inl = bool(cfg.get('emoji_inline')) and bool(EMO); low = 136 if EMO and not inl else 0; room = TOP - 100 - low
    ew = lambda s: len(EMO) * round(s * 1.06) + round(s * .2) if inl else 0   # emojis at the end of the last line
    while s > 30 and (max(d.textlength(l, font=font(s, 'ExtraBold')) + (ew(s) if l is L[-1] else 0) for l in L) > 1000 or s * 1.08 * len(L) > room): s -= 2
    f = font(s, 'ExtraBold'); y = round(TOP - 50 - low - s * 1.08 * len(L))   # the emojis always sit at the same place, the text right above them
    for l in L:
        x = (W - d.textlength(l, font=f) - (ew(s) if l is L[-1] else 0)) / 2
        for w in l.split(' '):
            d.text((x, y), w, font=f, fill='black'); x += d.textlength(w + ' ', font=f)
        if inl and l is L[-1]:
            for e in EMO: k = round(s * 1.02); im.alpha_composite(e.resize((k, k), Image.LANCZOS), (round(x), y + round(s * .1))); x += round(s * 1.06)
        y += round(s * 1.08)
    x = (W - 132 * len(EMO) + 8) // 2
    for e in ([] if inl else EMO): im.alpha_composite(e, (x, min(y + 12, TOP - 128))); x += 132
    if sub:
        s = cfg.get('sub_size', 56)
        hot = sub; sub = sub.replace('*', '')   # *word* = yellow word
        while s > 24 and d.textlength(sub, font=font(s, 'Bold')) > 1000: s -= 2
        f = font(s, 'Bold'); y = TOP + 40 if cfg.get('sub_pos', 'bottom') == 'top' else H - 110
        x = (W - d.textlength(sub, font=f)) / 2; d.text((x, y), sub, font=f, fill='white', stroke_width=max(5, s // 9), stroke_fill='black')
        for k, part in enumerate(hot.split('*')):
            if k % 2: d.text((x, y), part, font=f, fill='#ffe21f')
            x += d.textlength(part, font=f)
    p = os.path.join(TMP, 'o%02d%s.png' % (i, tag)); im.save(p); return p

def length(p):   # whole frames, so sound and picture never drift apart
    return max(1, round((p['dur'] if 'image' in p else (p['to'] - p['from']) / p.get('speed', 1)) * FPS)) / FPS

LEVEL = {}
def auto_vol(p):   # "vol": "auto" = quiet talking up, shouting down, so every line is equally loud
    f = path(p['clip'])
    if f not in LEVEL:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-map', '0:a:0', '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], capture_output=True).stdout
        b = np.frombuffer(r[:len(r) // 2 * 2], np.int16).astype(np.float32) / 32768; b = b[:len(b) // 400 * 400].reshape(-1, 400); LEVEL[f] = np.sqrt((b ** 2).mean(1))   # 0.05 s steps
    a = p.get('audio_from', p['from']); L = LEVEL[f][max(0, int((a - .4) * 20)):int((a + p['to'] - p['from'] + .4) * 20) + 1]
    return round(float(np.clip(.14 / max(np.percentile(L, 85), 1e-4), .5, 14)), 2) if len(L) else 1
def render(i):
    p = P[i]; dur = length(p); n = round(dur * FPS); img = 'image' in p; src = path(p['image'] if img else p['clip'])
    if not os.path.exists(src): raise SystemExit('File not found: ' + src)
    v = []; has = False
    if img: inp = ['-loop', '1', '-framerate', str(FPS), '-t', str(dur), '-i', src]
    else:
        full = float(probe(src, ['-show_entries', 'format=duration']))
        if p['to'] > full + .05: raise SystemExit('Piece %d ends at %s but the source is only %.2f s' % (i + 1, p['to'], full))
        inp = ['-ss', str(p['from']), '-t', str(p['to'] - p['from'] + .1), '-i', src]; v.append('setpts=(PTS-STARTPTS)/%s' % p.get('speed', 1))
        has = bool(probe(src, ['-select_streams', 'a:0', '-show_entries', 'stream=index']))
    v.append('fps=%d' % FPS)
    if p.get('mirror'): v.append('hflip')
    if p.get('crop'): x, y, w, h = p['crop']; v.append(f'crop={w}:{h}:{x}:{y}')
    if p.get('crop_to'):   # the frame glides from crop to crop_to (same size), to follow a moving person
        X1, Y1 = p['crop_to'][:2]; v[-1] = f"crop={w}:{h}:'{x}+({X1}-{x})*min(n/{n},1)':'{y}+({Y1}-{y})*min(n/{n},1)'"
    z = p.get('zoom', 1); X, Y = p.get('x', .5), p.get('y', .5)
    if p.get('squash'): v.append(f'scale={round(W*z/2)*2}:{round(PH*z/2)*2}:flags=lanczos')
    else: v.append(f'scale={round(W*z/2)*2}:{round(PH*z/2)*2}:force_original_aspect_ratio=increase:flags=lanczos')
    v.append(f'crop={W}:{PH}:(iw-ow)*{X}:(ih-oh)*{Y}')
    lut = p.get('lut', None if img else cfg.get('lut'))
    if lut: v.append("format=gbrp,lut3d=file='%s'" % os.path.relpath(path(lut)).replace('\\', '/'))
    if p.get('grade'): v.append(p['grade'])
    push = p.get('push', .05 if img else 0)
    if push: v.append(f"scale={W*2}:{PH*2},zoompan=z='1+{push}*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{PH}:fps={FPS}")
    if p.get('flash'): v.append('fade=t=in:st=0:d=%.3f:color=white' % min(.18, dur / 2))
    if i + 1 < len(P) and P[i + 1].get('flash'): v.append('fade=t=out:st=%.3f:d=%.3f:color=white' % (max(0, dur - .09), min(.09, dur / 2)))
    fc = f"[0:v]{','.join(v)},setsar=1,tpad=stop_mode=clone:stop_duration=1,pad={W}:{H}:0:{TOP}[b];[b][1:v]overlay=0:0:format=gbrp,trim=end_frame={n},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v];"
    if p.get('subs'):   # [[source second, text], ...]: the subtitle changes inside one piece, so the sound is never cut
        T = [max(0, min(dur, (s - p.get('from', 0)) / p.get('speed', 1))) for s, _ in p['subs']] + [dur + 1]; L = [(T[0], overlay(i, '', '_e'))] if T[0] > .001 else []
        L += [(T[k + 1] - T[k], overlay(i, x, '_%d' % k)) for k, (_, x) in enumerate(p['subs'])]
        q = os.path.join(TMP, 'o%02d.txt' % i); open(q, 'w', encoding='utf-8').write(''.join("file '%s'\nduration %.4f\n" % (os.path.basename(f), d) for d, f in L if d > .001) + "file '%s'\n" % os.path.basename(L[-1][1]))
        ov = ['-f', 'concat', '-safe', '0', '-i', q]; fc = fc.replace('[b][1:v]overlay', '[1:v]fps=%d[t];[b][t]overlay' % FPS)
    else: ov = ['-loop', '1', '-framerate', str(FPS), '-i', overlay(i, p.get('sub'))]
    a = ov + ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo']
    if has:
        s = p.get('speed', 1); t = []
        while s > 2: t.append('atempo=2'); s /= 2
        while s < .5: t.append('atempo=0.5'); s *= 2
        # tiny fades stop clicks at the cuts
        au = '0:a'
        if 'audio_from' in p:   # the voice comes from another second than the picture
            a += ['-ss', str(p['audio_from']), '-t', str(p['to'] - p['from'] + .1), '-i', src]; au = '%d:a' % (4 if p.get('sfx') else 3)
        fc += f"[{au}]{','.join(t + ['atempo=%s' % s])},{AF},volume={auto_vol(p) if p.get('vol') == 'auto' else p.get('vol', 1)},afade=t=in:d=0.005[m];"
    else: fc += '[2:a]anull[m];'
    if p.get('sfx'):
        k = a.index('anullsrc=r=48000:cl=stereo') + 1; a[k:k] = ['-ss', str(p.get('sfx_start', 0)), '-i', sound(p['sfx'])]
        fc += f"[3:a]loudnorm=I=-18:TP=-2,{AF},volume={p.get('sfx_vol', 1)}[s];[m][s]amix=inputs=2:normalize=0:duration=longest[q];"
    else: fc += '[m]anull[q];'
    fc += f'[q]apad,atrim=0:{dur:.6f},afade=t=out:st={max(0, dur - .005):.6f}:d=0.005[a]'
    o = os.path.join(TMP, '%02d.mov' % i)
    run(inp + a + ['-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-c:a', 'pcm_s16le', o])
    return o

if not P: raise SystemExit('No pieces')
for p in P:   # read the sound once, before the pieces are made side by side
    if p.get('vol') == 'auto' and 'clip' in p: auto_vol(p)
with ThreadPoolExecutor(3) as ex: parts = list(ex.map(render, range(len(P))))
D = [length(p) for p in P]; START = [sum(D[:i]) for i in range(len(P))]; END = sum(D)
FL = [START[i] for i, p in enumerate(P) if p.get('flash') and i]
for a, b in zip(FL, FL[1:] + [END]):
    if b - a < .3: print('WARNING: less than 0.3 s after the flash at %.2f s' % a)
lst = os.path.join(TMP, 'list.txt'); open(lst, 'w', encoding='utf-8').write(''.join("file '%s'\n" % os.path.basename(x) for x in parts))

inp = ['-f', 'concat', '-safe', '0', '-i', lst]; fc = f'[0:a]{AF}[x0];'; k = 1; TRACKS = {'whoosh': [], 'hit': [], 'music': []}
def add(kind, src, start, dur, vol, at):
    global inp, fc, k
    TRACKS[kind].append({'path': os.path.abspath(src), 'start': start, 'dur': dur, 'vol': vol, 'at': at})
    inp += ['-ss', str(start), '-i', src]
    fc += f'[{k}:a]{AF},atrim=0:{dur:.3f},afade=t=out:st={max(0, dur - .1):.3f}:d=0.1,volume={vol},adelay={round(at * 1000)}:all=1[x{k}];'; k += 1
def made(name, expr):   # simple built-in sound for users without their own
    f = os.path.join(TMP, name + '.wav'); run(['-f', 'lavfi', '-i', expr, '-ar', '48000', '-ac', '2', f]); return f
if cfg.get('flash_sounds', True) and FL:
    w, h = sound(SET.get('whoosh')), sound(SET.get('hit')); wv, hv = (.28 if w else .5), (.42 if h else .6)
    w = w or made('whoosh', 'anoisesrc=d=0.5:c=pink:a=0.5,bandpass=f=1400:w=1200,afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.25')
    h = h or made('hit', "aevalsrc='0.8*sin(2*PI*(45*t+6*(1-exp(-18*t))))*exp(-7*t)':d=0.7")
    wl, hl = (min(m, float(probe(f, ['-show_entries', 'format=duration']))) for f, m in ((w, 1.4), (h, 1.5)))
    for i, t in enumerate(FL):
        nx = FL[i + 1] if i + 1 < len(FL) else END + .25; at = max(0, t - .25)
        add('whoosh', w, 0, min(wl, nx - .25 - at, END - at), wv, at); add('hit', h, 0, min(hl, nx - t, END - t), hv, t)
mus = cfg.get('music', SET.get('music'))
if mus:
    mus = sound(mus); ms = cfg.get('music_start', SET.get('music_start', 28))
    if float(probe(mus, ['-show_entries', 'format=duration'])) < ms + END: raise SystemExit('The music is too short to start at %s s' % ms)
    add('music', mus, ms, END, cfg.get('music_vol', SET.get('music_vol', .5)), 0)
fc += ''.join('[x%d]' % i for i in range(k)) + f'amix=inputs={k}:normalize=0:duration=first,'
mix = os.path.join(TMP, 'mix.wav')
run(inp + ['-filter_complex', fc + 'anull[a]', '-map', '[a]', '-c:a', 'pcm_f32le', mix])
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostdin', '-i', mix, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
m = re.findall(r'I:\s+(-?[\d.]+) LUFS', r); gain = max(-20, min(20, -14 - float(m[-1]))) if m else 0
run(['-f', 'concat', '-safe', '0', '-i', lst, '-i', mix, '-map', '0:v', '-map', '1:a', '-af', f'volume={gain:.2f}dB,alimiter=limit=0.89:level=0,aresample=48000',
     '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-r', str(FPS), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-t', f'{END:.4f}', '-movflags', '+faststart', OUT])
print('MADE %s | %.2f s | %d pieces | flashes at %s | music %s' % (OUT, END, len(P), [round(t, 2) for t in FL], 'ON' if mus else 'OFF'))

# what scripts/capcut_project.py needs: the picture and voices, with music and flash sounds as separate tracks
clean = os.path.abspath(os.path.splitext(OUT)[0] + '_capcut.mp4')
run(['-f', 'concat', '-safe', '0', '-i', lst, '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-g', '10', '-bf', '0', '-r', str(FPS), '-pix_fmt', 'yuv420p',
     '-vf', 'tpad=stop_mode=clone:stop_duration=0.4', '-c:a', 'aac', '-b:a', '256k', clean])
json.dump({'video': clean, 'pieces': [[START[i], D[i]] for i in range(len(P))], 'end': END, 'gain': 10 ** (gain / 20), 'tracks': TRACKS},
          open(os.path.join(TMP, 'project.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
