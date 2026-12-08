---
name: brief
description: Before Claude builds anything, it interviews you about the finished result (who it is for, what done looks like, what it must include) and writes a one page outcome brief with zero lines about how to build it. Then it builds from the brief and checks the work against it. Use when the user says "/brief", "brief this", "help me brief this", "before you build", "interview me first", "ask me questions before you start", "I want to build", or hands over a one line request for something with more than one moving part (a website, an app, a dashboard, an automation, a report, a deck). Do not use for a quick question, a one line edit, a bug with a clear repro, or when the user already has a written spec and says to build from it.
user-invocable: true
argument-hint: "[what you want built, one line is fine]"
---

# Brief

Most people tell Claude a page about how to build something and one line about what they want. This skill flips that. It pulls a full page about the result out of your head, with no steps in it, then lets Claude work out the how.

Why it works: whatever you leave out of a request, Claude has to fill in with a guess. Every guess is a place the build can drift from what you pictured, and drift is where the fixing comes from. A brief that answers those guesses up front gets you closer on the first try.

## When to use / when not to use

Use: any request where the finished thing has more than one moving part, before any work starts.

Do not use: quick questions, small edits, a bug with a clear repro, or a request that already comes with a written spec.

## Process

1. **Read the ask and anything already known.** The user's message, files they pointed at, the project folder. Never ask a question the files or the conversation already answer.

2. **Write a draft result first.** One paragraph: what exists when this is done, from the point of view of the person who will use it. Show it at the top of round 1 as your current understanding, in the same message as the questions.

3. **Interview, in rounds.** Ask only about the result, never about the method. Each round is 3 to 5 numbered questions, and every question comes with your recommended answer so the user can reply "yes" or change it. Cover, in this order, skipping what is already clear:
   - **Who it is for.** Who uses it, what they know, what they are trying to get done.
   - **What done looks like.** What they see, click, receive or are able to do when it is finished. Ask for an example or a reference they like.
   - **Must include.** The pieces that cannot be missing.
   - **Must not.** What would make it wrong, off brand or unusable.
   - **Looks and feels like.** References, tone, brand.
   - **Rules it follows.** Only for things that decide, rank, sort or route: the rules, in plain words.
   - **Limits.** Tools or accounts it has to use, budget, deadline, where it has to run. These are the only "how" facts allowed in. The test: if a different build would give the user the same result, it is a method and stays out. If the user would be unhappy with the alternative, it is a limit. If the user names a method ("make it a Google Sheet"), ask why, and keep it only if there is a real reason.
   - **Done means.** Checks someone could run and get a yes or a no. Propose a number for anything vague ("loads in under 2 seconds") and let the user change it.

   Rounds 1 and 2 cover the topics. Round 3 is only for the gaps found in step 4. Never more than 3 rounds.

4. **Gap check, before writing.** Draft the brief, then read it as if you were about to build from it. List every place you would still have to guess and ask about those in round 3, or mark them as assumptions. Cut any line that tells Claude how to build it.

5. **Write BRIEF.md** in the project folder (or show it in chat if there is no folder), using the format below. One page: about 450 words at most.

6. **Ask one question:** "Build it from this brief?" Do not start building before the user says yes.

7. **Build, then check.** Treat the brief as the task. When the build is done, go through every line under "Done means" and report each one as pass or fail with the evidence. Fix the fails before you call it finished. A check only the user can judge gets marked "needs your check", with one line on how to run it.

## Output format

```
# Brief: <name of the thing>

## The result
One paragraph. What exists when this is done, and what it does for the person using it.

## Who it is for
Who uses it, what they already know, what they are trying to get done.

## Done means
- [ ] A check anyone could run and get a yes or a no
- [ ] ...

## Must include
- ...

## Must not
- ...

## Rules it follows
Only if it decides, ranks, sorts or routes. Plain words.

## Looks and feels like
References, examples, tone, brand.

## Limits
Tools, accounts, budget, deadline, where it runs. Only real ones.

## Assumptions
Anything the user did not answer, with the assumption made.
```

## Example

User: "/brief I need a website for my coffee roastery"

Round 1:
1. Who is it for? My guess: locals who already like good coffee and want to buy beans online or find the shop. Right?
2. What should a visitor be able to do? My guess: buy a bag of beans in under a minute and see hours and the address.
3. What has to be on it? My guess: your 3 to 5 current roasts with tasting notes, prices and photos.
4. Got a site you like the look of? A link is perfect.

User answers. Round 2 asks about the must nots (no pop ups, no stock photos), the limits (it has to use their existing Shopify store) and how we will know it works.

The brief comes out at one page. "Done means" reads like: a visitor on a phone can add a bag to the cart in 3 taps; hours and address are on the home page without scrolling; every roast has a real photo; it loads in under 2 seconds on a phone. Then: "Build it from this brief?"

## Never do

- Never ask how the user wants it built. Ask what they want to exist.
- Never put steps, file names or methods in the brief unless they are a real limit the user gave.
- Never start building before the user says yes to the brief.
- Never ask more than 3 rounds of questions.
- Never invent facts about the user's business. Ask, or mark it as an assumption.
- Never ask a question the conversation or the files already answer.
- Never use dashes as punctuation.
