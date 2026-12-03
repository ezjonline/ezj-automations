# Instagram DM Setter kit

An AI appointment setter for your Instagram DMs. It answers every lead your keyword automation brings in, in your voice, qualifies them, asks before it sends your booking link, and hands you the chats that need a human. Built on ManyChat, n8n and Claude. Same build I run on my own Instagram, cleaned up so you can run it on yours.

**Guide and install prompt:** https://www.ezjonline.com/resources/dm-setter

## The fastest way to set it up

Paste the prompt from the guide into Claude Code. It downloads this folder and walks you through every step in `SETUP_FOR_CLAUDE.md`, one question at a time.

## How it works

```
Comment KEYWORD ──> ManyChat sends the freebie, sets force_on = true
Lead replies    ──> ManyChat Default Reply ──> n8n webhook
n8n             ──> Gate (armed? paused? test mode?) ──> Claude + Postgres memory
                ──> clean + split into bubbles ──> wait like a person ──> ManyChat sendContent
"can I talk to a person?" ──> tag needs_human, pause the setter, ManyChat notifies you
```

Silent by default: anyone who never triggered a keyword (friends, clients, family) never gets a bot reply.

## What is in here

| File | What it is |
|---|---|
| `SETUP_FOR_CLAUDE.md` | The step by step setup Claude Code walks you through |
| `setter.config.example.json` | Your settings: names, handle, booking link, test account, model |
| `prompts/SYSTEM_PROMPT.template.md` | The setter's rules: no re-greeting, ask before the link, honest about being AI, handoffs |
| `prompts/KNOWLEDGE_BASE.template.md` | Your offer, ideal client, why they buy, objections and voice, filled in with Claude |
| `n8n/IG_DM_Setter.template.json` | The n8n workflow |
| `scripts/build_workflow.py` | Fills your config and prompts into the workflow, writes `build/IG_DM_Setter.json` |
| `scripts/chat_test.py` | Chat with your setter in the terminal before it touches Instagram |
| `scripts/provision_manychat.py` | Creates the ManyChat fields and tag the workflow uses |
| `manychat/MANYCHAT_SETUP.md` | The ManyChat clicks: keyword automation, Default Reply, human alert |

## What you need

Instagram Professional account, ManyChat Pro, n8n (cloud or self hosted on https), an Anthropic API key, a free Supabase (Postgres) project, and Claude Code.

## Not included

This is the core setter. What we add when we install it for a client: follow ups when a lead goes quiet, a lead dashboard with every conversation and booking, a daily recap, alerts in Slack, monitoring, and monthly tuning from real conversations.

## Want it set up for you?

[Book a call](https://www.ezjonline.com/ai-audit). We train it on your offer and the way you talk, test it, and get it live for you.

MIT licensed, like the rest of this repo.
