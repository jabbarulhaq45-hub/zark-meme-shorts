---
name: zark-meme-shorts
description: Remake a meme Short from a link in the ZARK MEME SHORTS editing style - white caption box, emojis, 3:4 video, subtitles, white flashes with whoosh and hit, reaction faces, music, then SEO. Use when the user says "install this skill", shares a Shorts/TikTok/Reels link to remake, or asks to find a viral video and make a meme Short.
---

# ZARK MEME SHORTS

Works with any AI agent that can run commands on a computer (Python + ffmpeg) and open web pages.
All paths below are relative to the folder this file is in.

## When the user says "install this skill"
1. Get the whole folder, not only this file (`git clone <repo link>`, or download the ZIP).
   Put it where this AI keeps its skills (Claude Code: `~/.claude/skills/zark-meme-shorts`; Codex and Antigravity:
   `~/.agents/skills/zark-meme-shorts`), otherwise any folder. Already there: `git pull`, and keep `my_assets`.
2. Run `python scripts/setup_check.py`. It checks CapCut, ffmpeg and Python tools. Tell the user what is missing
   and ask before installing anything.
3. Do the setup below, one question at a time, in this order. Skip a question that `my_assets/settings.json` already
   answers and whose file or folder still exists.
   1. **CapCut:** say if it was found. If not, ask: "CapCut is not installed. Do you want to install it, or should I
      give you only the finished video?"
   2. **Sound effects:** ask "Which folder are your sound effects in?" Check that the folder exists. Find a whoosh and a
      hit in it and confirm those two with the user. No folder: use the simple built-in sounds.
   3. **Background music:** ask "Please send me your background music, or tell me where the file is." It plays from
      **28 seconds** into the song (`music_start: 28`) unless the user wants another time.
   4. Save the answers in `my_assets/settings.json` (copy `my_assets/settings.example.json`), so they are asked only once.
4. Then ask exactly: **"Will you send me a link, or should I search for the content myself?"**
   Link: remake it. "Search yourself": find one. Do not stop after installing; go straight through these questions.

## Two ways to work, every time
- **The user sends a link:** remake that Short.
- **The user says "search yourself"** (or "find a viral one", in any language): find one with `references/find-viral.md`,
  then remake it the same way. Do not ask for a link.

If you cannot run commands (chat only), say so. You can still write the edit plan, captions and SEO, but not
the video file. Never pretend that a video was made.

## Main rule
A link means: remake it the same way. Same clip, shots, order, timing, speed, zooms, flashes, reaction pictures,
sound-effect moments, colour grading, subtitle words and ending. Find the SAME reaction pictures, not lookalikes. How: `references/find-faces.md`.
Before showing it, compare your video with the link shot by shot. Anything different, except the two things below, is a mistake. **Every time, edit from the ORIGINAL source video, never from the Short itself.**
You do all the work yourself: searching, downloading the original, downloading the faces, editing. Never send the user a link to download.
If the user says "you download", it means the original, never the Short.
**The one exception is the top box:** it is never copied. It has our fixed white size, our font, all black text and our emojis.
Only two things change:
- **Top joke:** reword it slightly. Same meaning, all black text, our OWN emojis (never the link's). The white box is always the same size: never copy the link's.
- **Subtitles:** put them in the opposite place (link top -> ours bottom, link bottom -> ours top).

## Steps
1. **Read `references/full-method.md` first:** the whole method A to Z, with every website and tool.
   **Then study the link** in a browser. Follow `references/study-the-link.md`. Write down every shot with its times.
2. **Find the original** clean video with `references/find-original.md`. Read it completely and do ALL its search rounds (about
   15-20 minutes) before you say it cannot be found. `python scripts/find_source.py --link LINK "search 1" "search 2" ...` searches many ways at once.
   No original: stop and tell the user what you tried. Never use the Short instead.
3. **Download it yourself:** `python scripts/get_source.py ORIGINAL_URL WORK_FOLDER src --link LINK [--section 1:20-2:05]`. Only this script
   downloads videos; it refuses the Short itself. Then find and download every reaction face yourself (`references/find-faces.md`).
   Then get every shot's time, speed and crop with `scripts/match_shots.py` (`references/full-method.md`, part 3).
4. **Copy the crop and colour grading:** `python scripts/match_link.py src.mp4 look.cube TIME=link1.jpg TIME=link2.jpg`.
   It prints the exact crop and makes the colour file. If scenes have different colours, make one file per scene.
   Then **write the recipe** `edit.json`. Copy `examples/edit.example.json`; every option is in `references/recipe.md`.
5. **Render:** `python scripts/make_short.py edit.json`
6. **Check:** `python scripts/check_short.py edit.json`. Open the sheet picture it makes and look at every frame.
   Compare the colours, every shot and the last 2 seconds with the link. Fix problems before showing the user.
7. **Put it in CapCut** if it is installed: `python scripts/capcut_project.py edit.json "Name Short"`.
   Every video gets its OWN new project, named after the video, with the full edit inside. CapCut must be
   closed; ask the user to close it, never force it. Then open CapCut on the new project if you can control the screen,
   otherwise tell the user its name.
8. **Show the user and stop.** Say what changed in the top joke and where the subtitles are. **Every time, before any
   export, give both links in the chat:** the Short you copied, and the original video you edited from. The user checks the CapCut project themselves. **Never export before the user says "export it".**
9. **When the user says "export it":** ask for screen access again (CapCut), open the project, click Export, and save it to the
   Desktop with the Short's name. Always export from CapCut, because the user may have changed something there. Then check the
   exported file: size, length, sound and ending. Give the screen back afterwards.
   Only if you cannot control the screen: ask the user to click Export. No CapCut: copy the mp4 from step 5 to the Desktop.
10. **Straight after the export, give the SEO** as in `references/seo.md`, each part with its own copy button.
    Then add the Short to `my_assets/done.txt`.

## Style and limits
- The look, sounds and levels are in `references/style.md`. Read it before the first edit.
- Speak simple English, short messages, and work fast.
- No swearing in captions. No character names in captions. No cartoons unless the link uses them.
- No swearing or slurs in the voice either, also when the link's subtitle hides them with another word. Run `scripts/words.py` on the
  finished Short, read every word, and mute a bad one: split the piece around it and give that small part `"vol": 0`.
- Every sentence must finish. Never cut the last word or the last reaction.
- Do not use browser cookies, logins, downloader websites or tricks to get around a site's block or CAPTCHA.
  If a site blocks the download, wait, or use another clean upload of the same original.
- Always credit the original clip's creator in the description.
- Never delete the user's files without asking.
