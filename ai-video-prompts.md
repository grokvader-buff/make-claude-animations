# Prompts for external video generators

Check the chosen tool's current limits and terms first.

## Template
```
[Shot size] of [character, 3-4 fixed traits], [one action],
[setting], [time and light]. Camera: [one move].
Style: 2D cel-shaded anime, clean line art, flat colours, limited animation.
Avoid: text, watermark, extra limbs, style changes.
```

## Rules
- One action and one camera move per clip.
- Repeat the character description word for word in every shot.
- If the tool accepts a reference image, use the same one everywhere. A still rendered by this skill works well.
- Add titles and captions afterwards; generated lettering is often wrong.
- Describe genre and mood, not an existing franchise, artist or studio.
- Do not upload images of real people without their permission.

## A 13-second plan
| Clip | Use | Prompt core |
|---|---|---|
| A | 3.0 s | wide dusk hills, petals drifting, slow tilt down |
| B | 3.0 s | medium, violet-haired girl in sailor collar looks up, slow push in |
| C | 2.0 s | extreme close-up of teal eyes opening wide |
| D | 3.0 s | medium, hair blown by wind, determined smile |
| E | 2.0 s | empty glowing sky, space for a title |

Trim each to length, then:
```bash
python scripts/edit.py join joined.mp4 a.mp4 b.mp4 c.mp4 d.mp4 e.mp4
python scripts/edit.py fit joined.mp4 final.mp4 --seconds 13
```
