# Google Ads skill for Claude Code

The skill I use to run Google Ads for my clients. Claude reads your accounts live through the official Google Ads API, finds the wasted spend, and tells you exactly what to change with the numbers behind it. Nothing changes until you say yes.

**Page with the one click install prompt: [ezjonline.com/resources/google-ads-skill](https://www.ezjonline.com/resources/google-ads-skill)**

## What it does

- **Audits an account in one ask.** Campaigns, keywords, landing pages and the search terms report, then 3 to 5 findings ranked by money.
- **Finds wasted spend.** Groups the search terms that cost you money and never converted (jobs, free, DIY, other cities, competitors) and proposes the negatives.
- **Makes the changes for you.** Pause or enable keywords, change bids, set budgets, pause campaigns, add keywords and negatives. Each one runs as a dry run first, then goes live only after your yes.
- **Logs every change.** Before state and after state, one file per day, so anything can be undone.
- **Diagnoses before it optimizes.** Tracking first, then landing page match, then keywords, so you never tune keywords on a campaign with broken conversion tracking.

## Install

Paste this into Claude Code:

```
Install the google-ads skill for Claude Code from the public EZJ Automations repo: https://github.com/ezjonline/ezj-automations/tree/main/skills/google-ads

1. Shallow clone https://github.com/ezjonline/ezj-automations into a temporary folder.
2. Copy only the skills/google-ads folder to ~/.claude/skills/google-ads. If it is already there, replace it so I get the latest version.
3. Delete the temporary clone. Do not run any script from it while installing.
4. The skill ships with no API keys and touches no one else's accounts. If it needs a key of mine, it asks me for it.
5. Start the skill's setup and walk me through connecting my own Google Ads account, one step at a time.
```

## What you need

- Claude Code and Python 3.10+
- A Google Ads manager account (free) with an API developer token
- A Google Cloud project with the Google Ads API turned on and a Desktop OAuth client

The skill walks you through each one. Your keys live in `~/.google-ads-skill/.env` on your own computer, never in the skill folder and never in the chat.

## Files

| Path | What it is |
|---|---|
| `SKILL.md` | The playbook Claude follows: setup, the approval gate, the rules, the audit order |
| `scripts/ads_tools.py` | The CLI: read reports, make changes, manage saved accounts |
| `scripts/get_refresh_token.py` | One time Google sign in that saves your refresh token |
| `scripts/gads/` | The Google Ads API code behind the CLI |

MIT licensed, like the rest of this repo.
