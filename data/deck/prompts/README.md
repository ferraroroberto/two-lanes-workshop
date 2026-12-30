# Illustration prompts

One prompt per image of the deck's illustration set, written in English. The images are generated locally through the local LLM hub's image endpoint (`POST /v1/images/generations`), never by a direct call to the engine behind it.

## Files

| File | Image | Slide |
|---|---|---|
| `step-01.md` to `step-03.md` | `step-01.png` to `step-03.png` | Day 1 steps 1 to 3 |
| `step-04.md` to `step-07.md` | `step-04.png` to `step-07.png` | Day 180 steps 4 to 7 |
| `fast-forward.md` | `fast-forward.png` | The fast-forward and where the aged apps came from |

Each file has a **Scene** (what the picture shows), then **Lane A** and **Lane B** (what each crew does in it). The scene comes from the step's `data/steps/0N/slide.json` and `change-request.en.md`.

## Assembling the prompt

Send, in this order:

1. **The shared style:** flat, friendly editorial illustration; soft warm light; clean shapes and gentle shadows; one continuous, seamless plain warm-pink background (`#ffe3dc`) with no divider line and one shared floor, and empty space so slide text can sit on top; 16:9 composition; no text, no letters, no numbers, no logos; all tools plain and unbranded, with no stickers or labels; clocks have plain tick marks and no numerals; every crew member wears the colour of their own half.
2. **Lane A, the left side of one shared room:** "a crew of" the description in [crew.md](crew.md), "in claret red with claret hard hats, improvising", then the file's **Scene** and **Lane A** lines.
3. **Lane B, the right side of the same room:** "a crew of" the same description, "in teal with teal hard hats, organised", then the **Lane B** line (and **Both crews**, where a file has it).

The scene lines describe only what can be seen, never a rule or a sentence a caption could say: the model prints such a sentence into the picture as lettering.

## Generating

- Model `flux2_klein` for the finals as well as the drafts: the crew was picked from its drafts, and it keeps each crew's colour and the lane contrast where `flux1_local` turned hats yellow and mixed the lanes. Models load on demand; never restart the hub, and if a model will not load, report the exact error.
- Size `4k` (3840×2160, sampled at 1920×1088 then upscaled by the hub) for a final image; `widescreen` (1344×768) for a quick try.
- The hub takes no seed, so each call is a new draw. Generate a few, keep the one with the right colours and no lettering, and discard the rest.
- Save the final file as `data/deck/assets/step-0N.png` (or `fast-forward.png`) after reducing it to a 256-colour PNG (about 1 to 2 MB instead of 10 MB or more), which keeps the flat colours of these pictures.

## Rules for every image

- Original: nothing that resembles an existing character or brand; discard any draft that does. Each final image passes a rights check before it is committed.
- No text artifacts: a draft with letters, digits or sign-like marks is regenerated, not retouched.
- The picture shows the step's theme and the lane contrast, and nothing about which Day 180 step is the control or how any step is expected to turn out; that stays in the facilitator's sealed material until the room has predicted.
