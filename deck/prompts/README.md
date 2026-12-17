# Illustration prompts

One prompt per image of the deck's illustration set, written in English. The images are generated locally through the local LLM hub's image endpoint (`POST /v1/images/generations`), never by a direct call to the engine behind it.

## Files

| File | Image | Slide |
|---|---|---|
| `step-01.md` to `step-03.md` | `step-01.png` to `step-03.png` | Day 1 steps 1 to 3 |
| `step-04.md` to `step-07.md` | `step-04.png` to `step-07.png` | Day 180 steps 4 to 7 |
| `fast-forward.md` | `fast-forward.png` | The fast-forward and where the aged apps came from |

Each file has a **Scene** (what the picture shows), then **Lane A** and **Lane B** (what each crew does in it). The scene comes from the step's `steps/0N/slide.json` and `change-request.en.md`.

## Assembling the prompt

Send, in this order: the shared style, the crew description, the scene, the two lane lines.

**Shared style:** flat, friendly editorial illustration; soft warm light; clean shapes and gentle shadows; a plain warm-pink background (`#ffe3dc`) with empty space so slide text can sit on top; 16:9 composition; no text, no letters, no numbers, no logos in the image.

**The two crews:** an original crew of small builders, the same design in both lanes. Lane A's crew wears claret, lane B's wears teal. Lane A improvises (tape, ladders on ladders, piles of tools, one crew member asleep on autopilot). Lane B is organised (a checklist, a blueprint, a gate, a labelled shelf). The design itself is set from the owner's pick of the concept drafts.

**Composition:** lane A on the left half, lane B on the right half, the same kind of desk or workbench in both, so the contrast is the only difference.

## Generating

- Model `flux1_local` for the final images, `flux2_klein` for quick drafts. Both load on demand; never restart the hub, and if a model will not load, report the exact error.
- Size `widescreen` (1344×768, native) for a draft; `4k` (3840×2160, sampled at 1920×1088 then upscaled by the hub) for a final image.
- Save the final file as `deck/assets/step-0N.png` (or `fast-forward.png`).

## Rules for every image

- Original: nothing that resembles an existing character or brand; discard any draft that does. Each final image passes a rights check before it is committed.
- No text artifacts: a draft with letters, digits or sign-like marks is regenerated, not retouched.
- The picture shows the step's theme and the lane contrast, and nothing about which Day 180 step is the control or how any step is expected to turn out; that stays in the facilitator's sealed material until the room has predicted.
