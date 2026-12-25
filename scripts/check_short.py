"""Check a rendered Short.   python check_short.py edit.json [--speech]
Makes "<out>_sheet.jpg" (the middle of every piece + the last frame). LOOK at it."""
import json, os, re, subprocess, sys, io
from PIL import Image, ImageDraw
cp = os.path.abspath(sys.argv[1]); c = json.load(open(cp, encoding='utf-8')); o = os.path.join(os.path.dirname(cp), c['out'])
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate:format=duration', '-of', 'json', o], capture_output=True, text=True).stdout)
v = [s for s in pr['streams'] if s['codec_type'] == 'video'][0]; dur = float(pr['format']['duration'])
L = [max(1, round((p['dur'] if 'image' in p else (p['to'] - p['from']) / p.get('speed', 1)) * 60)) / 60 for p in c['pieces']]
bad = []
if (v['width'], v['height'], v['r_frame_rate']) != (1080, 1440, '60/1'): bad.append('wrong size or fps')
if abs(dur - sum(L)) > .1: bad.append('length %.2f, expected %.2f' % (dur, sum(L)))
if len(pr['streams']) < 2: bad.append('no sound')
sf = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'my_assets', 'settings.json')
top = int(json.load(open(sf, encoding='utf-8')).get('panel_top', 516)) // 2 * 2 if os.path.exists(sf) else 516   # same fixed white box as make_short.py
e = subprocess.run(['ffmpeg', '-hide_banner', '-nostdin', '-i', o, '-vf', f'crop=1080:{1440 - top}:0:{top},blackdetect=d=0.08:pix_th=0.05', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
for b in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', e): bad.append('black from %s to %s s' % b)
lu = re.findall(r'I:\s+(-?[\d.]+) LUFS', e)
T = [sum(L[:i]) + L[i] / 2 for i in range(len(L))] + [dur - .04]
sh = Image.new('RGB', (7 * 200, (len(T) + 6) // 7 * 268), 'gray'); d = ImageDraw.Draw(sh)
for i, t in enumerate(T):
    f = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-ss', '%.3f' % t, '-i', o, '-frames:v', '1', '-vf', 'scale=198:264', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
    if f: sh.paste(Image.open(io.BytesIO(f)), (i % 7 * 200, i // 7 * 268))
    else: bad.append('no picture at %.2f s' % t)
    d.text((i % 7 * 200 + 4, i // 7 * 268 + 3), '%.2f' % t, fill='red')
s = os.path.splitext(o)[0] + '_sheet.jpg'; sh.save(s)
print('%.2f s, %sx%s, loudness %s LUFS' % (dur, v['width'], v['height'], lu[-1] if lu else '?')); print('SHEET', s)
if '--speech' in sys.argv:
    import numpy as np
    from faster_whisper import WhisperModel
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', o, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    for g in WhisperModel('base', device='cpu', compute_type='int8').transcribe(a)[0]: print('  %.1f-%.1f %s' % (g.start, g.end, g.text))
print('PROBLEMS: ' + '; '.join(bad) if bad else 'CHECKS OK (still look at the sheet)'); sys.exit(bool(bad))
