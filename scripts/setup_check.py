"""Shows what is missing on this computer. Installs nothing."""
import shutil, importlib.util, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = 0
for t in ('ffmpeg', 'ffprobe'):
    ok = shutil.which(t); bad += not ok; print('OK     ' if ok else 'MISSING', t)
for m, p, need in (('PIL', 'Pillow', 1), ('numpy', 'numpy', 1), ('cv2', 'opencv-python', 1), ('yt_dlp', 'yt-dlp', 1), ('faster_whisper', 'faster-whisper (optional: speech check)', 0)):
    ok = importlib.util.find_spec(m); bad += bool(need and not ok); print('OK     ' if ok else 'MISSING', p)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glob
deno = shutil.which('deno') or glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\WinGet\Packages\DenoLand*\deno.exe'))
print('OK      deno' if deno else 'MISSING deno (optional, but YouTube downloads work better with it: winget install DenoLand.Deno)')
from capcut_project import find_capcut
cc = find_capcut(); print('OK      CapCut: ' + cc if cc else 'MISSING CapCut (the finished video can still be made without it)')
print('OK     ' if os.path.exists(os.path.join(ROOT, 'my_assets', 'settings.json')) else 'TODO   ', 'my_assets/settings.json')
print('READY' if not bad else 'NOT READY'); sys.exit(bool(bad))
