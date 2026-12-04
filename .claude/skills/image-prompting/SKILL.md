---
name: image-prompting
description: How to write long, fully specified, photorealistic image prompts for FLUX.3 Image Klein through the `imagegen` CLI in this repo, so results read as real photographs and not as AI images. Covers planning the shot, camera and lens, lighting, the space, people (anatomy, skin, pose), composition and spacing, avoiding the AI look without a negative prompt, and debugging a bad image. Use this whenever you write, rewrite, review or debug an image prompt here (one `--prompt`, a `prompt.md` batch, images for a website, app or campaign) or when an image "looks fake", even if the user only says "make some images of X".
---

# Writing photorealistic prompts for FLUX.3 Image Klein

**The standard:** every image should pass as a real photograph taken by a skilled photographer, in a
real place, of real people. A viewer should never think "AI". Prompts here are long and fully specified.
A one-sentence prompt is never acceptable, because every detail you leave out gets filled with the
model's default, and the defaults are exactly what makes images look generated: smooth skin, perfect
symmetry, glowing light, spotless rooms, stock-photo smiles.

**Choose every detail on purpose.** Each choice (lens, light direction, what's on the shelf, what someone
is wearing) should have a reason that comes from what the image is for and the moment it captures. Don't
add details just because a template has a slot, and don't reuse the same lens and light for every image.
If you can't say why a detail is there, decide it properly or cut it.

## 1. Plan the shot before writing a word

Answer these first, in a short note to yourself. The prompt is built from the answers.

1. **Purpose and crop.** Where will it be used: a 16:9 hero with headline space, a square card, a 9:16
   phone screen? What must the viewer understand in one second? This sets the canvas (section 9)
   and where the empty space goes.
2. **The moment.** A real photo captures one instant: who is doing what, just before or after what.
   "Students settling onto their mats three minutes before class starts" is a moment; "a yoga class"
   is not.
3. **The photographer.** Where they stand, how high the camera is, how far they are from the subject,
   and which lens they chose, *because of* the moment and the space (section 3).
4. **The light that is really there.** Name its actual sources in this space at this time of day
   (section 4).
5. **What makes it real.** Two or three ordinary, unglamorous specifics that belong in this exact place
   (section 7).

## 2. Write the prompt in this order

This is the caption order the model was trained on. Write one continuous paragraph in plain declarative
sentences, typically **200–400 words**. No bullet points, no "this image shows", no hedging ("perhaps",
"seems"), no alternatives ("a cat or a dog").

1. Medium and genre → 2. camera, lens, exposure and viewpoint → 3. lighting → 4. the space →
5. people and subjects → 6. composition and spacing → 7. color and finish → 8. the realism details,
woven through all of the above.

Open with the medium convention: "Full-color candid documentary photograph, …", "Full-color editorial
interior photograph, …", "Close-up photograph, …". Use the word *photograph*, never "photorealistic",
"hyperrealistic", "render" or "CGI". Those describe renders, and you'll get a render.

## 3. Camera and lens: a real photographer's choices

Always state the focal length, aperture, camera height, distance to subject and focus point, and pick each
one for a reason:

| Situation | Typical choice | Why |
|---|---|---|
| Whole room, architecture, a group in its space | 24–35mm, f/5.6–f/8, chest height, level camera, verticals kept straight | Shows the space without fisheye distortion; deep focus keeps the room readable |
| Natural "being there" view of people | 35–50mm, f/2.8–f/4, eye level, 2–4 m away | Matches human perspective; background soft but recognisable |
| Single-person portrait | 85mm, f/2–f/2.8, eye level, 1.5–2.5 m away | Flattering proportions; face sharp, background melts |
| Hands, props, texture details | 100mm macro, f/4–f/5.6, 30–50 cm away | True-to-life close detail without distortion |
| Overhead flat lay | 50mm straight down from 1.5 m, f/8 | Even focus across the surface |

Also state:
- **Where the focus falls**: "focus on her eyes; the student behind her is softly out of focus".
- **Motion**, if any: "1/250 s freezes the movement" or "1/30 s leaves a slight blur on the swinging arm".
- **Camera height and tilt**: low angles exaggerate, high angles shrink. Say "eye level" unless there's
  a reason not to.

Don't name camera or lens brands. Describe the result: "full-frame camera, 50mm prime lens at f/2".

## 4. Lighting: one real, motivated light, described completely

AI images give themselves away with light that comes from nowhere: glowing edges, every face evenly lit,
a sunset behind *and* soft light in front. Describe light the way a gaffer would:

- **Source**: what physically produces it (a north-facing window, low sun through a doorway,
  overhead warm pendants, overcast sky).
- **Direction relative to the frame**: from frame-left, from behind the camera, from above and behind
  the subject.
- **Quality**: hard (crisp-edged shadows, direct sun) or soft (gradual shadow edges, overcast,
  large window).
- **Color temperature**: warm 2700–3200 K tungsten, neutral 5000–5600 K daylight, cool 6500 K+ shade
  or overcast, and say what happens where they mix.
- **Where shadows fall and how dark they get**: the side of the face away from the window is a stop
  darker; mats cast short shadows to frame-right.
- **Fill**: what lifts the shadows, if anything (a white wall bouncing light, the light floor).
- **Contrast**: highlights that slightly clip in the window frame are realistic; shadows that keep detail
  everywhere look processed.

Keep all of it consistent: one main light direction, so every shadow in the scene agrees.

## 5. The space: describe it like a location scout

A vague room ("a bright studio") gets the model's generic showroom. Specify:
- **Architecture and size**: the room's approximate dimensions, ceiling height, window number, size
  and position, door, columns, beams.
- **Materials and surfaces**: floor (wide oak boards with a matte finish, worn pale where people walk),
  walls (lime-washed plaster with hairline cracks near the ceiling), fixtures.
- **Objects with positions**: what's on the left wall, the back wall and the floor, and where each item
  sits relative to the others and to the people.
- **Depth planes**: what's in the foreground, the midground and the background, each one described.
- **Wear and use**: the space has been used today (section 7).
- **Frame edges**: what's cut off at each edge, so the image reads as a photo of a real, larger place.

## 6. People: anatomically correct, specific and real

"Perfect" here means anatomically correct and completely believable, not airbrushed. For **every person
in focus**, describe:

- **Who**: approximate age, gender, ethnicity, skin tone (precise: "light olive", "deep brown with warm
  undertones"), build and height relative to the others.
- **Face**: features in plain terms (wide jaw, prominent nose bridge, a slightly crooked front tooth),
  and the expression as muscle position ("the corners of her mouth lifted slightly, eyes narrowed,
  mid-laugh"), not as an emotion word.
- **Skin**: real texture: visible pores on the nose and cheeks, fine lines at the eyes, light freckles,
  slight redness on the cheeks after exercise, a faint dampness at the hairline, faint fine hair
  on forearms in backlight. Skin is never uniform.
- **Hair**: color, texture, how it's styled, and its imperfections (flyaways caught in the window
  light, a few strands stuck to the temple).
- **Body and pose, joint by joint**: where each hand is and what it touches ("right palm flat on the mat,
  fingers spread"), the arms, legs and feet, weight distribution, and gaze direction. Describe yoga poses
  and other technical positions as geometry; the model doesn't reliably know pose names (section 10).
- **Hands**: always say what each visible hand is doing. A hand with a clear job (gripping a strap,
  resting flat on a knee) renders correctly; an undescribed hand is where extra or merged fingers appear.
- **Clothing**: fabric, fit, color, condition: "a faded charcoal cotton T-shirt, collar slightly
  stretched, creased at the elbows"; "high-waisted rust leggings pilled at the inner thigh".
- **Behavior**: most people in a real photo are not looking at the camera or posing. Show them doing
  something, mid-action, unaware.

**When the brief calls for attractive or model-like people** (avatars, fashion, campaign faces), that's a
deliberate casting choice: honor it, and don't fill the face with blemishes, scars and moles to look
"real". Words like "beautiful" or "gorgeous" do nothing (the upsampler deletes them), so describe the
looks concretely: balanced, symmetrical features, defined cheekbones and jawline, full groomed brows,
clear bright eyes with long lashes, healthy glossy hair, subtle natural makeup (a little mascara, a
natural lip tint). Keep the photograph honest: clear, even skin *with fine natural pores*, a soft glow
rather than shine, and real hair texture. Attractive is the goal; airbrushed is the failure. Also avoid
details that add age (under-eye darkness, fine lines) when the brief gives a young age range.

For groups, give people different ages, body types, ethnicities and skin tones, and keep the number of
in-focus people small (up to about five described individually). Anyone beyond that is in the background:
out of focus and described as shapes and colors.

## 7. Removing the AI look (there is no negative prompt)

This model (the distilled FLUX.3 Klein) has **no negative prompt**. Writing "no plastic skin" can actually
bring plastic skin in, because the model reads the words. Instead, describe the real thing that
displaces the fake one:

| AI tell | Write this instead |
|---|---|
| Smooth, plastic, airbrushed skin | visible pores, uneven tone, fine lines, small blemishes, matte skin with a faint dampness at the hairline |
| Oversaturated colors, HDR glow, halos | natural muted colors, highlights that roll off softly, deep shadows that stay dark |
| Glowing rim light on everyone, light from nowhere | one named light source with a consistent direction; the far side of each face falls into shadow |
| Spotless showroom spaces | scuffs on the floor, a water bottle with a condensation ring, a hoodie dropped over a bench, dust in the light beam |
| Symmetric, model-perfect faces, perfect white teeth | ordinary faces with specific features, natural teeth, asymmetric expressions |
| Everyone smiling at the camera | candid: gazes elsewhere, mid-movement, conversation, concentration |
| Everything uniformly sharp, or blurred everywhere | a single focus plane and a physically plausible falloff for the stated aperture |
| Mangled hands, merged limbs | each visible hand given a clear job; limbs not overlapping between people |
| Garbled signs, logos and text | no signage in frame, or exact text in double quotes |
| Floating objects, missing contact | objects resting on surfaces with contact shadows; feet planted, weight visible |
| Digital clean finish | fine, even film-like grain, slight lens vignetting at the corners, true-to-life white balance |

**Words to never use**: perfect, flawless, stunning, beautiful, gorgeous, cinematic, epic, masterpiece,
8k, ultra-detailed, hyperrealistic, photorealistic, award-winning, glowing, dreamy, ethereal. They pull the
image toward the polished, generated look. Say what's physically there instead.

## 8. Composition and spacing

- Place the main subject with frame-relative positions: "on the right third", "in the lower half".
- Give real distances: "the two women are about 1.5 m apart", "the mats are spaced a hand's width apart".
- State headroom and empty space deliberately, and name the empty area as a thing ("a plain pale plaster
  wall fills the left half of the frame") instead of asking for "space for text".
- Mention overlaps and occlusion: who stands in front of whom.
- For horizon and architecture, say where the horizon line sits and that verticals are straight.

## 9. Canvas, mode and running it

- **Sizes** (multiples of 16): `1536x864` (16:9 hero), `1024x1024` (card), `864x1536` (9:16 phone),
  `1216x912` (4:3). Decide this in step 1; a wide canvas spreads the scene sideways, a tall one stacks it.
- **Upsampler on (default)** keeps every explicit detail and fills gaps. With a fully specified prompt
  there are few gaps, but it may rephrase or add details of its own. **`--no-upsample`** sends your exact
  paragraph and runs about 6× faster. For a new set, generate the first two or three prompts both ways with
  the same `--seed` and keep whichever looks more real.
- **Batches**: write a `prompt.md` and run `imagegen --prompts-md prompt.md`. Each `## ` heading is one
  image, an optional `size: WxH` line sets the canvas, and the paragraph below it is the prompt. The model
  loads once, and the file itself is uploaded to S3 with the images.
- **Sets**: decide the shared look once (light quality, color temperature, lens range, grade, wardrobe
  palette) and write it into every prompt. Each image is generated separately, so consistency only
  happens if every prompt states it.

## 10. Known limits of this model (observed here)

- **Body positions: how well they render depends on the pose, not on how well you describe it.** In the
  prompt-2 test (10 poses, each described joint by joint, captions checked and correct):

  | Renders correctly | Close, but off | Fails even with a correct caption |
  |---|---|---|
  | Warrior II, dancer's pose, downward dog | tree (foot slid down to the calf; prayer hands became crossed hands), triangle (became a side stretch), boat (legs too steep), side plank (hips sag) | crow (arm balance became all fours), pigeon (became cross-legged), camel (barely arched) |

  Standing poses with the limbs spread apart work. Floor poses, folded legs, arm balances and deep
  backbends usually don't. **The fix that works is a pose reference photo**: with a licensed photo of
  crow pose passed via `--image`, 4 of 4 candidates rendered the real pose (words alone: 0 of 1). Write the
  prompt as "Create a photograph of a different person in a different place, taking only the body
  position from the person in the first image: …", list what does *not* carry over (face, skin, tattoos,
  clothing, location), then describe everything new in full. Expect about 60 s per image instead of 25,
  and expect the reference's camera angle to come through (a floor-level angle drifted up toward the
  reference's). Only use photos the user has rights to; a stock preview with a watermark is not
  licensed, and its watermark can leak into the output. Other options: generate 4 candidates and pick
  the best (`-n 4`); choose a renderable moment
  instead (the setup or transition into the pose); or pick a different pose that serves the same
  purpose. Tell the user plainly which poses didn't render. Don't pass off a near-miss as the pose.
- **Named poses and jargon** ("crow pose", "chaturanga"): always describe the geometry as well,
  e.g. "balancing on both hands with elbows bent, knees resting on the backs of the upper arms, both feet
  lifted off the floor". It's necessary but, per the table above, not sufficient.
- **The upsampler can add contradictions.** For camel pose it added "shins vertical" next to "thighs
  vertical", which can't both be true while kneeling. Read the caption in the `.json` for every failed image.
- **Sweat and moisture words get exaggerated.** "A light sheen of sweat" produced oily, glistening skin,
  which looks fake. Use "a faint dampness at the hairline" or leave it out. "Just after rain" produced
  rain falling; if you want it stopped, say "the rain has stopped, no drops are falling".
- **Exact counts above ~5** drift (8 requested, 7 rendered). Arrange them ("two rows of three") or keep
  extras in the soft background.
- **Framing and placement from words alone are unreliable; use layout boxes.** Asked for a small head in
  the central half with empty margins, the model gave tight close-ups in 15 of 15 attempts, with or
  without a reference photo, even though the caption kept the instruction word for word. Layout boxes fixed
  it immediately (2 of 2). Add a `boxes:` line under `size:` in a prompts-md section, or use `--boxes`:
  `boxes: [{"id":"woman_1","bbox":[0.25,0.25,1,0.75],"desc":"her head, shoulders and upper chest"},{"id":"head_1","bbox":[0.25,0.37,0.62,0.63],"desc":"her whole head with background above it"}]`
  Coordinates are 0-1, `[y_min, x_min, y_max, x_max]` from the top-left. Boxes need the upsampler
  (not with `--no-upsample`). A smaller subject means fewer pixels on the face, so raise the canvas size
  if the face must hold up large.
- **Placement in busy scenes** is loose ("sky on the left" came out as sky across the top). Use the
  canvas shape and a named empty area (section 8).
- **Named light equipment gets drawn into the picture.** "A softbox on frame-right" put a softbox inside the
  frame in 7 of 16 studio portraits, because "frame-right" places it in the frame. Put every light,
  reflector and flag *outside the frame relative to the camera*: "a large softbox outside the frame on the
  camera's left". For studio backdrops, add "the seamless paper fills the entire frame from edge to edge".
  Use frame-left and frame-right only for things that should be visible.
- **Text** renders only when quoted exactly. Prefer frames without signage.
- **Brands, logos, real people**: don't name them; the model invents fake logos.

## 11. Worked example (about 330 words)

```markdown
## 04 Category: Hatha for beginners
size: 1216x912
Full-color candid documentary photograph inside a small neighbourhood yoga studio on a weekday morning,
taken with a full-frame camera and a 35mm prime lens at f/2.8 and 1/200 s from chest height about three
metres from the subjects, camera level, focus on the student's face. Soft daylight comes from two tall
north-facing windows on frame-left, about 5500 K, falling across the room so the left side of each face is
lit and the right side drops about one stop into shadow; the pale plaster wall on frame-right bounces a
little fill back. The room is roughly six by eight metres with a three-metre ceiling, wide oak floorboards
in a matte finish worn lighter along the walking path to the door, and lime-washed walls with a hairline
crack running up from one window corner. In the centre-right of the frame a South Asian woman in her
mid-fifties with medium brown skin, a soft round face, fine lines at the eyes and greying black hair in a
low bun stands in mountain pose on a faded sage mat, feet hip-width apart, arms by her sides, wearing a loose
navy cotton T-shirt creased at the waist and black leggings pilled at the knees. Beside her on frame-left,
the teacher, a white man in his early forties with fair, slightly ruddy skin, close-cropped light brown hair
and stubble, wearing a grey long-sleeve top with pushed-up sleeves, rests the fingertips of his right hand
lightly on her left shoulder blade while his left hand gestures toward her lower back; he is mid-sentence,
looking at her posture, and she looks straight ahead with her lips pressed together in concentration.
Behind them, softly out of focus, two more students unroll mats and a stack of cork blocks leans against the
wall beside a steel water bottle with a wet ring under it. Natural muted colors, fine even grain, faint
vignetting in the corners, and visible skin texture on both faces.
```

## 12. Review every image like a photo editor

Look at each result at full size before accepting it, and check it in this order: hands (finger count,
joints, grip), faces (eyes aligned, catchlights consistent with the light source, teeth, ears), skin
texture, places where limbs meet bodies and objects, shadow directions agreeing, reflections, edges of
hair against the background, background people, and any text. If something fails:

1. Read `upsampled_prompt` in the image's `.json` to see what the model actually received. If the
   caption is wrong, make that part more explicit or use `--no-upsample`. If the caption is right but the
   image isn't, the model can't do it from those words: rephrase as geometry, reduce the people or
   overlap, or recompose.
2. Change one thing at a time and rerun with the same `--seed`.
3. For anything important, generate 3–4 candidates (`-n 4`) and choose. One sample proves nothing.
