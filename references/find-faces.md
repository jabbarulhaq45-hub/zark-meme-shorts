# Find the reaction faces

Goal: the SAME picture as the link, in a clean copy. A lookalike is the last choice.
Find and download EVERY face yourself. Never ask the user to search for or send a picture, never screenshot the Short for it,
and never leave a face out because the first search failed.

## 1. See the face in the link
- A reaction face lasts only 0.3-1.2 s, mostly right after a white flash or a punchline. Pause the link in the browser
  and step every 0.1 s around each flash, and through the last 2 seconds.
- Write down: start and end time, how the picture is framed, mirrored or not, zoom, and its sound effect.
- Describe what makes it special: person or animal, expression, eyes and mouth, clothes, headphones, hat, face paint,
  colours, background. Example: "man squinting, kissy lips, black headphones, blue background".

## 2. Search (websites)
Use an image search in the browser: **Bing Images** (https://www.bing.com/images) first, then Google Images or Yandex Images.
Try 3-4 different searches at once, because one wording often misses it:
1. what is seen + `meme`: `man squinting kissy lips headphones meme`
2. the person's or meme's name, if known + the expression: `ishowspeed squinting meme`
3. the feeling + `reaction meme`: `disgusted reaction meme face`
   and what they DO: `covering ears`, `hands on head`, `looking away` (this often finds it when the look does not)
4. the same + `no text`, `template` or `hd`: `yellow face paint blue tears meme template`

Name not known? Look on **Know Your Meme** (https://knowyourmeme.com) or in the link's comments.
Still not found? Use search by image (Google Lens, Bing Visual Search) with a picture of only the face area.
Never upload the user's private pictures.

**See many results at once.** If you can run JavaScript in the page, run this on an open Bing Images page.
It shows numbered pictures from several searches together:

```js
var qs = ['FIRST SEARCH', 'SECOND SEARCH', 'THIRD SEARCH'], ids = [];
for (const q of qs) {
  const h = await (await fetch('/images/search?q=' + encodeURIComponent(q))).text();
  let k = 0;
  for (const a of new DOMParser().parseFromString(h, 'text/html').querySelectorAll('a.iusc')) {
    const id = (JSON.parse(a.getAttribute('m')).turl.match(/id=([^&]+)/) || [])[1];
    if (id && !ids.includes(id)) { ids.push(id); if (++k >= 12) break; }
  }
}
document.body.innerHTML = '<div style="display:grid;grid-template-columns:repeat(9,1fr);background:#000;color:#ff0">' +
  ids.map((id, i) => '<div>' + i + '<img src="https://tse1.mm.bing.net/th?id=' + id + '&w=300&pid=1.7" style="width:100%;height:120px;object-fit:contain"></div>').join('') + '</div>';
ids.map((id, i) => i + ' ' + id).join('\n')
```

Take a screenshot after a few seconds and pick the number that matches. If the page has changed and this
does not work, just search normally and look at the results.

## 3. Choose the right copy
Compare it side by side with the link: same person, same expression, same clothes, same background, same direction.
Then take the best copy:
- no text, watermark, logo, border or emoji on it
- sharp: at least 700 px wide if possible, because it fills a 1080 px wide area
- the whole face with chin and hair, and enough space around it for the link's framing

Text on every copy? Crop the text away if the face stays whole. If not, search again for a clean copy.
Do not paint over a face or change the person's face with AI.

## 4. Save and prepare
- Save it as `img/face1.png`, `img/face2.png` in the work folder. From the Bing list above:
  `curl -L -o img/face1.jpg "https://tse1.mm.bing.net/th?id=ID&w=1400&pid=1.7"`. If it is small, open the result's own page
  and save the larger picture.
- Open the saved file and look at it. It must be a real picture, not an error page, and it must be the right one.
- Crop it to the same framing as the link. The video area is always 1080 x 924.
- Only a small or darker copy exists? Make it cleaner and as bright as in the link. Do not change the face itself.
- Add it to `edit.json` with the link's length, flash, push and sound (see `recipe.md`).
- After rendering, compare that moment with the link again.

## 5. If the exact face cannot be found
Spend about 5 minutes. Then use the closest one: same feeling first, then the same kind of person and framing.
**Tell the user** which face is not exact.

## 6. If the link has no faces
Add 3-4 only where the joke needs them: after the punchline, after a shocking line, at the end. Match the feeling
(shock, disbelief, laughing, disgust, crying). Check `my_assets/done.txt` first and do not repeat a face used before.
Use known public meme pictures, not photos of private people. No cartoons.

## 7. The sound on the face
Listen to the link's sound at that moment (boom, vine boom, gasp, scream, sad music), then pick the closest file in the
user's sound effects folder, and compare its length and punch. If the link has only music there, add nothing.
Tell the user when the sound is the closest one and not the exact one.
