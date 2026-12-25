"""List every spoken word of the ORIGINAL with its time, before cutting.   python words.py src.mp4 [from to]
from / to = only this part, in seconds (faster for long videos). The times are always seconds of the whole file. English speech.
Free, runs on this computer (needs faster-whisper). Word times can be a little late: leave about 0.15 s spare at a cut."""
import subprocess, sys
import numpy as np
try: from faster_whisper import WhisperModel
except ImportError: raise SystemExit('Install it first: python -m pip install faster-whisper')
f = sys.argv[1]; a, b = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, 0)
r = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-ss', str(a)] + (['-t', str(b - a)] if b else []) + ['-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
if not r: raise SystemExit('No sound found in ' + f)
sys.stdout.reconfigure(encoding='utf-8')
for g in WhisperModel('small.en', device='cpu', compute_type='int8').transcribe(np.frombuffer(r, np.float32), word_timestamps=True)[0]:
    print(' '.join('%.2f:%s' % (a + w.start, w.word.strip()) for w in g.words))
