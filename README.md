# ZARK MEME SHORTS

An AI skill that makes meme Shorts. Give your AI the link of a Short and it remakes it from the original video:
same cuts, zooms, colours, reaction faces, sounds and subtitles, with the top joke slightly reworded.
You get a CapCut project to check, and after the export the title, description and tags.

**Works with:** [Codex (ChatGPT)](#codex-chatgpt) · [Claude Code](#claude-code) · [Antigravity (Gemini)](#antigravity-gemini) · [DeepSeek](#deepseek) · [other AI agents](#any-other-ai-agent)

## Quick start
1. Copy the link of this page.
2. Open a new chat in your AI agent and send:

   > Install this skill: https://github.com/jabbarulhaq45-hub/zark-meme-shorts

3. Answer its questions (see "What happens next"). That is all.

It must be an AI that can run commands on your computer. The normal ChatGPT, Gemini, Claude or DeepSeek chat
website cannot edit videos; it can only write the plan and the SEO.

## What you need
| Needed | Why |
|---|---|
| Windows computer with [CapCut](https://www.capcut.com) desktop | to check and export the edit. Without CapCut you still get a finished mp4 |
| [Python](https://www.python.org/downloads/) 3.9 or newer | runs the scripts |
| [Git](https://git-scm.com/downloads) | downloads the skill (or use Code > Download ZIP) |
| [ffmpeg](https://ffmpeg.org/download.html) | makes the video. On Windows: `winget install Gyan.FFmpeg` |
| A folder with your sound effects, and your background music | the AI asks for them |

The AI checks all of this and tells you what is missing. It asks before it installs anything.

## Install, one by one

### Codex (ChatGPT)
Use the Codex app, the Codex CLI or the Codex extension on your own computer, not Codex cloud.
1. Open Codex and start a new chat.
2. Send: `Install this skill: https://github.com/jabbarulhaq45-hub/zark-meme-shorts`
3. Allow it to use the internet and to run commands when it asks.
4. Later, in any new chat: type `$zark-meme-shorts`, or just send a Short's link and say "make this Short".

By hand (PowerShell):
```powershell
git clone https://github.com/jabbarulhaq45-hub/zark-meme-shorts "$HOME\.agents\skills\zark-meme-shorts"
```

### Claude Code
1. Open Claude Code (desktop app or terminal) and start a new chat.
2. Send: `Install this skill: https://github.com/jabbarulhaq45-hub/zark-meme-shorts`
3. Later, in any new chat: type `/zark-meme-shorts`, or just send a Short's link.

By hand (PowerShell):
```powershell
git clone https://github.com/jabbarulhaq45-hub/zark-meme-shorts "$HOME\.claude\skills\zark-meme-shorts"
```

### Antigravity (Gemini)
Antigravity is Google's app where Gemini can work on your computer.
1. Open Antigravity and start a new agent chat.
2. Send: `Install this skill: https://github.com/jabbarulhaq45-hub/zark-meme-shorts`
3. Allow it to run commands when it asks.
4. Later, in any new chat: send a Short's link and say "use the zark-meme-shorts skill".

By hand (PowerShell), the same folder as Codex:
```powershell
git clone https://github.com/jabbarulhaq45-hub/zark-meme-shorts "$HOME\.agents\skills\zark-meme-shorts"
```

### DeepSeek
The DeepSeek website and phone app cannot edit files. Use the DeepSeek model inside an agent program, for example Claude Code:
1. Install Claude Code and get your own API key from [DeepSeek](https://platform.deepseek.com/api_keys) (DeepSeek charges for use).
2. Connect the two with DeepSeek's own guide: [Integrate with Claude Code](https://api-docs.deepseek.com/quick_start/agent_integrations/claude_code).
   Type the key only on your own computer, never in a chat.
3. Start it and send: `Install this skill: https://github.com/jabbarulhaq45-hub/zark-meme-shorts`

By hand: the same command as for Claude Code.

### Any other AI agent
Cursor, OpenCode, Cline and others: send the same message. If the agent does not know skills, say:
`Clone https://github.com/jabbarulhaq45-hub/zark-meme-shorts, read SKILL.md and follow it.`

## What happens next
The AI asks these one at a time, only the first time on a computer:
1. **CapCut:** it checks by itself if it is installed.
2. **Sound effects:** "Which folder are your sound effects in?" Answer for example `D:\My SFX`.
3. **Background music:** "Please send me your background music, or tell me where the file is." It plays from 28 seconds
   into the song; tell it if you want another time.
4. **"Will you send me a link, or should I search for the content myself?"**

## Making a Short
| You say | It does |
|---|---|
| a Short's link | remakes that Short |
| "search yourself" | finds a viral Short in this style and makes it |
| "export it" | exports the CapCut project you checked, then gives the title, description, tags and pinned comment |

For every Short it:
1. studies the link shot by shot, and finds the original video;
2. matches the cuts, speed, crop, colours, faces, sounds and subtitles;
3. makes a separate CapCut project with the Short's name;
4. gives you both links: the Short it copied and the original video;
5. **stops and waits. Nothing is exported until you say "export it".**

For the export, the AI needs permission to use your screen. If your AI cannot control the screen, it asks you to press
Export in CapCut, and then gives you the SEO.

## Problems
- **"NOT READY" or something is MISSING:** ask the AI "install what is missing".
- **The skill is not found:** restart the AI app, or say "read SKILL.md in the zark-meme-shorts folder and follow it".
- **CapCut must be closed:** the project can only be added while CapCut is closed. Close it and say "continue".
- **The AI used the Short itself, or gave up fast:** say "update the zark-meme-shorts skill, then find the original with all the search rounds".
  The newest version refuses to edit from the Short.
- **The original video cannot be downloaded:** the AI waits and tries again, or uses another clean upload of it.
- **Get the newest version:** say "update the zark-meme-shorts skill" (it runs `git pull` in the skill's folder).

---

## For the AI that was given this link
When the user says "install this skill" with this link, do it now, in this chat:
1. Get the whole project with `git clone` (or the ZIP) into your personal skills folder:
   Claude Code (also with DeepSeek) `~/.claude/skills/zark-meme-shorts`; Codex and Antigravity `~/.agents/skills/zark-meme-shorts`;
   any other agent: its own skills folder, or a normal folder. If it is already there, run `git pull` instead.
2. Read `SKILL.md` in it and follow "When the user says install this skill". Do not wait for a restart.
3. Ask the user, one at a time: is CapCut there (check it yourself first), where is the sound effects folder,
   and what is the background music.
4. Then ask: "Will you send me a link, or should I search for the content myself?" and start working.

## Your own files stay private
Music, sound effects and emoji pictures are not in this project because they belong to other people.
Yours are set in `my_assets/settings.json` on your computer. Git ignores that folder's private files.

Get permission for the clips you use, or check that your use is allowed, and credit the creator.
