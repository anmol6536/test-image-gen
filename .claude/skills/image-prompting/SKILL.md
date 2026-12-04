---
name: image-prompting
description: How to write prompts that get the intended picture out of FLUX.3 Image Klein through the `imagegen` CLI in this repo, and how to fix a prompt when the picture comes out wrong. Use this whenever you write, rewrite, review or debug an image-generation prompt here, whether it's one `--prompt`, a `prompt.md` batch of many images, prompts for a website, app or marketing set, or an image that "doesn't look right". Use it even if the user just says "make some images of X" or "add prompts for Y" without mentioning prompting.
---

# Writing image prompts for FLUX.3 Image Klein

The model draws what the caption literally says. It does not know what you meant, what the image is
for, or which details matter most. A good prompt is a description of a photograph (or illustration)
that already exists: concrete, positioned, and free of opinions.

## 1. Pick the mode first: it changes how much you write

`imagegen` runs a 9B **prompt upsampler** by default. It rewrites your text into the long caption style
the image model was trained on, then generates from that.

| Mode | You write | Use when |
|---|---|---|
| Upsampler on (default, ~35 s/image) | The *content*: every subject, count, pose, layout and style decision that matters, in 1–4 sentences | Most work. It fills in plausible detail you didn't care about. |
| `--no-upsample` (~6 s/image) | The *full caption* yourself, 100–350 words, in the trained style (section 3) | Fast iteration, or when the upsampler keeps changing something you specified |

The upsampler keeps every explicit subject, attribute, count, position and style cue, and decides
everything you left open. So: **anything you care about, state; anything you don't, leave out**. Don't pad
the prompt with filler hoping for quality: it adds nothing, and vague filler gets turned into concrete
details you didn't choose.

After a run, `out/<uuid>.json` holds `upsampled_prompt`: the exact caption the image model saw. When an
image is wrong, read it before rewriting anything (section 5).

## 2. What goes into the prompt

Write it in this order. The model was trained on captions ordered this way, and it helps you notice
what's missing.

1. **Medium and style.** Without a style the model makes a photograph. Say it outright:
   "Full-color outdoor photograph", "Studio photograph", "Close-up photograph", "Flat vector illustration",
   "Watercolor painting". Only use "photorealistic" for 3D renders; for photos, say "photograph".
2. **Scene and setting.** Where, what time of day *as lighting* ("low sun from frame-left, long shadows"),
   the season, the weather.
3. **Camera.** Viewpoint and framing: "overhead", "eye-level", "wide shot", "close-up of hands".
   Add lens and optics words (depth of field, bokeh, 35mm) only when you actually want that effect.
   They are not quality boosters.
4. **Subjects, with concrete facts.** Colors, materials, clothing, state ("a rolled cork mat leaning on
   the chair"). For every person in focus: age range, gender, ethnicity, skin tone, hair, clothing.
   If you skip this, the model picks a default, and a set of 20 images ends up looking like the same person.
5. **Layout in frame-relative terms.** "On the left…", "In the foreground…", "In the background…",
   plus relations: holds, faces, behind, beside.
6. **Background last, briefly.** About a sixth of the prompt. Far-away things are shapes and colors,
   not identities or readable signs.

### Turn moods and adjectives into things a camera can see

The model can't draw "welcoming", "calm", "premium", "energetic" or "stunning". It can draw what makes
a scene feel that way. Replace judgment words with physical facts:

| Instead of | Write |
|---|---|
| calm, serene mood | eyes closed, shoulders relaxed, soft overcast light, an empty uncluttered room |
| energetic | mid-movement, one foot lifting off the mat, slight motion blur on the trailing hand |
| welcoming studio | the door open toward the camera, morning light on a light oak floor, mats laid out ready |
| high quality, 8k, masterpiece | (delete: it does nothing) |
| beautiful woman | a woman in her thirties with brown skin, curly black hair tied back, a rust tank top |

Also leave out sales words ("best-in-class", "premium", "luxury") and summary sentences about the
mood at the end. Say what *is* there rather than what isn't: "a bare white wall" works better than "no clutter".

## 3. Writing the full caption yourself (`--no-upsample`)

Match the trained caption style:

- One continuous paragraph. No lists, headings, quotes around the whole thing, or "this image shows".
- Open with the medium: "Full-color indoor photograph, …".
- Be definite. No "perhaps", "maybe", "seems to", and never offer alternatives ("a cat or a dog").
- Describe up to about ten instances one by one. Beyond that, give the exact count and arrangement
  ("three rows of five mats").
- 100–350 words. Longer only for genuinely complex scenes.

## 4. Things this model gets wrong, and the workaround

These were observed on this setup. Plan around them instead of hoping.

- **Named technical poses, moves and jargon** ("crow pose", "chaturanga", "a kip-up"). The model, and
  the upsampler, may not know the body position, so you get something nearby. Describe the geometry:
  instead of "crow pose", write "balancing on both hands with arms bent, knees resting on the backs of
  the upper arms, both feet lifted off the floor, gaze slightly forward". Keep the name too if you like,
  but the description is what does the work.
- **Counts above ~5.** "Eight people" came out as seven. When the exact number matters, keep it small,
  give an arrangement ("two rows of three"), or check the result and regenerate. If it doesn't matter,
  say "a small group".
- **Fine layout requests in busy scenes.** "Open sky on the left for headline text" put the sky across
  the top instead. Get negative space from the canvas and composition: a wide canvas
  (`size: 1536x864`), subjects "in the lower third" or "frame-right", and a large single-color area
  named as a thing ("a plain pale sky fills the upper half").
- **Readable text.** It's rendered only when you quote it exactly: `a sign reading "OPEN"`. Put every
  piece of text in double quotes and give its color and placement. For UI screens, either quote the
  real labels or say "abstract colored blocks, no readable text". Otherwise you get gibberish.
- **Brands, logos, real people.** Don't name them unless the user explicitly asks for that specific
  thing; the model will invent fake logos. Describe the object generically.

## 5. When an image comes out wrong: debug, don't pile on words

1. Look at the image, then read `upsampled_prompt` in its `.json`. Decide which one went wrong:
   - **The caption is wrong** (the upsampler misread or dropped something): make that point more
     explicit in your prompt, or switch to `--no-upsample` and write the caption yourself.
   - **The caption is right but the image ignores it**: the model can't do it from words alone. Rephrase
     as geometry, simplify the scene, reduce the count, or pick a composition that avoids it.
2. Change one thing at a time and rerun with the same `--seed`, so the difference comes from your
   edit and not from chance.
3. Generate 2–4 candidates (`-n 4`) for anything that matters. A single sample tells you little about
   whether a prompt works.

## 6. Sizes and batch files

- Width and height must be multiples of 16. Common choices: `1024x1024` (cards, avatars),
  `1536x864` (16:9 heroes and banners), `864x1536` (9:16 phone and stories), `1216x912` (4:3).
  Pick the shape before writing: a wide canvas spreads the scene sideways, a tall one stacks it.
- For several images, write a `prompt.md` and run `imagegen --prompts-md prompt.md`. The model loads
  once, and the file itself is uploaded to S3 with the images:

  ```markdown
  ## 03 Category: Vinyasa flow
  size: 1024x1024
  Full-color indoor photograph, eye-level, of a woman in her thirties with brown skin and a low black
  bun, in a rust tank top and charcoal leggings, stepping from downward dog into a low lunge on a sage
  mat; her right foot lands between her hands, slight motion blur on the trailing left leg. Morning light
  from tall windows on frame-left lights a warm oak floor; in the background, blurred rolled mats on a shelf.
  ```

  Each `## ` heading is one image (its title is recorded in the `.json` as `source`). The optional
  `size:` line sets the canvas, and every other line is the prompt.
- **For a set** (a website, a campaign), decide the shared elements once (palette, light, lens,
  styling, the range of people) and repeat them in every prompt. Each image is generated on its own,
  so consistency only exists if every prompt states it.

## Before you hand over prompts, check

- Does every prompt open with a medium, and are all the moods translated into things a camera can see?
- Is every person in focus described (age, ethnicity, skin tone, hair, clothing)? Do the people vary
  across the set?
- Are poses, actions and anything technical described as geometry, not just named?
- Are counts small or arranged, and is any text in the image quoted exactly?
- Is the size right for where the image will be used?
