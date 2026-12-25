# Find the ORIGINAL video, A to Z

The link is only the example. The video you edit is the clean original: no joke box, no subtitles, no watermark, no added music.
Finding it is YOUR job, and so is downloading it. Work like a detective: every small thing you see or hear is a clue.

**Never:**
- use the Short itself, a repost of it, or a cropped or blurred copy of it
- ask the user to search, or send the user a link and ask them to download it
- stop after one or two searches. One search is not a search. Do all the rounds below.

"You download", "you find it" or "do it yourself" from the user means: find and download the ORIGINAL. It never means download the Short.

## Step 1. Collect clues (before any search)
Go through the link with the picture grid (`full-method.md`, part 1) and write a clue list:

| Clue | Where to look | Real example |
|---|---|---|
| Exact spoken words | captions, or listen. Write 3-4 full lines, most of all the strange ones | "anti spider monkey gambit" found a chess skit |
| Writing in the picture | shirts, signs, logos, name tags, number plates, screens | shirt "Red River Ford" -> TikTok @redriverford |
| Half-hidden name | corners, under the new subtitles, first and last frame | a cut-off "@..." of the creator |
| People | famous? uniform? accent? same actors in other skits? | Australian accent + father and son skits -> CrackerMilk |
| Kind of video | film, series, advert, talk show, live stream, prank, skit, home video | clean filming + product at the end = advert |
| Place and time | country, sport, event, season, stage | awards stage -> "ESPYS monologue" |
| Comments, description, sound name | open the comments, sort by top, search for "name", "movie", "original", "source", "sauce" | viewers often write the answer |

Remember: the Short may be mirrored (writing is backwards), sped up, cropped, or in another order.

## Step 2. Guess what it is, then search where that kind lives
| Looks like | Where the original usually is |
|---|---|
| Film or series scene | YouTube: `<title> <what happens> scene`; official channels, Movieclips. Search the quote to get the title first |
| Advert | YouTube: `<brand> commercial <what happens> <year>`; also the director's or agency's channel |
| Live stream | the streamer's full stream on YouTube. Search its captions for the line, then take only that part |
| Talk show, awards, sport | the show's or channel's own YouTube upload |
| Skit | the creator's TikTok, then their YouTube Shorts and Instagram |
| Home video or fail | the family's or person's own account; ViralHog, Storyful, Jukin/FailArmy uploads |
| Made by AI (too smooth, odd hands, nonsense writing on signs) | small AI-video accounts on TikTok, Instagram, YouTube Shorts. Search what happens + `ai video`, then search by picture |

## Step 3. Search in rounds. Send 4-6 different searches at once
Change the wording every time. The same words again give the same wrong results.

**Round A, the words.** On Bing or Google: `"exact line"`, `"exact line" tiktok`, `"strange words" skit original`, `"line one" "line two"`.
**Round B, what happens.** Describe it like a stranger would title it: `mailman dances across lawn`, `guy in hospital baby walks by`.
Then with the kind: `skit`, `commercial`, `prank`, `scene`, `full episode`, `original`.
**Round C, YouTube, many at once:**
`python scripts/find_source.py --link LINK "search 1" "search 2" "search 3" "search 4"`
It lists every result with channel, length and views, and makes `found.jpg`: the link's own pictures in the top row, the
results below, numbered. It searches long videos and Shorts. OPEN that picture and look for the same people, clothes and room.
**Round D, video search.** `https://www.bing.com/videos/search?q=...` with rounds A and B. It also finds TikTok, Instagram and Facebook.
**Round E, search by picture.** Take the link's public picture (`https://i.ytimg.com/vi/VIDEO_ID/oar2.jpg`, also `oar1`, `oar3`) and
FIRST cut out only the scene: no joke box, no subtitles, and mirror it back if writing is backwards. With the joke text in it, the
search only finds other jokes. Upload the cut picture on Bing Images (camera icon), Google Lens or Yandex. Quick try without cutting:
`https://www.bing.com/images/search?view=detailv2&iss=sbi&form=SBIIRP&sbisrc=UrlPaste&q=imgurl:https%3A%2F%2Fi.ytimg.com%2Fvi%2FVIDEO_ID%2Foar2.jpg`
**Round F, follow the person.** A creator's name found anywhere? Search `<name> <what happens>`, open their own channel or profile
and look at the thumbnails. A repost often names the creator in its title, tags or comments.
**Round G, other reposts.** Search the link's own title and the top joke. Other channels often have the same clip with a wider
picture, a credit, or a description with more words from it. Use the repost for clues only, never as the source.
**Round H, the series.** Many creators make the same kind of video again and again. Take a line they would always say
(`"you just won $10,000"`) and search it. Same person in another video = you have the creator; the clip is on that channel.
Real example: a store skit was not found by its story, but `you just won $10,000` showed the creator's channel, and there it was.

After each round read the results, add new clues (names, title, year), and search again with them.
Write down every search you did. Spend about 15-20 minutes before you say it is not there.

## Every website: how to search it, open it and get the video from it
`yt-dlp` here means `python -m yt_dlp`. All of this works without logging in.

**TikTok**
- Its own search needs a login. So search it from outside: Bing or DuckDuckGo (`https://html.duckduckgo.com/html/?q=...`) with
  `site:tiktok.com "exact line"`, Bing video search, and TikTok's open topic pages `https://www.tiktok.com/discover/words-with-dashes`.
- All videos of one creator: `yt-dlp --flat-playlist -I 1:300 --print "%(id)s | %(duration)s | %(view_count)s | %(title).90s" https://www.tiktok.com/@NAME`
- What one video is: `yt-dlp --skip-download --print "%(uploader)s | %(width)sx%(height)s | %(duration)s | %(description).200s" URL`,
  or `https://www.tiktok.com/oembed?url=URL` for title, creator and a picture.
- Get it: give `https://www.tiktok.com/@NAME/video/NUMBER` to `get_source.py`. It comes without the moving TikTok logo.
- A video does not open? Try once more after a minute, then look for the same video on the creator's YouTube Shorts, Instagram or Facebook.

**YouTube**
- `find_source.py` searches normal videos and Shorts. In the browser: `https://www.youtube.com/results?search_query=...`
- All Shorts of one creator: `yt-dlp --flat-playlist -I 1:300 --print "%(id)s | %(view_count)s | %(title).90s" https://www.youtube.com/@NAME/shorts` (also `/videos`, `/streams`)
- Find a line inside a long video: `yt-dlp --skip-download --write-auto-subs --sub-langs en --sub-format json3 -o cap URL`, then search the
  words in the file; it has the time of each one. Fetch only that part with `--section`.

**Instagram**
- Search from outside: `site:instagram.com/reel "exact line"`, `site:instagram.com NAME words`. The page `https://www.instagram.com/popular/words-with-dashes/` sometimes opens too.
- Get it: `https://www.instagram.com/reel/CODE/` to `get_source.py`. A login page appears? Use the creator's TikTok, Facebook or YouTube copy.

**Facebook**
- `site:facebook.com NAME words`. Many creators put the same video there. Get it with the `/videos/` or `/reel/` address.

**X (Twitter), Reddit, Dailymotion, Vimeo**
- `site:x.com`, `site:reddit.com`, `site:dailymotion.com OR site:vimeo.com` + the words. On Reddit read the comments: people name the source.

**Old adverts and TV:** the Internet Archive (`https://archive.org/search?query=...`), the brand's or director's channel, the TV channel's own website.
**Viral home videos:** ViralHog, Storyful, Jukin on YouTube; the title there often says who filmed it.
**Film and series:** search the quote to get the title, then the official channel or Movieclips on YouTube.
**Faces, pictures, GIFs:** `find-faces.md` (Bing Images, Know Your Meme, Tenor, Giphy).

**When one website does not work, change the website, not the rules.** The same original is nearly always on 2-3 sites.
Do not use downloader websites ("save tik", "y2" and similar): they make the video worse, add ads or viruses, and often put a logo on it.

## Step 4. Prove that it is the right one
Do not trust a title. Open the video and check all of these:
1. Same people, same clothes, same place.
2. The same line or movement, at a time you can write down.
3. It has everything the link uses, from its first shot to its LAST shot.
4. Clean: no joke box, no burned subtitles, no meme watermark. A small corner logo is fine if the crop hides it.
5. The best copy: the owner's upload, 1080p if there is one, 720p is fine. An old clip may only exist smaller.

The creator put their own title or subtitles on it? Look for another upload of theirs without it, or crop it away
as long as nothing important is lost.

## Step 5. Download it yourself
`python scripts/get_source.py ORIGINAL_URL WORK_FOLDER src --link LINK_OF_THE_SHORT [--section 1:20-2:05]`

- Works for YouTube, TikTok, Instagram, Facebook, X and many other sites. Long video: take only the part you need (`--section`).
- **Only this script downloads videos.** Do not write your own downloader. It refuses the Short itself.
- "Sign in to confirm you're not a bot": the script waits and tries again by itself. Meanwhile look for the same original on
  the creator's other accounts (TikTok, Facebook, their site). Do not get around the block, use cookies, or use downloader websites.
- One upload fails? Take the next clean upload of the same original.
- Then open 3-4 pictures of the downloaded file and look: right moment, no text box, sharp.

Write both links into `edit.json` (`"link"` and `"source"`). `make_short.py` stops without them, and it stops when the
video is the Short.

## Step 6. Really not found
Only after ALL rounds. Tell the user in 2-3 short lines: what the clip is, which searches you did, the best clue.
Then offer to make a different Short, and offer to use the original if the user happens to have it. **Stop there. Do not make the video from the Short.**
