# Install the Instagram Research Agent

Paste this into Claude Code. It installs the n8n template below with you, one step at a time: your handle, the Google Sheet, the keys, the first run and the weekly schedule. Every Monday you get the reels breaking out in your niche, why they worked, and fresh hooks and ideas to film.

Full guide: [ezjonline.com/resources/ig-research-agent](https://www.ezjonline.com/resources/ig-research-agent). The template: [IG_Research_Agent_Demo.json](../n8n%20templates/IG_Research_Agent_Demo.json).

```
Install the Instagram Research Agent for me from this n8n template, step by step. Ask me one question at a time and wait for my answer before moving on.

Template: https://raw.githubusercontent.com/ezjonline/ezj-automations/main/n8n%20templates/IG_Research_Agent_Demo.json

1. Download the template and read every node so you understand the flow. Tell me in five lines what it does, and flag any node that is not connected to anything.
2. Ask for my Instagram handle and put it in both "Your Username" nodes in place of YOUR_INSTAGRAM_USERNAME.
3. Help me make one Google Sheet with three tabs and these exact headers in row 1:
   Competitor List: PFP, Username, Bio, Followers, Following, Media Count
   My Reels: thumbnail, url, Transcript, Hook Analysis, Caption, Views, Likes, Comments, Post Date
   Niche Outliers: thumbnail, caption, transcript, hook analysis, url, views, likes, comments, post_date, username
   Then swap YOUR_GOOGLE_SHEET_ID for my sheet's ID everywhere in the template.
4. Walk me through getting each key, one at a time: an Apify API token, a RapidAPI key subscribed to the Instagram scraper the template calls (instagram-scraper-20251), an OpenAI key for the transcripts, an OpenRouter key for the AI agents, and a Slack bot plus the channel where the report should land. The Apify token and RapidAPI key go in their Set nodes. Everything else goes in n8n credentials. Never paste a key anywhere else.
5. Swap YOUR_SLACK_CHANNEL_ID for my channel. If I have the n8n API turned on, import the workflow for me. If not, save the finished JSON on my desktop and tell me exactly how to import it.
6. Run "Phase 0" once to build my competitor list, then run the full workflow and show me the report that lands in Slack.
7. Set the schedule to weekly and turn the workflow on.
```

Want it built and running for you? [Book a free AI Audit](https://www.ezjonline.com/ai-audit?utm_source=github&utm_medium=prompts&utm_campaign=ig-research-agent).
