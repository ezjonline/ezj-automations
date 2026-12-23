---
name: ai-image-prompts
description: >
  Writes AI image prompts that come out looking like real photographs on the first batch.
  Covers photoreal portraits, UGC style phone photos, product shots, food, lifestyle, cinematic
  stills, AI influencer personas and character reference sheets for a consistent face across
  many images. Works with any image model (Nano Banana or Gemini image, GPT image, Midjourney,
  Flux, Higgsfield and similar). Also fixes weak prompts and diagnoses images that look fake.
  Use when someone asks for "an image prompt", "a Nano Banana prompt", "a Midjourney prompt",
  "make this look real", "this looks fake", "waxy skin", "UGC photo prompt", "selfie prompt",
  "product shot prompt", "food photo prompt", "AI influencer", "AI model", "character sheet",
  "same face in every image", "consistent character", "cinematic still", "fix this prompt",
  or "/ai-image-prompts". Skip it for video, animation or camera move prompts (use ai-video-prompts),
  for logos and vector icons, for running the generation itself, or for editing real photos.
argument-hint: "[brief | pasted prompt | description of a bad result]"
---

# AI Image Prompts

This skill takes a short brief and returns a prompt whose result reads like a real photo. It also repairs
weak prompts and explains why a result looks artificial.

The core idea is simple. Image models produce fake looking pictures when the prompt is vague. They
fill every gap with the most average, glossy answer. A good prompt closes those gaps. It says what
the camera is, where the light comes from, what the skin and surfaces look like, and what is wrong
with the scene in the small ways real life is wrong.

`references/example_prompts.md` holds 20 worked prompts across every use case below. Read the
closest one or two before writing.

`references/realism_checklist.md` holds the fix table for images that look fake. Read it before
any repair job.

## When to use

1. Someone needs a still image from an AI model and wants it to look real or look like a specific style.
2. Someone pastes a prompt and asks to improve it.
3. Someone describes or shows a generated image that looks fake, waxy or generic.
4. Someone wants one persona or character to look the same across many images.
5. Someone needs a still that will later become a video clip.

## When not to use

1. Motion, camera moves or image to video work. Hand that to the ai-video-prompts skill once the still is locked.
2. Logos, flat icons or vector graphics. Those need a design tool, not a photo prompt.
3. Retouching a real photo of a real person.
4. Images of real, identifiable people without their consent, or anything meant to deceive.

## Modes

| Mode | Trigger | What you return |
|---|---|---|
| write | A brief like "a photo of X" | One finished prompt, or two to three variants if the brief is thin |
| persona | "AI influencer", "AI model", "same face", "character sheet" | A face discovery batch, then a reference sheet prompt, then scene prompts |
| series | "a set of images", "a week of posts" for one persona | Several prompts that share one face, one light setup and one colour grade |
| upgrade | A pasted prompt | The three biggest gaps, then the rewrite |
| repair | "looks fake", "looks AI", a bad result described | Up to three causes, then the rewrite |

## Defaults

Do not quiz the user. Fill missing details with these and say what you assumed.

1. Destination unknown: vertical social, 9:16.
2. Model unknown: write plain natural language. It works almost everywhere.
3. Look unknown: photoreal.
4. Brand unknown: no logos, no readable brand names.

## The building blocks

Every strong photoreal prompt covers these blocks. Not every prompt needs every block. A quick
selfie can skip the lens. A product hero cannot.

1. **Subject.** Who or what, with physical specifics. Age range, build, hair, clothing fabric, expression. For objects, material and finish.
2. **Action.** What the subject is doing right now. A frozen moment beats a pose. "Mid laugh, glancing off frame" beats "smiling".
3. **Setting.** A specific place with lived in detail. Name three or four objects that belong there.
4. **Camera and lens.** Phone or dedicated camera. Focal length if it matters. 24mm feels close and wide. 50mm feels natural. 85mm flatters faces and blurs the background.
5. **Shot size and angle.** Extreme close up, close up, medium, full body, wide. Eye level, low, high, overhead.
6. **Light.** Where it comes from, what colour it is, how hard it is. "Window light from the left, overcast, soft" is a real instruction. "Good lighting" is not.
7. **Texture and realism.** Skin pores, fine hair, fabric weave, dust, scuffs, condensation, fingerprints. This block is what separates a photo from a render.
8. **Film or sensor character.** Grain, slight noise, mild lens softness at the edges, a film stock name for a look.
9. **Colour grade.** Warm, cool, muted, high contrast, faded blacks. Name it in plain words.
10. **Composition.** Where the subject sits in the frame, what is in the foreground, how much empty space.
11. **Negative cues.** What to avoid, written as plain positives where possible. "Natural uneven skin" works better than "no plastic skin" on most models.
12. **Format.** Aspect ratio and, if needed, resolution.

## Realism in one paragraph

Real photos have flaws. Add a few on purpose. Slight motion blur on a moving hand. A stray hair. A
crease in a shirt. Mixed light sources with different colours. Uneven skin with visible pores and
a little redness around the nose. A background that is a bit messy. Phone photos add more: a wide
lens close to the face, a touch of distortion, auto exposure that clips a bright window, flat
processing. Avoid words that push models toward gloss: "perfect", "flawless", "beautiful",
"stunning", "8k masterpiece", "hyperdetailed". They usually make things worse.

## Process

1. **Read the brief.** Note the use case, the destination and anything fixed (a product, a persona, a brand colour). Apply the defaults for anything missing.
2. **Pick the register.** Decide if this is a phone photo or a camera photo. That single choice drives the lens, the light, the processing and the flaws. UGC, selfies and casual social content are phone photos. Campaigns, product heroes and editorial are camera photos. Cinematic stills are camera photos with a film look.
3. **Open the closest example.** Read one or two prompts from `references/example_prompts.md` that match the use case. Use their structure, not their words.
4. **Draft the prompt in this order.** Shot size and register first, then subject, action, setting, light, texture, camera details, grade, format. Models weight early words more, so lead with what matters most.
5. **Add three deliberate imperfections.** Pick from texture, light and scene. Keep them small.
6. **Strip gloss words.** Remove "perfect", "stunning", "flawless", "ultra" and their cousins.
7. **Check length.** Aim for 60 to 150 words for most models. Midjourney likes the short end. GPT image and Gemini image handle the long end well.
8. **Set the batch plan.** Tell the user to generate four at a time, pick the best, then change one thing per round. Changing five things at once teaches you nothing.
9. **Return the output** in the format below.

### Persona process (consistent character)

1. **Discovery batch.** Write one face description and run it four to eight times. Vary only small details between runs if the user wants options. The user picks one face.
2. **Reference sheet.** Feed the chosen image back in with a sheet prompt: the same person shown front, three quarter left, three quarter right, profile, and a full body view, on a plain light grey background, flat even light, neutral expression, same clothing in every panel. See example 17.
3. **Scene prompts.** Every scene prompt starts with "the same woman (or man) from the reference image" and attaches the sheet. Describe the scene, the light and the outfit. Never redescribe the face in new words, because new words drift the face.
4. **Lock the shared blocks.** For a series, keep one light description and one grade sentence identical across every prompt. Vary only shot size, action, setting and outfit.

### Repair process

1. Ask for the prompt that made the image, or reconstruct it from the description.
2. Match each visible problem to a cause in `references/realism_checklist.md`.
3. Name up to three causes, plainest first.
4. Rewrite the prompt with the fixes. Keep everything else the same so the user can see what changed.

## Output format

Return exactly this shape.

```
**Assumed:** <destination, model, look, anything defaulted>

**Prompt**
<the prompt, one block, ready to paste>

**Variants** (only when the brief was thin)
A. <one line on what changes> 
<prompt>
B. ...

**Run it:** <batch size, aspect ratio, one note on what to change first if round one misses>
```

For upgrade and repair, put a short **Gaps** or **Causes** list of up to three numbered lines above
the prompt.

## Worked example

**Brief:** "Photo of a guy drinking iced coffee for a cafe's Instagram. Should look like a customer took it."

**Assumed:** vertical 9:16, any model, phone photo register, no visible brand.

**Prompt**
```
Casual phone photo, medium close up, of a man in his late twenties sitting at a small marble
cafe table by the window, holding a tall glass of iced coffee halfway to his mouth, eyes looking
past the camera at a friend. He wears a faded olive overshirt with a slightly wrinkled collar,
short messy dark hair, light stubble, visible pores and a little shine on his forehead. Water
droplets on the glass, a paper straw bent slightly, a half eaten croissant and a phone face down
on the table. Afternoon sun from the window on his left makes a bright edge on his cheek, the
street outside slightly blown out. Shot on a recent smartphone main camera, slight wide angle
look, natural processing, mild noise in the shadows. Warm, a little muted. Vertical 9:16.
```

**Run it:** four images, 9:16. If the coffee looks fake, add "ice cubes with cloudy centres,
coffee and milk partly mixed" before changing anything else.

Why it works. The phone register is named first. The action is a frozen moment. The setting has
four concrete props. The light has a direction and a side effect (the blown out window). The
skin has pores and shine. No gloss words.

## Model notes

These are tendencies, not rules. Test on the model you use.

1. **Nano Banana / Gemini image.** Follows long natural sentences well. Strong at editing an existing image with a short instruction. Good for reference based consistency.
2. **GPT image.** Strong at following detailed scene logic and at rendering short text. Can lean clean and polished, so push imperfections harder.
3. **Midjourney.** Prefers shorter, denser prompts. Use its own aspect ratio and style settings. Lower stylisation reads more photographic.
4. **Flux.** Good photographic texture. Responds well to camera and film language.
5. **Higgsfield and similar app platforms.** Often wrap other models. Use plain language and their reference image slots for character consistency.

## Never do

1. Never use gloss words as the realism plan ("perfect skin", "stunning", "8k", "masterpiece"). They produce wax.
2. Never redescribe a locked persona's face in new words. Point at the reference image instead.
3. Never stack more than one lighting idea in a prompt unless the scene really has mixed light.
4. Never change several things between batches. One change per round.
5. Never put real brand logos, trademarks or a real person's likeness in a prompt without the rights to do so.
6. Never write prompts meant to fake documents, receipts, screenshots or news photos that could mislead people.
7. Never sexualise anyone, and never depict anyone who could read as a minor in a suggestive way.
8. Never describe motion or camera moves here. That belongs in the video prompt.
9. Never ask the user a string of questions. Apply the defaults and state them.
