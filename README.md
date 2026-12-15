# EZJ Automations

Free Claude Code skills, n8n templates and prompts from [EZJ Online](https://www.ezjonline.com). The same ones I use to run my own business.

**Every resource has a page with a one-click install prompt: [ezjonline.com/resources](https://www.ezjonline.com/resources)**

## Skills

| Skill | What it does | Page |
|---|---|---|
| [`google-ads`](skills/google-ads) | Audits your Google Ads live, finds the wasted spend, and makes the fixes after your yes | [Install](https://www.ezjonline.com/resources/google-ads-skill) |
| [`callback`](skills/callback) | Turns your Fathom sales calls into vertical reels: cold open, captions, reaction stickers, loop | [Install](https://www.ezjonline.com/resources/callback-skill) |
| [`dashboard`](skills/dashboard) | Builds a data dashboard that looks like a designer made it, in one HTML file | [Install](https://www.ezjonline.com/resources/dashboard-skill) |
| [`humanizer`](skills/humanizer) | Rewrites any copy so it stops sounding like AI | [Install](https://www.ezjonline.com/resources/humanizer) |
| [`session-handoff`](skills/session-handoff) | Writes a handoff doc so you can clear Claude Code without losing a decision | [Install](https://www.ezjonline.com/resources/session-handoff) |
| [`session-close`](skills/session-close) | Checks what a Claude Code session actually got done | [Install](https://www.ezjonline.com/resources/session-close) |
| [`discount-codes`](skills/discount-codes) | Screenshot any checkout, get the discount codes that actually work | [Install](https://www.ezjonline.com/resources/discount-codes) |
| [`brief`](skills/brief) | Interviews you about the finished result before Claude builds anything | [Install](https://www.ezjonline.com/resources/brief) |
| [`get-to-the-point`](skills/get-to-the-point) | Makes Claude answer first, in the fewest words | [Install](https://www.ezjonline.com/resources/get-to-the-point) |
| [`maxed-funnel-builder`](skills/maxed-funnel-builder) | Builds a whole Instagram funnel inside Maxed from one description of your offer | [Install](https://www.ezjonline.com/resources/maxed-funnel-skill) |
| [`post-call-bangers`](skills/post-call-bangers) | Turns a sales call recording into 1 or 2 vertical reels, client face and name blurred by default | [Install](https://www.ezjonline.com/resources/banger-generator) |
| [`vsl`](skills/vsl) | Makes a 60 second sales video for your offer: Claude writes the script, you record the voiceover, it builds every scene | [Install](https://www.ezjonline.com/resources/vsl) |
| [`os-audit`](skills/os-audit) | Audits a Claude Code project for stale data, broken routing and bloat | [Install](https://www.ezjonline.com/resources/os-audit) |
| [`roast`](skills/roast) | Five personas pressure-test your idea, then one verdict: GO, RESHAPE or KILL | [Install](https://www.ezjonline.com/resources/roast) |
| [`ezj-handoff-doc`](skills/ezj-handoff-doc) | One-page handoff docs anyone can understand | [Install](https://www.ezjonline.com/resources/handoff-doc) |
| [`proposal-builder`](skills/proposal-builder) | Turns a sales call transcript into a finished, priced client proposal as one web page | [Install](https://www.ezjonline.com/resources/proposal-builder) |
| [`tally-forms`](skills/tally-forms) | Builds a branded, multi-step Tally form through the API, in your colours, in about a minute | [Install](https://www.ezjonline.com/resources/tally-forms) |
| [`carousel-repurposer`](skills/carousel-repurposer) | Turns one reel into a finished Instagram carousel in your brand's voice | [Install](https://www.ezjonline.com/resources/carousel-repurposer) |
| [`newsletter-repurposer`](skills/newsletter-repurposer) | Turns a post into a newsletter draft that sounds like the founder wrote it | [Install](https://www.ezjonline.com/resources/newsletter-repurposer) |
| [`overlay-assistant`](skills/overlay-assistant) | Decides and writes the on-screen text overlays for a reel, ready to review | [Install](https://www.ezjonline.com/resources/overlay-assistant) |
| [`context-sorter`](skills/context-sorter) | Sorts a messy folder into project folders by what the files say, then writes a CLAUDE.md in each so Claude has the context | [Install](skills/context-sorter#install-2-minutes) |
| [`branded-report`](skills/branded-report) | Turns your numbers and notes into a branded PDF report: client updates, campaign results, retrospectives | [Install](skills/branded-report#install) |

More skills in their own repos: [Hormozi skill](https://github.com/ezjonline/hormozi-skill) · [Cold outreach skill](https://github.com/ezjonline/cold-outreach-skill)

### Install a skill

Paste this into Claude Code, swapping in the skill name:

```
Install the <skill-name> skill from https://github.com/ezjonline/ezj-automations/tree/main/skills/<skill-name> into ~/.claude/skills/<skill-name>, then confirm it is available.
```

## Kits

Bigger builds with several files, set up by pasting one prompt into Claude Code.

| Kit | What it does |
|---|---|
| [`ig-dm-setter`](kits/ig-dm-setter) | An AI appointment setter for your Instagram DMs: answers in your voice, qualifies, asks before it sends your booking link, hands you the chats that need a human. ManyChat, n8n and Claude. [Guide](https://www.ezjonline.com/resources/dm-setter) |

## n8n templates

| Template | What it does |
|---|---|
| [`IG_Research_Agent_Demo.json`](n8n%20templates/IG_Research_Agent_Demo.json) | Finds the reels breaking out in your niche and turns them into hooks and ideas. [Guide](https://www.ezjonline.com/resources/ig-research-agent) |
| [`EZJ_GM_Lead_Scraper.json`](n8n%20templates/EZJ_GM_Lead_Scraper.json) | Scrapes Google Maps for local businesses, finds emails, researches them and writes the first email. [Guide](https://www.ezjonline.com/resources/gm-lead-scraper) |
| [`Content_OS.json`](n8n%20templates/Content_OS.json) | YouTube research, an idea bot and posting, run through Notion and Slack. [Guide](https://www.ezjonline.com/resources/content-os) |
| [`Save_To_Content_OS.json`](n8n%20templates/Save_To_Content_OS.json) | Share any Instagram reel from your phone and it lands in Airtable with its transcript and an AI breakdown. [Guide](https://www.ezjonline.com/resources/save-to-content-os) |
| [`IG_DM_Bot_Control.json`](n8n%20templates/IG_DM_Bot_Control.json) | Turn your ManyChat Instagram DM bot on or off for one person from your phone. [Guide](https://www.ezjonline.com/resources/dm-bot-control) |
| [`Fathom_Call_Notes.json`](n8n%20templates/Fathom_Call_Notes.json) | When a Fathom call ends, a Slack recap goes out and notes land on the client's Notion page. [Guide](https://www.ezjonline.com/resources/fathom-call-notes) |

Import in n8n with **Workflows → Import from file**, then add your own credentials. Every ID in these files is a `YOUR_...` placeholder.

## Prompts

- [Nano Banana Pro prompts](prompts/higgsfield-nano-banana-prompts.md)
- [Map your own AI OS](prompts/map-my-ai-os.md)
- [Build an Instagram Research Agent](prompts/build-ig-research-agent.md)

## Want it built for you?

[Book a free AI Audit](https://www.ezjonline.com/ai-audit). You leave with a plan for your business, whether or not we work together.

MIT licensed. Use anything here, in your business or your clients'.
