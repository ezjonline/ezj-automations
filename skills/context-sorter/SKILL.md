---
name: context-sorter
description: Sorts a messy folder (Downloads, Desktop, a client dump, a Drive export) into named project folders by what the files actually say, then writes a CLAUDE.md in each folder so Claude instantly knows what lives there and loads the right context. Nothing is ever deleted, every move is a dry run first, and one command puts it all back. Use when someone says "/context-sorter", "sort my downloads", "clean up my desktop", "organize this folder", "sort these files for Claude", "give Claude context on this folder", "make my files Claude ready", or points at a folder full of random files. Do not use inside a code repository, to free up disk space (that is a storage cleanup, this skill only moves files), or to sort email.
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, AskUserQuestion
---

# Context Sorter

Your Downloads folder is where context goes to die. Contracts next to screenshots next to three copies of the same invoice, and Claude has no idea which files belong together. This skill reads the folder, groups files by what they are about (not just by file type), moves them into clear project folders, and drops a `CLAUDE.md` into each one. From then on, opening that folder in Claude Code loads its context automatically, and on claude.ai you upload one folder to a Project instead of hunting for files.

The engine is `sorter.py`, next to this file. Standard library Python 3, no installs. It never deletes anything, it refuses to touch a code repository or your home folder, and every run writes an undo log.

## When to use / when not to use

Use it on: Downloads, Desktop, a folder of client files someone sent you, a Google Drive or Dropbox export, a "misc" folder that grew for years.

Do not use it on: a code project (it refuses anything with `.git`), your home folder or system folders (it refuses), or to delete files to free space. It only moves.

## Inputs

1. **The folder.** If the user did not name one, ask once, and offer `~/Downloads` as the default.
2. **Their world, if Claude already knows it.** Client names, projects, the business. Read any `CLAUDE.md` in the working directory and use it for folder names. Do not interview the user. Folder names come from the files.

Set `S` to the folder this SKILL.md lives in (usually `~/.claude/skills/context-sorter`).

## Process

### 1. Scan

```bash
python3 "$S/sorter.py" scan "<folder>"
```

It prints a summary (files, size, kinds, duplicates, project folders it will leave whole, sensitive files it skipped) and writes `<folder>/.context-sorter/listing.tsv`: one line per file with id, kind, size, date, path and a short text preview. A path ending in `[dup of N]` is an exact copy of file N. Folders that are projects already (a repo, a `node_modules`, an app, a folder with its own `CLAUDE.md`) are listed under `projects` and never opened. Anything that looks like a secret (`.env`, keys, files named password or token) is skipped and never read.

### 2. Seed the obvious moves

```bash
python3 "$S/sorter.py" plan "<folder>"
```

Writes `<folder>/.context-sorter/plan.json` with duplicates, installers and screenshots already assigned (screenshots go flat into `Screenshots/`, or into month folders when there are more than 30). Keep these seeds. The 3 file rule below does not apply to them. `assign` maps a file id (string) to a destination folder, relative to the sorted folder.

### 3. Group the rest by meaning

Read `listing.tsv` (in chunks of about 400 lines if it is long). For each file not yet in `plan.json` `assign`:

1. Decide what it is about from the name, the preview, the date and its neighbours. Invoices from the same company, a contract plus its signed copy plus the proposal, the photos from one shoot: those are one project.
2. When a name says nothing (`document (3).pdf`, `IMG_4471.jpg`, `scan.pdf`), open it with Read. Images and PDFs are fine to open. Cap it at 40 opened files per run and say how many you opened.
3. Build the tree. Rules:
   - Top level is the person's life, at most 8 folders: for example `Clients/`, `Business/`, `Money/`, `Personal/`, `Learning/`, `Screenshots/`, `Media/`, `_Review/`.
   - Second level is a real project or entity named in the files: `Clients/Acme Roofing`, `Money/Taxes 2025`, `Personal/Japan Trip`. Never `Misc`, `Other`, `Stuff` or `New Folder`.
   - A folder needs at least 3 files to exist. Fewer goes up one level.
   - A file belongs to what it is for, not who sent it. A 1099 from a client is tax paperwork, so it goes under Money, not the client.
   - Files you cannot place go to `_Review/Unsorted`. Never guess a project for a file you did not understand.
   - Project folders from the scan can move as a whole: add `"projects": {"<their path>": "<destination parent>"}`.
4. Write every assignment into `plan.json` `assign`, and one line per folder into `folders` saying what it holds. Edit the JSON with a short Python snippet, not by hand, when there are more than 50 entries.

### 4. Show the plan and get a yes (approval gate)

```bash
python3 "$S/sorter.py" apply "<folder>"
```

This is a dry run. It prints every destination folder with its file count and size. Show the user that tree, plus:
- How many duplicates and installers went to `_Review` and how much space they hold.
- Anything surprising, like one file you put somewhere odd and why.

Ask one question: "Move them?" Nothing moves until the user says yes in this conversation. A change ("put the tax stuff under Business") means edit `plan.json` and dry run again.

### 5. Move

```bash
python3 "$S/sorter.py" apply "<folder>" --confirm
```

It skips any file that changed since the scan, removes only the folders the sort emptied, and writes `.context-sorter/undo-<time>.json`.

### 6. Write the context files

Write one `CLAUDE.md` in every folder that holds sorted files, except `Screenshots` and anything under `_Review` (the root map covers those). Use this shape, from what you learned in step 3:

```markdown
# <Folder name>

<One or two sentences: what this is, who it involves, the time span.>

## Key files
- `<file>`: <what it is, in a few words>  (up to 10, the ones that matter most)

## Facts worth knowing
- <names, amounts, dates, decisions pulled from the files, only what the files actually say>

## Open questions
- <anything that looks unfinished: an unsigned contract, an unpaid invoice>  (omit the section if none)
```

Then write one `CLAUDE.md` at the root of the sorted folder: a map with one line per folder, what it holds and when to look there. Keep each file under 60 lines. Never copy a password, bank or card number, tax or government ID number into a `CLAUDE.md`. Invoice and order numbers are fine, they are what makes the context useful.

### 7. Report

```
Sorted <N> files in <folder> into <M> folders. Nothing deleted.
<one line per folder: path, file count, size, as the dry run printed them>
Review: <n> duplicates and <n> installers in _Review (<size from the dry run>). Delete them yourself when you are happy.
Context: CLAUDE.md written in <k> folders. Open any of them in Claude Code and it already knows what is there.
Undo: python3 "<S>/sorter.py" undo "<folder>" --confirm
```

## Example

User: "sort my downloads"

Scan: 1,184 files, 9.2 GB. 312 screenshots, 41 installers, 96 duplicates, 2 project folders, 3 sensitive files skipped.

Plan after step 3:
```
Clients/Acme Roofing        38   proposal, signed contract, 22 site photos, 3 invoices
Clients/Bright Dental       17
Money/Taxes 2025            44   1099s, receipts, the CPA's checklist
Money/Statements            61
Personal/Japan Trip         23   flights, hotel, JR pass
Learning/Courses            58
Screenshots/2025-06 ...    312   one folder per month (more than 30)
_Review/Duplicates          96   (2.1 GB)
_Review/Installers          41   (5.8 GB)
_Review/Unsorted            19
```

`Clients/Acme Roofing/CLAUDE.md` then says: roofing client in Denver, proposal for $4,800 sent March 3, contract signed March 9, invoice 1042 unpaid. Next time the user opens that folder in Claude Code and says "write the follow up", Claude already knows who, what and how much.

## Never do

- Never delete a file. Duplicates and installers go to `_Review`, the user deletes them.
- Never move anything before the user says yes to the dry run in this conversation.
- Never sort a code repository, a home folder or a system folder. The script refuses. Do not work around it.
- Never open, quote or move a file the scan marked sensitive.
- Never put passwords, bank or card numbers, or tax or government ID numbers in a `CLAUDE.md`.
- Never invent a project. If the files do not say it, the file goes to `_Review/Unsorted`.
- Never rename a file's contents or change a file. The only renames are " (2)" suffixes to avoid overwriting.
- Never delete the `.context-sorter` folder. It holds the undo log.
