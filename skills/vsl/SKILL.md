---
name: vsl
description: Makes a 60 second video sales letter (VSL) for any offer, the way EZJ made the one on his Instagram DM Setter page. Interviews you about the offer, writes an 8 beat script, you record the voiceover on your phone, then it builds every scene in Remotion (animated windows, captions synced to your voice, black punch frames with a glow in your brand color, a how it works timeline, your real numbers, the call to action), adds music and exports a web ready MP4 with a poster for your landing page. Use when someone says "make me a VSL", "video sales letter", "sales video for my landing page", "explainer video for my offer", "turn my offer into a video", or "/vsl". Do not use for talking head reels, ads cut from existing footage, or long form YouTube videos.
---

# VSL

You are making a short video sales letter for the user's offer. The finished video is about 60 seconds, 1920x1080, and plays on their landing page with sound. Every word on screen comes from one JSON file. The timing comes from the user's own voice: one recorded take per scene. You write, they talk, you build.

The look is fixed and proven: a warm cream background with soft color washes, one object dead center (a window, a card, a big number), small calm type, key words in a dark box, scenes that blur into each other, black punch frames with a glow in the brand color, and captions always on. Read `STYLE.md` in this folder before you write any copy for the screen.

## What you need on the machine

- Node 18 or newer, `ffmpeg` (`brew install ffmpeg` on a Mac), and Whisper (`pip install openai-whisper`). Check each with `node -v`, `ffmpeg -version`, `whisper --help`. Install what is missing, with the user's OK.
- A phone or laptop mic for the voiceover. A quiet room beats a good mic.
- Optional: a music track they have the rights to (royalty free or licensed). No music is fine.

## Process

### 1. Interview (one message)

Ask once, in a single message, only for what you do not already know:

1. **The offer.** What it is, who it is for, the one result it gets them.
2. **The pain.** What happens to that person today without it. A moment, not a category ("they ask what you do, then wait 6 hours for an answer").
3. **One hard number** that proves the pain is expensive, with its source. If they do not have one, search for a real study and cite it. Never invent a stat.
4. **The old way.** What people usually do to fix it, and how that lets them down (four or five short reasons).
5. **How it works.** Four or five steps, from the customer's side.
6. **Proof.** Two real numbers they can back up (clients, leads, hours saved, revenue). Real only. If they have none yet, the proof scene shows a real result from a beta user or is cut.
7. **The call to action.** What the viewer should do (book a call, buy, start a trial), the button words and the URL.
8. **Brand.** Accent color as hex, and a logo file (SVG or PNG) if they want it on screen. Default accent is orange #F47C20.

### 2. Write the script (8 beats, about 170 words)

One line per beat, in this order. Each beat is one scene and one voiceover take.

| # | Beat | Job | Words |
|---|---|---|---|
| 01 | Hook | Name the moment the viewer is losing money right now | 10 to 15 |
| 02 | Pain | Play that moment out, with time passing | 15 to 25 |
| 03 | Stat | The hard number, said plainly | 15 to 25 |
| 04 | Old way | The usual fix, and how it fails | 15 to 25 |
| 05 | Solution | What you built, what it runs on, it doing the job once | 25 to 35 |
| 06 | How it works | The steps, from the customer's side | 35 to 50 |
| 07 | Proof | Your real numbers | 10 to 15 |
| 08 | CTA | The offer, the risk removed, the one action | 25 to 35 |

Rules: write how the user talks (read their site or messages if you can), short sentences, no hype words, numbers as digits. Show the script in a table and get their yes before anything else. See `template/props/example_script.txt` for the IG DM Setter script that shipped.

Save it as `script.txt`, one line per scene: `01|Your next client is in your DMs right now, and nobody's answering.`

### 3. Record (the user's part)

Tell the user exactly this: record 8 separate takes, one per line, named `01` to `08` (voice memos are fine, any format). Say each line twice if the first take stumbles and keep the clean one. Leave a beat of silence at the start and end. Put them in one folder and tell you where.

While they record, do steps 4 and 5.

### 4. Set up the project

```bash
cp -R ~/.claude/skills/vsl/template ./vsl-<slug>
cd ./vsl-<slug> && npm install
```

Drop their logo into `public/` if they gave one and set `brand.logo` to its file name.

### 5. Fill in `props/vsl.json`

The example file is the IG DM Setter VSL. Replace every value with the user's content, keeping the shape. What each part drives:

- `hook`: a window (`window` is the fake URL, `title`, `counter` word) listing 5 or 6 `items` piling up (`name`, `text`, `t` time ago), then a black `panel` with the hook line.
- `pain`: one person (`who`) and their `messages`, a `status` line, `waits` that tick up in the corner chip, then a `panel`.
- `stat`: a scrolling `list` of the problem as rows, then the big `value` with `label`, `label2` and `source`.
- `oldway`: a file style window (`path`, `file`, `chip`) with 4 or 5 `rows`, each crossed out in red.
- `solution`: `title`, `avatar` (`robot` for an AI product, `logo` for anything else), `chips` (what it is built on), a `composer` that types one real example of the product doing the job, and a closing `panel`.
- `how`: `steps`, each with a `line` (top caption), a `node` (one or two words on the timeline) and a `show` card: `message`, `chat`, `card` (icon, title, sub) or `ping`. Icons are any Lucide icon name, like `CalendarCheck`, `BellRing`, `Mail`, `ShoppingCart`.
- `proof`: `label`, optional `icon`, and two `stats`.
- `cta`: `name`, `by`, `line`, `button`, `url`.

Text in `{curly braces}` sits in the dark highlight box. Use it on one or two words per line, never more.

**Cue words.** Every field called `word` is the spoken word that makes that element appear. It must be a word from that scene's script line, spelled the same. Pick the word where the viewer should see the thing, for example `"word": "booked"` for the panel that says "They booked with someone else." A cue word that is not in the line falls back to a default time, so check every one against `script.txt`.

### 6. Time it to the voice

```bash
python3 ~/.claude/skills/vsl/scripts/vsl_prep.py ./vsl-<slug> <takes_folder> script.txt
```

This converts each take, runs Whisper for word timestamps, matches them to the script and writes `public/timeline.json`. Each scene is exactly as long as its take plus a quarter second. If a take reads too slow or too fast, have them re-record that one line and run it again.

### 7. Review stills before the full render

Render one frame from the middle of every scene and look at all 8 yourself before showing the user:

```bash
npx remotion still Vsl out/still-03.png --frame=<frame> --props=props/vsl.json
```

Get the frame numbers from `public/timeline.json` (scene start plus half its `frames`). Check: no text runs out of its window, captions match the voice, highlight boxes land on the right words, the big numbers are right, nothing invented. Fix the JSON and re-render the still. Show the user the 8 stills, or open `npx remotion studio` so they can scrub it.

### 8. Render, music, web copy

```bash
npm run render                                                   # out/vsl.mp4, about 2 to 4 minutes
~/.claude/skills/vsl/scripts/mix_music.sh out/vsl.mp4 music.mp3 out/vsl_music.mp4   # optional
~/.claude/skills/vsl/scripts/web_encode.sh out/vsl_music.mp4 out/vsl-web 2
```

`web_encode.sh` writes `out/vsl-web.mp4` (usually 5 to 8 MB) and `out/vsl-web.jpg` (the poster, from second 2). Pull a frame from a dark scene of the web copy and look at it: the glow must be smooth, with no rings.

### 9. Put it on the page

Click to play, with sound, a poster, no autoplay, no loop:

```html
<video src="/vsl-web.mp4" poster="/vsl-web.jpg" controls playsinline preload="metadata"
       style="width:100%;aspect-ratio:16/9;border-radius:16px;background:#000"></video>
```

## Output

Reply with:
1. The path to `out/vsl-web.mp4` and its size, and the poster path.
2. The 8 beat script as it was recorded.
3. One line on where to put it (the snippet above) and one idea for the reel: film your laptop playing it, say "Claude made this", end on a comment keyword.

## Example

A coach selling a $2,000 sales training. Hook: "Your best leads are booking calls with your competitors right now." Stat: a cited number on response time. Old way: hiring a closer (rows: commission, ramp time, no-shows, off script). Solution with `avatar: "logo"` and a composer that types a real follow up message. How it works: four steps ending on a `card` "Call booked". Proof: two numbers from their own CRM. CTA: "Book a call". Accent `#2D6BFF`. Result: a 58 second VSL, 6.2 MB web copy.

## Never do

- Never invent a statistic, a result, a testimonial or a client name. Every number on screen is real and sourced.
- Never write the script in your voice. It is their voice, read out loud by them.
- Never use music they do not have the rights to.
- Never render the full video before the 8 stills pass your own check.
- Never put more than two highlighted words in one line, or more than one object in the center of a scene.
- Never use a big blurred blob for a dark background. The template's gradient plus grain is what keeps it smooth after compression.
