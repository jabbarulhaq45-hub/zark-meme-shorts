# The full method, A to Z

This is how the Shorts are really made. `SKILL.md` has the order of the steps; here is where to look and what to use.

## Websites and tools
| For | Where | How |
|---|---|---|
| Studying the link | YouTube (or TikTok / Instagram) in the browser | pause and step through it, never download it |
| Finding a viral Short | YouTube, the channels in `find-viral.md`; search `funny meme shorts`, `reaction meme shorts`, `bro memes`, filter Shorts | read the real view count on the page |
| Link's own pictures (crop, colours) | `https://i.ytimg.com/vi/VIDEO_ID/oar1.jpg`, `oar2.jpg`, `oar3.jpg` | public thumbnails, for `match_link.py`; not every video has them |
| The original clip | YouTube search, Google/Bing video search, the creator's own channel | search the exact spoken words in quotes, names, event, show title |
| Downloading the original | `scripts/get_source.py` (uses the free tool yt-dlp) | fetch only the part you need |
| Reaction faces | Bing Images, then Google / Yandex Images, Know Your Meme, Google Lens | `find-faces.md` |
| Sound effects | the user's own folder | `scripts/match_sound.py` |
| Words and their times | YouTube captions, faster-whisper (free, runs on the computer) | `check_short.py --speech` checks the result |
| Editing | ffmpeg through `make_short.py`, then CapCut | `capcut_project.py` |

If a website blocks you or shows a CAPTCHA, do not get around it. Wait, use another website, or ask the user for the file.

## 1. Study the link with a picture grid
Open the Short as a normal video (`https://www.youtube.com/watch?v=ID`), and run this in the page. It shows many
moments in one picture, each with its time. Then take a screenshot.

```js
var V = () => document.querySelector('video'); V().loop = true; V().muted = true; V().pause();
var SEEK = t => new Promise(r => { const v = V(); v.addEventListener('seeked', () => setTimeout(r, 80), { once: true }); v.currentTime = t; setTimeout(r, 1500); });
var GRID = async (start, step, count, cols = 9) => {
  document.getElementById('gg')?.remove(); const c = document.createElement('canvas'); c.id = 'gg';
  const v = V(), w = 140, h = Math.round(w * v.videoHeight / v.videoWidth); c.width = cols * w; c.height = Math.ceil(count / cols) * h;
  c.style.cssText = 'position:fixed;left:0;top:0;z-index:999999;background:#000;max-width:none;max-height:none;width:' + Math.floor(Math.min(innerWidth - 20, c.width, (innerHeight - 20) * c.width / c.height)) + 'px'; document.body.appendChild(c);
  const x = c.getContext('2d'); x.font = '16px Arial'; x.fillStyle = 'red';
  for (let i = 0; i < count; i++) { const t = start + i * step; if (t > v.duration) break; await SEEK(t);
    const X = i % cols * w, Y = Math.floor(i / cols) * h; x.drawImage(v, X, Y, w - 2, h - 2); x.fillText(t.toFixed(2), X + 4, Y + 14); }
  return [v.duration, v.videoWidth, v.videoHeight].join(' ');
};
await GRID(0, 0.5, 27)
```

- First `GRID(0, 0.5, 27)` for the story, then `GRID(3, 0.1, 27)` style calls around every cut and flash, and the last 2 s.
- Right side cut off in the screenshot? Use fewer columns: `GRID(0, 0.5, 27, 6)`.
- Keep `loop` on, or the page jumps to another video and all times are wrong. Check the length it returns.
- Note for each shot: start, end, subtitle, flash, zoom, face, mirrored or not.
- Look whether the frame moves to follow a person. If yes, use `crop_to` (see `recipe.md`).

## 2. Find the original
Who is it, which show, which event? Look in the comments, the description and the captions. Search the exact line.
Choose the owner's own upload in 720p or better, with no burned-in text. Check that it shows the same moment.
Find the time of the line in the captions, and fetch from about 3 s before it to 3 s after the end.

## 3. Match the timing
Find the same clear moments (a word, a hand, a cut) in the link and in the source. Speed = source seconds / link seconds.
1.0-1.15 is common, and it can change between shots. Pauses missing in the link are cut out in ours too.

## 4. Match crop and colours
`match_link.py` with 2-3 link pictures and the same moments of the source. Then look at both side by side.

## 5. Faces
Follow `find-faces.md`.

## 6. Match the sound on a face
Play the moment and compare it with the user's folder by ear if you can hear. If you cannot, run this after the snippet above.
It only measures how strong each pitch is. It does not record the sound. Change the names and times. The first time must be
where the sound STARTS, not before it (delete the first rows if a voice is still in them):

```js
var v = V();
if (!window.AN) { window.AC = new AudioContext(); const s = AC.createMediaElementSource(v); window.AN = AC.createAnalyser();
  AN.fftSize = 2048; AN.smoothingTimeConstant = 0; const g = AC.createGain(); g.gain.value = 0; s.connect(AN); AN.connect(g); g.connect(AC.destination); }
await AC.resume(); v.muted = false; v.volume = 1;
var hz = AC.sampleRate / 2048, e = [...Array(31)].map((_, i) => 80 * Math.pow(100, i / 30)), L52 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz', buf = new Float32Array(1024), res = [];
for (const [name, from, to] of [['face1', 5.98, 6.6]]) {
  v.pause(); await SEEK(from - 0.4); res.push('# ' + name); let next = from, t0 = performance.now(); v.play();
  await new Promise(done => { const id = setInterval(() => {
    if (v.currentTime >= next && v.currentTime < to) { next += 0.06; AN.getFloatFrequencyData(buf);
      res.push(e.slice(0, 30).map((_, k) => { const p = buf.slice(Math.max(1, Math.floor(e[k] / hz)), Math.ceil(e[k + 1] / hz) + 1);
        const db = 10 * Math.log10(p.reduce((a, q) => a + Math.pow(10, q / 10), 0) / p.length + 1e-12); return L52[Math.max(0, Math.min(51, Math.round((db + 105) * 0.6)))]; }).join('')); }
    if (v.currentTime >= to || performance.now() - t0 > 6000) { clearInterval(id); done(); } }, 8); });
  v.pause(); }
v.muted = true; res.join('\n')
```

Save the answer as `heard.txt`, then `python scripts/match_sound.py heard.txt`. The first run reads the whole folder and
can take a minute or two; later runs are quick.

## 7. Build, check, show
Write `edit.json`, run `make_short.py`, run `check_short.py --speech`, and look at the sheet beside the link's grid.
Fix every difference. Listen for: first word complete, last word complete, voice louder than music.
Then the CapCut project, both links, and wait for "export it".

## 8. Remember
Add the Short, its links and its faces to `my_assets/done.txt`, so nothing is made twice.
If the user corrects something, write the new rule into this skill, so the same mistake does not come back.
