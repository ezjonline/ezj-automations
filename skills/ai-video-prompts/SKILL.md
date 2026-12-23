---
name: ai-video-prompts
description: >
  Writes prompts for AI video generators, both image to video (animating a still you already have)
  and text to video (building a clip from words alone). Covers motion prompts with one subject
  action and one camera move, camera vocabulary, pacing and clip length, physics and realism cues,
  avoiding morphing and face drift, talking clips with lip sync and voiceover timing, multi shot
  sequences that stitch into one ad or reel, keeping a character consistent across clips, and a
  simple finishing pass (cuts, captions, sound, colour). Works with Kling, Veo, Seedance, Sora,
  Runway, Hailuo, Higgsfield and similar tools. Use when someone says "animate this image", "turn
  this photo into a video", "image to video prompt", "text to video prompt", "write a Kling prompt",
  "write a Veo prompt", "make this still move", "camera move for this shot", "make her talk", "lip
  sync this", "UGC video prompt", "product video prompt", "AI ad video", "AI influencer clip", "b
  roll prompt", "storyboard this into shots", "multi shot video", "why does my AI video look fake",
  "my character keeps changing", or "/ai-video-prompts". Do not use for writing the still image
  itself (use ai-image-prompts), for editing real camera footage, or for actually running a paid
  generation without the user asking.
argument-hint: "<still image or idea> [animate|text|talk|sequence|finish]"
---

# AI Video Prompts

Turns an idea or a finished still into a video prompt a model can follow. The goal is a clip that looks shot, not generated: steady identity, believable motion, one clear idea per shot.

Companion skill: `ai-image-prompts` makes the starting still. Make the frame there, move it here.

## When to use

1. Someone has a still image and wants it to move.
2. Someone wants a short clip from a text description, with no start image.
3. Someone needs a talking clip: a person speaking to camera, with a script that fits the length.
4. Someone wants several shots that cut together into an ad, a reel or a short scene.
5. A clip came back looking fake, warped or jittery and needs a better prompt or a finishing pass.

## When not to use

1. Writing the start image. That belongs to `ai-image-prompts`.
2. Editing footage from a real camera. This skill is about generated clips.
3. Writing ad strategy, offers or long scripts. This skill writes the shot, not the campaign.
4. Running a paid generation. Write the prompt, show it, and generate only when the user asks.

## Modes

| Mode | Pick it when | You hand back |
|---|---|---|
| animate | a still is attached or described | one motion prompt for image to video |
| text | no image, only an idea | one full text to video prompt |
| talk | there is dialogue, a voiceover or "make them talk" | a timed script plus the clip prompt |
| sequence | several beats, an ad, a storyboard | a numbered shot list, one prompt per shot |
| finish | clips exist and need assembly | a cut order, caption plan, sound plan and colour notes |

No mode named: image attached means animate, dialogue attached means talk, more than one beat means sequence, otherwise text.

## Core principles

1. **Animating a still? Describe motion only.** The model can already see the image. Repeating what is in the frame wastes the prompt and can make the model redraw it. Say what moves, how, and where it ends.
2. **One subject action plus one camera move.** A single clear action and a single camera instruction beat a list of five things happening at once. Stack more and the model blends them into mush.
3. **Name the camera, even when it stays still.** If you say nothing, many models add a lazy drift. Write "locked off tripod, no camera movement" when you want stillness.
4. **Give every move a start and a finish.** "Pans right" is vague. "Pans right from the window to the open door and settles there" is a shot.
5. **Real speed by default.** Ask for slow motion only on purpose. Unasked slow motion is one of the fastest tells of AI video.
6. **Physics sells it.** Weight, inertia, fabric reacting to movement, liquid that splashes and settles, hair that lags behind a head turn. One physical detail per prompt is often enough.
7. **Protect what must not change.** Say what stays fixed: the face, the logo, the label text, the hand count. Models morph what you leave open.
8. **Short beats long.** A strong 5 second clip beats a wobbly 10 second one. Generate short, stitch in the edit.

## Camera move vocabulary

Use plain names. Models are trained on film language, so standard terms work best.

| Move | What it does | Good for |
|---|---|---|
| Static (locked off) | camera does not move | talking to camera, product on a table, calm moments |
| Push in | camera travels toward the subject | building focus, emotion, a reveal of detail |
| Pull out | camera travels away from the subject | revealing the setting, an ending, scale |
| Pan | camera turns left or right on the spot | following action across a room, scanning a scene |
| Tilt | camera turns up or down on the spot | revealing height, top of a building, head to toe |
| Orbit | camera circles the subject | product hero shots, a character moment |
| Tracking | camera moves alongside or behind a moving subject | walking shots, running, following a car |
| Handheld | small natural shake from a person holding it | UGC, vlogs, phone style realism |
| Crane | camera rises or lowers through the air | establishing shots, big reveals, endings |
| Zoom | lens magnifies without the camera moving | punch in on a reaction, retro or documentary feel |

Helpful extras: rack focus (sharpness shifts from one thing to another), over the shoulder, low angle (subject looks powerful), high angle (subject looks small), top down, point of view.

Pick the move that matches the feeling. Push in for intimacy. Pull out for a reveal. Orbit for a product. Handheld for "my friend filmed this". Static when the person is talking.

## Clip length and pacing

1. Default single clip: 5 seconds. Go to 8 or 10 only when the action needs it.
2. Most models cap one generation somewhere between 5 and 15 seconds. Anything longer is several clips stitched together.
3. One action per 3 to 5 seconds. A clip with three actions in 5 seconds will rush or skip one.
4. Social hooks live in the first 1 to 2 seconds. Put the most interesting motion at the start of the opening clip, not the end.
5. Default aspect ratio for social: 9:16. Use 16:9 for YouTube and websites, 1:1 or 4:5 for feed ads.

## Process

1. **Read the input.** Is there a still? Is there dialogue? How many beats? Pick the mode from the table above.
2. **Set the defaults in one line.** Duration, aspect ratio, model, camera move, speed. Fill gaps with sensible defaults (5 seconds, 9:16, real speed, static camera) instead of asking a list of questions. Ask only if something critical is missing, such as which product or which person.
3. **Pick the one action.** What is the single most important thing that moves? Write it with a verb and an end point.
4. **Pick the one camera move.** Use the vocabulary table. Give it a start, a direction and a place to stop.
5. **Add one physics or realism cue.** Weight, cloth, liquid, light change, breath, a small natural imperfection.
6. **Add the hold list.** Name what must stay the same: face, outfit, product shape, label, background.
7. **For text to video only,** also describe the subject, setting, light, lens feel and style, since there is no image doing that work.
8. **For talk mode,** fit the script to the clip (see Lip sync and voice) and say how the person delivers it.
9. **For sequence mode,** break the idea into shots (see Multi shot sequences) and write one prompt per shot.
10. **Check the prompt** against the never do list. Cut any sentence that describes what is already in the still.
11. **Hand it back** in the output format below. Do not run a paid generation unless asked.

## Prompt shape

### Image to video (animate)

Four parts, in this order, usually two to four sentences in total:

1. **Action.** What moves and where it ends.
2. **Camera.** One move, with direction and stop point, or "locked off".
3. **Feel.** Speed, one physics cue, mood of the motion.
4. **Hold.** What must not change.

### Text to video (text)

1. **Shot type and camera.** "Medium close up, slow push in."
2. **Subject.** Who or what, with the details that matter.
3. **Setting and light.** Where, what time, where the light comes from.
4. **Action.** One clear action with an end point.
5. **Style.** Phone footage, cinematic, documentary, studio product. Name a lens feel if useful (wide, 35mm, macro).
6. **Hold and sound.** What must stay stable, plus audio if the model generates it.

## Physics and realism cues

Add one or two, never a pile.

1. Weight: "sets the bag down and it slumps slightly", "the chair creaks as she leans back".
2. Fabric: "the jacket swings a beat after he turns".
3. Liquid: "the pour fills the glass, foam rises and settles".
4. Hair and breath: "a strand of hair moves in the breeze", "visible breath in the cold air".
5. Light: "a passing car throws light across the wall".
6. Imperfection: "slight natural camera sway", "a brief focus hunt as the camera moves".
7. Contact: hands that actually grip, feet that land on the ground, objects that cast shadows.

## Avoiding morphing and drift

Morphing is when a face, hand, product or background slowly melts into something else.

1. Keep motion small on faces and hands. Big fast motion on a close up invites warping.
2. Do not ask for the subject to turn fully away and back. Identity often changes on the return.
3. Avoid busy text on products in motion. Keep the label facing camera, or plan to add the label in post.
4. Shorter clips drift less. Five seconds is safer than ten.
5. Say what stays fixed: "same face throughout, logo stays sharp and unchanged".
6. If a model offers an end frame option, give it a matching end still so the clip has a target.
7. If a clip warps, simplify. Remove the second action first, then reduce the camera move.

## Lip sync and voice

1. **Match words to time.** People speak about 2 to 3 words per second on camera. A 5 second clip fits about 12 words. An 8 second clip fits about 20. Over that and the speech rushes or cuts off.
2. **Write how people talk.** Contractions, short sentences, a natural pause. Read it aloud before handing it over.
3. **Direct the delivery.** "Speaks warmly with a small laugh at the end", "leans in on the last line". One delivery note is enough.
4. **Frame for the mouth.** Medium close up, face toward camera, mouth unobstructed. Avoid hands or cups in front of the face while talking.
5. **Keep the camera calm.** Static or a very slow push in. Heavy motion plus lip sync is where models break.
6. **Lock one voice per character.** Use the same voice setting or voice model every time. Note it so the next clip matches.
7. **Native audio or separate audio.** Some models generate speech with the video. Others need a voice track first and a lip sync step after. If the result drifts, generate the voice separately and sync it in a second pass.
8. **Punctuation shapes pacing** in most voice tools. Commas add small pauses. Full stops add longer ones. Use them on purpose.

## Multi shot sequences

For ads, reels and short scenes, build several short shots and cut them together.

1. Write the idea as three to six beats. A simple shape: **hook, context, proof or action, payoff, call to action**.
2. One prompt per shot. Each shot gets its own action and its own camera move.
3. Vary the framing from shot to shot (wide, medium, close) so the cut feels intentional.
4. Keep light, time of day, wardrobe and colour consistent across shots. Repeat those details in every prompt.
5. Some models support several shots inside one generation. Use it for two or three tight beats. Use separate generations when each shot needs control.
6. Plan the cut points. End one shot on movement and start the next mid motion, so the cut hides inside the action.

## Keeping a character consistent

1. Start every clip from a still of the same character made in `ai-image-prompts`. A good reference image is the strongest lock there is.
2. Build a small reference set: front, three quarter and side views in the same outfit and light. Use whichever angle is closest to the shot.
3. If the tool supports reference images or a saved character, use it for every clip.
4. Repeat a short fixed description in every prompt: age range, hair, a distinctive item of clothing.
5. Keep motion on the face small, and avoid full turns away from camera.
6. Grade all clips the same way in the edit, so small colour differences disappear.

## Finishing pass (post production)

1. **Cut tight.** Trim the first and last half second of most clips. Generated clips often start and end soft.
2. **Order for retention.** Strongest visual first. Remove anything that repeats.
3. **Captions.** Large, high contrast, inside the platform safe zone, a few words at a time, synced to speech.
4. **Sound.** Three layers: voice, a music bed kept under the voice, and small effects (a whoosh on a cut, a pour, footsteps). Sound does more for realism than most people expect.
5. **Colour.** Match all clips to one look. Generated footage often comes out too glossy, so a gentle, consistent grade and a little grain helps it sit together. Do not oversharpen.
6. **Export** at the platform's native size and frame rate. Check it on a phone before calling it done.

## Models, briefly

Model features change fast. Check the current version before relying on any specific feature.

| Model | Generally good for |
|---|---|
| Kling | image to video, controlled camera moves, multi shot options |
| Veo | text to video with native audio and dialogue, realistic scenes |
| Seedance | cinematic motion, multi shot and reference driven work |
| Sora | longer, story driven text to video, physical realism |
| Runway | creative control tools, editing generated clips, stylised work |
| Hailuo | expressive human motion at a low cost per clip |
| Higgsfield | camera move presets and character consistency features, built on top of several models |

When unsure, draft cheap on a faster model, then generate the final clip on the strongest one.

## Output format

Hand back exactly this shape, nothing extra:

```
Mode: <animate | text | talk | sequence | finish>
Defaults: <duration>, <aspect ratio>, <model>, <camera move>, <speed>

Prompt:
<the prompt, ready to paste>

Hold: <what must stay unchanged>
Script (talk mode only): "<line>" (<word count> words, about <seconds> seconds)
Shots (sequence mode only):
1. <duration> | <framing> | <prompt>
2. ...
Next step: <one line, for example "Generate a 5 second draft, then check the hands">
```

## Worked example

**Input:** A still of a woman in a sunlit kitchen holding a jar of granola toward the camera. "Make this into a short UGC style clip for a reel."

**Thinking:** Still attached, no dialogue given, one beat. Mode is animate. The frame is already built, so describe motion only. One action: she tilts the jar and shakes it. One camera move: handheld, with a slight push in. Physics: the granola shifts inside the jar. Hold: her face and the label.

**Output:**

```
Mode: animate
Defaults: 5 seconds, 9:16, Kling, handheld with a slight push in, real speed

Prompt:
She tilts the jar toward the lens and gives it two small shakes, then smiles and brings it back to rest by her chest. Handheld phone camera drifts slightly closer as she moves, with gentle natural sway. Real time speed, the granola shifts and rattles inside the glass, sunlight catches the lid.

Hold: same face and hair throughout, jar label stays readable and unchanged, kitchen background stays still.
Next step: Generate a 5 second draft, check the label in the last frame before upscaling.
```

**If they want her to speak too,** switch to talk mode:

```
Mode: talk
Defaults: 6 seconds, 9:16, Veo, static with a very slow push in, real speed

Prompt:
Medium close up. She holds the jar near her face, looks into the lens and speaks in a relaxed, friendly tone, giving the jar one small shake on the last word. Camera stays steady with a very slow push in. Natural window light, soft kitchen sounds in the background.

Hold: same face throughout, mouth clear of the jar, label facing camera.
Script: "Okay, this is the only granola I actually finish. Every single time." (12 words, about 5 seconds)
Next step: Generate, then check mouth sync on the word "finish".
```

More examples for every common format are in `references/prompt_examples.md`.

## Never do

1. Never describe the contents of the still when animating it. Motion only.
2. Never stack several actions or several camera moves in one short clip.
3. Never leave the camera unspecified. Say "locked off" if it should not move.
4. Never ask for slow motion unless the shot is meant to be slow motion.
5. Never write more words than the clip can hold. Count them.
6. Never put fast motion on a face in close up, or a full turn away and back.
7. Never let a product label or logo carry the shot while it moves fast. Keep it steady or add it in post.
8. Never change wardrobe, light or time of day between shots of the same scene by accident.
9. Never run a paid generation without the user asking for it.
10. Never make a clip that impersonates a real person, uses someone's likeness without consent, or presents generated footage as a real event or a real customer review.
