# Realism checklist

Use this when an image looks fake. Find the symptom, apply the fix, change nothing else, and run
a new batch.

| What you see | Likely cause | Fix to add to the prompt |
|---|---|---|
| Waxy, airbrushed skin | No texture words, or gloss words like "perfect" or "flawless" | Remove gloss words. Add "visible pores, fine facial hair, slight redness around the nose, uneven skin tone" |
| Everyone looks like a model | No specific features | Add one or two distinctive traits: a crooked tooth, a scar, asymmetric eyebrows, a mole |
| Flat, shadowless light | Light not described | Name one source, its side and its quality: "hard sun from the right" or "soft window light from the left" |
| Glowing, studio look on a casual photo | Camera register not set | Say "casual phone photo" first, add "natural processing, mild noise" |
| Background too clean | Setting too vague | Name three or four ordinary objects that belong in the room, and one bit of mess |
| Stiff, posed body | No action | Give a frozen moment: mid step, mid laugh, reaching for something |
| Product looks like a 3D render | No wear, no contact shadow | Add a small scuff or crease, a contact shadow, dust or fingerprints |
| Colours too saturated | No grade | Add a plain grade: "muted, slightly cool" or "warm, low contrast" |
| Too sharp everywhere | No depth or lens | Add a focal length and "shallow depth of field" or "background softly out of focus" |
| Hands or text broken | Model weakness | Hide hands partly (in pockets, holding an object), keep text short or remove it, then regenerate in batches |
| Face changes between images | Face redescribed each time | Use a reference sheet and write "the same person from the reference image" instead of a new description |

## Quick realism pass

Before sending any photoreal prompt, check these five things.

1. The register is named: phone photo or camera photo.
2. Light has a source and a direction.
3. Skin or surface texture is described.
4. There are at least three small imperfections.
5. No gloss words remain.
