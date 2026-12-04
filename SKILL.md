---
name: make-claude-animations
description: Create and edit short anime-style videos, 13 seconds by default, by writing animation code that renders to MP4, and teach the user how it is done. Use this skill whenever someone asks for an anime video, anime-style animation, animated short, anime intro or opening, AMV-like clip, character animation, "make my idea move", ideas or storyboards for an anime clip, prompts for an AI video generator in anime style, or wants to trim, caption, retime, score, join or reformat such a clip, even if they never say the word "skill" or "animation".
---

# Make Claude Animations

Make a 13-second anime-style short that the user can watch, understand and change.

## Contents
1. What this skill can and cannot do
2. Pick the mode
3. The workflow
4. Ideation
5. The 13-second structure
6. Storyboard
7. Anime craft
8. Building the project file
9. Review before the full render
10. Sound
11. Editing
12. Teaching while making
13. External AI video generators
14. Originality and safety
15. Troubleshooting

## 1. What this skill can and cannot do

Claude has no built-in video generation model. The video here is **authored by AI as code**: you design the story and shots, write drawing functions in Python, and ffmpeg encodes the frames. Say this plainly when the user's wording ("AI video") suggests they expect a diffusion-model clip.

| Strong at | Weak at |
|---|---|
| Stylised 2D cel look, flat colour, clean line | Painterly or film-quality anime |
| Exact timing, exactly 13.00 s | Complex full-body motion, fights with contact |
| Consistent characters across every shot | Many detailed characters at once |
| Precise, repeatable edits ("make shot 3 slower") | Photorealism |
| Effects: speed lines, petals, glows, camera moves | Realistic voices (none are included) |

Design toward the strengths. Close-ups, eyes, hair, weather, light, silhouettes and typography look good. A running full-body sword fight does not; suggest a version that implies it (a drawn blade, a flash, the aftermath).

**Requirements:** Python 3.9+, `numpy`, `Pillow` (10.1+), and `ffmpeg`/`ffprobe` on PATH. `title` and `caption` editing need an ffmpeg built with libfreetype and libass. Check first:

```bash
python -c "import numpy, PIL; print(PIL.__version__)" && ffmpeg -version | head -1
```

All paths below are relative to this skill's folder. Keep the user's project files outside it.

## 2. Pick the mode

| The user says | Mode | Do |
|---|---|---|
| "Make me an anime video of ..." | **Make** | Sections 3 to 11. Do not stall on questions; choose and state your choices. |
| "I don't know what to make" | **Ideate** | Section 4, offer 3 concepts, recommend one. |
| "Change / cut / add captions / make vertical" | **Edit** | Section 11. Change only what was asked. |
| "Teach me how" | **Learn** | Section 12 and `references/lessons.md`. |
| "Give me a prompt for a video generator" | **Prompt** | Section 13. |

Ask at most one question before a first version, and only if the answer would change the whole piece (usually: whose story or what message). A finished draft gets better feedback than a questionnaire. Defaults: 13 s, 1280x720, 30 fps, original character, synthesized music, no dialogue audio.

## 3. The workflow

1. **Concept**: one sentence (section 4).
2. **Beats**: five moments with times (section 5).
3. **Storyboard**: a shot table (section 6).
4. **Project file**: copy `assets/example_project.py`, rewrite it (section 8).
5. **Check**: `python scripts/render.py my.py --check`
6. **Stills**: render the busiest moments and look at them (section 9).
7. **Render**: `python scripts/render.py my.py -o out/silent.mp4`
8. **Sound**: `music.py`, then `edit.py audio` (section 10).
9. **Verify**: `edit.py info` and `edit.py sheet`, look at the sheet.
10. **Deliver**: the MP4, a two-line summary, and two or three concrete changes the user could ask for.

Keep the project file. It is the editable source of the video; hand it over with the MP4.

## 4. Ideation

A 13-second film holds **one feeling and one change**. "A girl saves the world" is a series. "A girl decides to answer a call she has ignored" is 13 seconds.

### 4.1 The logline formula

> When **[small trigger]**, a **[character with one trait]** must **[one visible action]**, and we feel **[one emotion]**.

### 4.2 Generate before judging

Write at least eight loglines before picking. The first two are usually the most familiar. Force variety with this matrix: take one item from each column, then change columns.

| Genre | Trigger | Setting | Emotion | Visual hook |
|---|---|---|---|---|
| slice of life | a message arrives | rooftop at dusk | longing | petals reverse direction |
| magical girl | an object glows | last train | wonder | eyes change colour |
| mecha | an alarm | rainy bus stop | resolve | reflection moves first |
| sports | the final second | empty gym | triumph | sweat drop in slow motion |
| mystery | a clock stops | school corridor | unease | one shadow too many |
| comedy | a snack is gone | kitchen at night | outrage | thunder for a tiny problem |
| fantasy | a letter burns | lighthouse | hope | embers turn into birds |
| sci-fi | signal lost | orbital greenhouse | loneliness | a single new leaf |

### 4.3 Twisting a flat idea

- **Reverse** it: she is not waiting for the signal, she is sending it.
- **Shrink** it: not the end of the world, the last dumpling.
- **Switch witness**: tell it from the cat, the umbrella, the vending machine.
- **Withhold**: never show what she sees, only her eyes.
- **Rhyme**: the first and last frame match, with one detail changed.

### 4.4 Score and choose

Score each logline 1 to 5 on: readable with sound off, drawable with this engine, one clear change, surprising, matches the user's request. Take the highest total; drawable below 3 disqualifies.

Present three when the user is choosing: a safe one, a bold one, a funny or unexpected one. Each gets a title, logline, key image and mood, then your recommendation. See `references/idea-bank.md` for worked examples.

## 5. The 13-second structure

| Beat | Time | Job | Typical shot |
|---|---|---|---|
| 1 Hook | 0.0-3.0 | Place and mood | wide, slow camera |
| 2 Meet | 3.0-6.0 | Who, and what they notice | medium |
| 3 Spike | 6.0-7.8 | The turn, shortest and loudest | extreme close-up |
| 4 Answer | 7.8-11.2 | The decision or consequence | medium, strong motion |
| 5 Button | 11.2-13.0 | Title, punchline or echo | wide or text |

Rules that keep it watchable:
- 3 to 7 shots. Each at least 0.8 s, or the eye cannot read it.
- Frame counts must total exactly 390 at 30 fps. `--check` enforces this.
- Vary shot size between neighbours: wide, medium, close. Two similar sizes in a row look like a mistake.
- Put the biggest moment near the middle or two thirds, then give it room to land.
- Text on screen needs about 0.3 s per word, and never less than 1 s.

Other shapes: **comedy** (setup 5 s, beat of silence 2 s, punchline 3 s, reaction 3 s); **opening-style montage** (7 shots of 1.5 to 2 s cut on the music); **loop** (last frame equals first).

## 6. Storyboard

Write this table before any code. It is also what you show a user who wants to approve the plan.

| id | start | sec | size | what we see | camera | motion | effect | text/sound |
|---|---|---|---|---|---|---|---|---|
| s1_sky | 0.0 | 3.0 | wide | dusk, hills, sun | tilt down, zoom out | clouds drift | petals | fade in |
| s2_notice | 3.0 | 3.0 | medium | she looks up | slow push in | blink, head tilt | petals | |
| s3_eyes | 6.0 | 1.8 | extreme close | eyes snap open | shake | eyes widen | speed lines, sparkle | impact |
| s4_resolve | 7.8 | 3.4 | medium | she speaks, smiles | pull out | hair in wind, lip flap | fast petals | caption |
| s5_title | 11.2 | 1.8 | wide | title card | static | title pops | white flash | fade out |

Also fix a **character sheet** (name, hair, eye and outfit colours, one trait) and a **palette** (sky, ground, accent, line). Reuse them in every shot so the character stays the same person.

## 7. Anime craft

The look comes from economy: held drawings, strong poses, and effects that carry the energy.

**Limited animation.** Drawings change every 2 or 3 frames while the camera moves on every frame. Pass `on_twos(t)` to characters, raw `t` to `camera`. Animating everything at 30 fps looks like a puppet app.

**Holds.** A still face for half a second after a surprise is stronger than constant motion. Keep something alive during holds: hair, particles, a slow zoom.

**Anticipation, action, settle.** Before a big move, move slightly the opposite way; after it, overshoot and settle (`overshoot()`).

**Acting with the face.**
- Blink with `blink(t)`; a blink before looking somewhere reads as thought.
- Eyes lead, head follows about 0.2 s later.
- Lip flaps cycle three mouth shapes about 10 times a second. Exact lip sync is not needed. Close the mouth when the line ends.
- Brows carry most of the emotion; use the `expression` values.

**Impact.** For a big moment combine: cut to close-up, 1 to 2 frames of white, shake that decays within 0.4 s, speed lines, music hit. Use it once. A second impact halves the first.

**Camera.**
| Move | Feeling | Code idea |
|---|---|---|
| slow push in | attention, intimacy | `zoom=lerp(1.0, 1.1, t/dur)` |
| pull out | release, loneliness | `zoom=lerp(1.2, 1.0, p)` |
| tilt down from sky | arrival | animate `cy` |
| shake | shock | `shake=14*(1-seg(t, a, b))` |
| slight roll | unease | `roll=4` |

**Depth.** Draw sky, far layer, near layer, character, foreground particles. Move far layers less than near ones (parallax).

**Colour and light.** Choose one dominant hue per scene and one accent. Flat base plus one shade shape is cel shading; resist soft gradients on characters. `glow()` behind a subject separates it from the background.

**Composition.** Eyes on the upper third. Leave space in the direction the character looks. Keep captions in the bottom 100 px, inside the letterbox edge.

More recipes (rain, night, running, transitions, power-up, chibi gag): `references/anime-recipes.md`.

## 8. Building the project file

A project is a Python file with `FPS`, `DURATION` and `SHOTS`. Each shot function gets local time `t` and its length `dur`, and returns a new image.

```python
from engine import *            # or import names explicitly
from character import draw_character

FPS, DURATION = 30, 13.0

def hello(t, dur):
    img = gradient((40, 50, 120), (250, 180, 160))
    draw_character(img, 640, 330, 1.1, t=on_twos(t), expression="happy",
                   eye_open=blink(t), wind=.4)
    particles(img, t)
    return camera(img, zoom=lerp(1.0, 1.1, t / dur))

SHOTS = [("hello", 13.0, hello)]
```

Practical rules:
- Draw in 1280x720 stage coordinates; supersampling is automatic.
- Be deterministic: same `t`, same picture. Seed every `random.Random`. Otherwise re-rendering one shot will not match the rest.
- Order is paint order. Apply `camera` after the scene, then screen-fixed items (letterbox, captions, fades), so they do not zoom.
- Give shots stable, descriptive ids; `--only` uses them.
- Full API: `references/engine-api.md`.

**New characters.** Start by passing a `palette` to `draw_character`. For a different silhouette (short hair, glasses, hood, animal ears), copy `scripts/character.py` next to the project under a new name, edit it and import that. For creatures and mascots, build from ellipses and `shape()` curves: big head, large eyes, two highlights each, one dark outline colour.

## 9. Review before the full render

Rendering costs time, stills are cheap.

```bash
python scripts/render.py my.py --stills 1.5,4.8,7.2,9.2,11.8 -o out/x.mp4
```

Open every still and check:
- [ ] The subject is obvious within one second.
- [ ] No body part, hair or text is cut off unintentionally.
- [ ] No gap between parts that should touch; no layer drawn in the wrong order.
- [ ] Text is readable on its background and spelled correctly.
- [ ] Character colours match across shots.
- [ ] The camera never reveals the edge of the drawing.

Fix, redraw stills, then render. Use `--draft` to judge timing. After the render, change one shot with `--only s3_eyes`, using the same `-o` path. If a shot's length changes, update others to keep 13 s and redraw every shot you touched. If you edit shared code (character, background), do a full render.

## 10. Sound

```bash
python scripts/music.py -o out/music.wav --mood hopeful --hits 6.45,11.35
python scripts/edit.py audio out/silent.mp4 out/final.mp4 --track out/music.wav
```

Moods: `hopeful`, `calm`, `battle`, `mystery`, `comedy`. Put `--hits` on the spike and the title. Hit times are measured from the start of the whole video, so add the shot's start to the local time.

The track is synthesized from scratch, so it carries no third-party licence. If the user supplies music, use `edit.py audio` with their file and remind them they need the right to publish it. There is no voice synthesis: show dialogue as captions, or let the user record a line and add it.

## 11. Editing

In the table, `edit.py` means `python scripts/edit.py`. It works on videos this skill made and on the user's own clips. Inputs are never overwritten. Check `info` first.

| Request | Command |
|---|---|
| Facts about a file | `edit.py info in.mp4` |
| Keep 2 s to 8 s | `edit.py trim in.mp4 out.mp4 --start 2 --end 8` |
| Remove a middle part | `edit.py cut in.mp4 out.mp4 --remove 4.0-5.5` |
| Faster or slower | `edit.py speed in.mp4 out.mp4 --factor 1.25` |
| Make it exactly 13 s | `edit.py fit in.mp4 out.mp4 --seconds 13` |
| Join clips | `edit.py join out.mp4 a.mp4 b.mp4` |
| Subtitles | `edit.py caption in.mp4 out.mp4 --srt subs.srt` |
| One title | `edit.py title in.mp4 out.mp4 --text "Episode 1" --start 0 --end 2` |
| Add or replace sound | `edit.py audio in.mp4 out.mp4 --track music.wav` |
| Colour look | `edit.py grade in.mp4 out.mp4 --look noir` |
| Vertical 9:16 | `edit.py vertical in.mp4 out.mp4` |
| GIF | `edit.py gif in.mp4 out.gif` |
| Contact sheet | `edit.py sheet in.mp4 sheet.jpg` |

**Source or file?** If the change is to what is drawn (colour of hair, expression, timing of an action) and you have the project, edit the source and re-render. If it is to the finished footage (trim, captions, format), use `edit.py`. Chain edits from the master where possible, because each re-encode loses a little quality.

`fit` changes playback speed; beyond about 0.8x to 1.25x it is noticeable, so trim instead and say why. `vertical` keeps the whole frame over a blurred fill; for true vertical composition, redesign the shots.

## 12. Teaching while making

Users often want to learn, not only receive. Match the depth to them.

- **Always**: with the delivery, name one technique you used and what it does ("the shake dies out in 0.4 s so the hit feels sharp").
- **When asked to learn**: follow `references/lessons.md`, one lesson at a time. Each has a concept, a small experiment and a challenge. Render the experiment so they can see the difference.
- **Vocabulary**: introduce a term with a plain meaning the first time.
- **Let them drive**: offer a number to change ("try `wind=0.9`") and explain what they should see.

## 13. External AI video generators

If the user wants a model-generated look, write prompts for the tool they use. You cannot run it for them from this skill. Clip length limits, features and terms differ and change often, so check the tool's current documentation instead of assuming. If it cannot make 13 s in one clip, generate several shots and combine them with `edit.py join`, then `edit.py trim` or `fit`.

Templates and consistency techniques: `references/ai-video-prompts.md`.

## 14. Originality and safety

- Invent characters. Do not recreate characters, logos, opening sequences or songs from existing franchises, or imitate a specific living artist or studio on request; offer an original design with the same mood (genre, era, energy are fine).
- No sexualised content involving anyone who is or looks under 18. Anime styles often look young, so keep such designs wholly non-sexual.
- Do not put real people into fabricated scenes or make a clip that could be taken as genuine footage.
- Flashing: no more than three bright flashes in any second, and avoid full-screen red strobing. This protects viewers with photosensitive epilepsy.

## 15. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `shots total N frames` | Adjust shot lengths to total exactly `DURATION * FPS` |
| `ModuleNotFoundError: engine` | Run through `scripts/render.py`, which sets the import path |
| Render is slow | Use `--draft` and `--only`; cache backgrounds that never change and return `.copy()` |
| Jagged lines | You are looking at a draft |
| Text shows boxes | No font with those glyphs; add a font path to `_FONT_CANDIDATES` in `engine.py` |
| `No such filter: drawtext` | ffmpeg lacks libfreetype; draw text in the project with `text()` |
| One shot looks stale | It was reused from cache; render without `--only` |
| Particles jump between shots | Offset `t` consistently, as the example does |
