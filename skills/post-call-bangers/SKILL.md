---
name: post-call-bangers
description: Turns a sales call recording into one or two vertical short-form reels ("bangers") ready to post. Finds the moments that land with zero context, opens on a line that hooks a cold viewer, stacks your face on top and the other person below, adds a context header, tags and Instagram style caption pills, and blurs the client's face and name by default. Use when you say "/post-call-bangers", "cut bangers from my last call", "clip my sales call", "find the best moment in this call", "turn this call into a reel", or "make reels from my calls". Do not use for footage you filmed on your phone (that is a normal edit), for writing a script from scratch, or for team meetings and family calls.
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, AskUserQuestion
---

# Post-Call Bangers

A sales call in, at most two vertical reels out. The best moments in your business happen live on calls, and nobody sees them. This skill finds them, cuts them in one proven format and protects the person on the other side of the call.

Everything runs on your computer. Nothing is uploaded and nothing is ever posted for you.

## The format (do not drift from it)

1. **One or two bangers per call, never more.** Score every candidate out of 10 and keep only 8 and up. Zero is a fine answer on a flat call. Say so and make nothing.
2. **It lands cold.** The first sentence works as the first thing a stranger hears. Ranked best first: a hard question, a flat contrarian claim, a real number, a named pain, a genuine reaction.
3. **No setup at the front.** Never open on "so", "and", "basically", "I think", "yeah", "like", or a pronoun with no antecedent. Never replay a later line at the start as a cold open, it reads like a glitch. Open on the real start of the moment.
4. **Context for a cold viewer.** A header sits at the top for the whole reel: a kicker (what call this is, from your side, 3 to 8 words, like "Sales call with a med spa owner") and a headline (the problem or question, 4 to 10 words, like "Why their ads stopped working"). A tag on each face says who they are by role, never by name.
5. **Both people on screen.** You on top, the other person below. Their reaction is often the payoff.
6. **Short captions.** White text on black pills, at most 5 words and 2 seconds a line, never across a sentence end, the spoken word in your accent color.
7. **2 to 4 stickers**, each one useful: they narrate what is happening ("This is the real problem"). Reaction stickers ("Wait for their reaction") only when the other person actually reacts inside the cut.
8. **Ends on the payoff.** No loop trick.
9. **Length:** 20 to 60 seconds.

Layout, 1080x1920: header band 0 to 260, your tile 260 to 1090, their tile 1090 to 1920. The headline can run onto your tile's headroom.

## Privacy (on by default, every reel)

The other person did not sign up to be on your feed.

- Their whole tile is blurred hard (`"blur": true`). You can still see they are there and reacting, you cannot tell who they are.
- Never put their name, initials, handle, company, email, phone or prices they shared in the header, tags, captions, stickers or file names. On screen they are "they".
- Never let a video call's name label into either crop.
- A screen share never goes in a reel unless you have read every line on it and nothing private is legible.
- If the moment's own words say their name, their company or a private number, pick a different window or cut those words out.
- Turn the blur off for one reel only when the user says the person gave written permission. Ask: "did they say yes in writing?" A verbal maybe is a no.

## First run setup

Do this once, then save the answers so later runs go straight to the work.

1. Check the tools. Run `ffmpeg -version`, `python3 -c "import PIL"` and `whisper --help`. For anything missing, tell the user what it is for and ask before installing:
   - ffmpeg cuts and renders the video (`brew install ffmpeg` on Mac, `winget install ffmpeg` on Windows).
   - Pillow draws the captions and header (`python3 -m pip install pillow`).
   - Whisper transcribes with word timestamps, free and local (`python3 -m pip install openai-whisper`).
2. Ask, with AskUserQuestion where it fits:
   - Where are your calls recorded? Fathom, Zoom, Google Meet, or a folder of video files.
   - What should your tag say? A first name plus what you do, like "Alex, runs a marketing agency".
   - Your accent color for the spoken word (a hex code, default `#F47B20`).
   - Where should finished reels go? Default `~/Movies/Post-Call Bangers`.
3. Save the answers to `config.json` in this skill's folder: `{"source": "...", "top_tag": "...", "accent": "...", "out_dir": "..."}`. Never save an API key there. If the user wants a recorder's API, the key goes in an environment variable they set themselves.

## Process

### 1. Get the recording

You need the video file with both cameras visible (gallery or speaker view, not a shared screen the whole time). Ask the user which call, then:
- **Fathom:** download the video from the call page (the download button), or use their own Fathom API key if they already set one up.
- **Zoom:** a cloud or local recording, gallery view if they recorded one.
- **Google Meet:** the recording in their Google Drive "Meet Recordings" folder.
- **A file:** use it as it is.

If a transcript is not included, run Whisper on the whole call first (`whisper call.mp4 --model small.en --output_format json --output_dir work`). For a long call this takes a while, say so.

### 2. Pick the bangers

Read the full transcript. List every candidate with a score, then keep at most 2 at 8 or above. For each keeper write down:
- `start` and `end` in source seconds, with `start` right before a line that lands cold
- `opening_line`, the first sentence, checked against the rules in The format
- `payoff`, the line it ends on
- `kicker`, `headline` and `bottom_tag` (role and business, never a name)
- 2 to 4 sticker ideas, each tied to a phrase that is actually said

Show the user the picks and the opening lines before rendering. Skip a moment that leaks private details (see Privacy).

### 3. Word timestamps for the window

```bash
ffmpeg -y -ss <start-2> -to <end+2> -i call.mp4 -vn -ac 1 -ar 16000 work/window.wav
whisper work/window.wav --model small.en --word_timestamps True --output_format json --output_dir work
```

`words_offset` in the spec is `<start-2>`. Read the words and move `start` to the gap just before the real first word, dropping any leading filler. Never end a segment inside the next speaker's first syllable.

### 4. Find the crops

Pull a frame at the start, middle and end of the window and look at them:

```bash
for t in <start> <mid> <end>; do ffmpeg -y -loglevel error -ss $t -i call.mp4 -frames:v 1 work/frame_$t.png; done
ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 call.mp4
```

Read each frame and give each tile a crop box `w:h:x:y` in source pixels:
- `top` is the user's camera, `bottom` is the other person's.
- Head and shoulders, the face a little above center, close to the 1080:830 shape (about 1.3 wide for every 1 tall).
- Stay inside the tile: no gutter, no neighbouring tile, no name label, no notetaker bot tile.
- The layout must hold for the whole window. If tiles move (someone starts sharing, the grid reshuffles), split the moment into segments that each keep one layout, or pick another moment.

### 5. Write the spec and render

```json
{
  "source": "call.mp4",
  "segments": [[1990.0, 2019.9]],
  "top": {"crop": "396:296:23:272"},
  "bottom": {"crop": "396:296:444:212", "blur": true},
  "words": "work/window.json",
  "words_offset": 1988.0,
  "context": {
    "kicker": "Sales call with a med spa owner",
    "headline": "Why their ads stopped working",
    "top_tag": "Alex, runs a marketing agency",
    "bottom_tag": "Med spa owner"
  },
  "stickers": [
    {"text": "This is the real problem", "start": 4.0, "end": 7.0, "zone": "top"},
    {"text": "Wait for their reaction", "start": 18.5, "end": 21.5, "zone": "bottom"}
  ],
  "accent": "#F47B20"
}
```

Sticker times are on the reel clock (0 is the first frame). Find them from the word timestamps: the reel second where the phrase is said. Hold each about 3 seconds, never under 1. Keep sticker text plain, no emoji (the renderer draws text only).

```bash
python3 <this skill folder>/scripts/render_reel.py work/<slug>.json "<out_dir>/<slug>.mp4"
```

### 6. Check every reel before calling it done

```bash
ffmpeg -i reel.mp4 -vf blackdetect=d=0.02:pix_th=0.10 -an -f null - 2>&1 | grep -c black_start
ffmpeg -i reel.mp4 -vf "crop=1080:830:0:260,freezedetect=n=0.003:d=1.5" -an -f null - 2>&1 | grep -c freeze_start
```

Both should print 0. Then pull 5 frames spread across the reel and look at each one yourself:
- The header and both tags are up from the first frame.
- Both faces are whole, no head or chin sliced off when someone leans in.
- Captions never cover a face. The first caption word is not a filler.
- The other person is blurred in every frame and nothing private is readable anywhere.
- No bot tile, wrong person or name label.

Fix and render again until every check passes.

### 7. Deliver

Save each reel to `out_dir` named for the moment (`why-their-ads-stopped.mp4`). Next to it write `<name>.txt` with a short post caption draft in the user's voice and the line they need for consent if the blur is off. Never post, upload or send anything.

## Output format

```
POST-CALL BANGERS: <call>, <date>
1. <slug> (<n>s, score <n>/10)
   opens on: "<opening line>"
   header: <kicker> | <headline>
   ends on: "<payoff>"
   client blur: ON
DROPPED: <moment>: <reason>
CHECKS: black 0, freeze 0, frames read, nothing private visible
SAVED: <out_dir>
```

## Example

The user says "cut bangers from my last call". It was a 40 minute sales call with a med spa owner on Zoom.

The skill reads the transcript and finds six candidates. Two clear 8: the owner admitting "we spent eleven grand on ads last quarter and I can't tell you where one client came from", and the user's flat answer "your ads aren't broken, nobody calls the leads back". Four drop: two open on setup, one is a third idea, one says the clinic's name out loud.

Reel 1 opens on "Your ads aren't broken", with the header "Sales call with a med spa owner" over "Why their ads stopped working", a "Wait for their reaction" sticker where the owner laughs, and the owner blurred for the whole 34 seconds. Both reels pass the checks and land in `~/Movies/Post-Call Bangers` with caption drafts.

## Never do

- Never cut more than 2 reels from one call, or a moment under 8/10.
- Never show the other person unblurred without their written yes, confirmed by the user.
- Never put their name, company, handle, email, phone or private numbers anywhere in the reel or its file name.
- Never put a screen share in a reel without reading every line on it.
- Never open on setup or filler, and never replay a later line as a cold open.
- Never reword what someone said in a caption or sticker. Fix mishearings only.
- Never show a number in a sticker that nobody said.
- Never post, upload or send a reel. The user reviews and posts.
- Never clip team meetings, family calls or any call the user has not chosen.
- Never save an API key or password in this skill's folder.
