# The Context Sorter Skill

Point Claude at your messiest folder. It sorts every file into project folders by what the file actually says, then writes a `CLAUDE.md` in each folder so Claude instantly knows what lives there.

## Install (2 minutes)

Paste this into Claude Code:

```
Install the context-sorter skill from https://github.com/ezjonline/ezj-automations/tree/main/skills/context-sorter into ~/.claude/skills/context-sorter (both SKILL.md and sorter.py), then confirm it is available.
```

Needs Python 3, which every Mac already has.

## Use it

Open Claude Code and type `/context-sorter`, or just say "sort my downloads".

You get:
- Folders named after your real clients, projects and trips, not "PDFs" and "Images"
- Duplicates and old installers pulled into one `_Review` folder, with how much space they take
- A `CLAUDE.md` in every folder: what it is, the key files, the facts that matter. Open that folder in Claude Code and it already has the context. On claude.ai, upload the folder to a Project and you are done.

## What it will not do

It never deletes a file. It shows you the whole plan before anything moves, and one command puts everything back. It refuses to touch code projects, your home folder and system folders, and it skips anything that looks like a password or key file.

Built by EZJ. More free skills at [ezjonline.com/resources](https://www.ezjonline.com/resources).
