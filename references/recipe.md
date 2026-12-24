# edit.json

Paths are relative to the edit.json file. Times are seconds in the source file.

| Key | Meaning |
|---|---|
| `out` | output mp4 |
| `caption` | list of top lines |
| `red_words` | caption words drawn in red |
| `emojis` | emoji characters, e.g. `["😭","🥀"]` |
| `panel_top` | height of the white box (default 436) |
| `caption_size`, `caption_top` | biggest text size (96) and top position (82); long text shrinks to fit |
| `sub_pos` | `"bottom"` or `"top"` of the video area |
| `sub_size` | subtitle size (56) |
| `music`, `music_start`, `music_vol` | override the settings file; `"music": false` for none |
| `lut` | colour file from `match_link.py`, used on every video piece; a piece can have its own `lut` |
| `flash_sounds` | `false` for flashes without whoosh and hit |
| `pieces` | the shots, in order |

## Video piece
`{"clip":"src.mp4","from":1.33,"to":2.8,"sub":"Hey mom..","vol":1.3,"flash":true}`

- `crop`: `[x,y,w,h]` area of the source to use (after mirroring). It is then cut to fill the video area.
- `crop_to`: `[x,y]` where the crop ends, so the frame follows a person who moves. Check the framing at several moments.
- `squash`: `true` stretches the crop to the area instead of cutting it (some links do this)
- `x`, `y`: which part to keep, 0 to 1 (0.5 is the centre); `zoom`: 1.0 and up; `push`: slow zoom, e.g. 0.05
- `speed`, `mirror`, `vol`
- `grade`: an ffmpeg colour filter, e.g. `"eq=contrast=1.05:saturation=1.1"`
- `flash`: white flash at the START of this piece

A new subtitle means a new piece: split the shot at that moment and keep the times continuous.

## Reaction picture
`{"image":"img/face.png","dur":0.6,"sfx":"shocked-sound-effect.mp3","sfx_vol":1.0,"flash":true,"push":0.05}`

`sfx` also works on video pieces. It can be a path, or just a file name inside the user's `sfx_folder`.
`sfx_start` skips silence at the start of the sound.
