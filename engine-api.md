# Engine API

Stage space is 1280x720. Colours are RGB or RGBA tuples. `img` is the layer being drawn on.

## engine.py

| Call | Purpose |
|---|---|
| `new_layer(color)` | Blank stage image |
| `gradient(top, bottom, mid=None)` | Vertical sky gradient |
| `Pen(img).poly(pts, fill, line, width)` | Filled and outlined polygon |
| `Pen(img).line(pts, fill, width)` | Rounded stroke |
| `Pen(img).ellipse(cx, cy, rx, ry, fill, line, width)` | Ellipse |
| `Pen(img).rect(x0, y0, x1, y1, fill)` | Rectangle |
| `curve(p0, p1, p2, n)` | Quadratic Bezier points |
| `shape(seg, seg, ...)` | Closed outline from `(p0, control, p1)` triples |
| `glow(img, x, y, radius, rgba)` | Soft bloom |
| `text(img, x, y, s, size, fill, stroke, stroke_width, anchor)` | Outlined text |
| `speed_lines(img, t, cx, cy, n, inner, color, seed)` | Focus lines |
| `particles(img, t, n, color, vx, vy, size, seed, petal)` | Petals; `petal=False` for dots |
| `sparkle(img, x, y, r, color)` | Four-point glint |
| `camera(img, zoom, cx, cy, shake, t, roll)` | Virtual camera, returns new image |
| `fade(img, amount, color)` | Fade toward a colour, returns new image |
| `letterbox(img, amount, bar)` | Cinema bars |

Timing: `clamp`, `lerp(a, b, t)`, `seg(t, start, end)`, `ease_in`, `ease_out`, `ease_in_out`, `overshoot`, `on_twos(t, fps, step)`, `blink(t, period, offset, length)`.

## character.py

`draw_character(img, x, y, scale, t, expression, eye_open, mouth, look, wind, palette, tilt)`

- `x, y`: centre of the face. Head is about 300 px tall at scale 1.
- `expression`: `neutral`, `happy`, `surprised`, `determined`, `sad`.
- `eye_open`: 0 to 1. `mouth`: 0 to 1. `look`: `(-1..1, -1..1)`.
- `wind`: 0 to 1. `tilt`: radians (small values, about 0.1).
- `palette` keys: `skin, skin_shade, hair, hair_shade, hair_light, eye, eye_dark, outfit, collar, accent`.

It draws a head-and-shoulders bust. Keep the shoulders at or below the bottom of frame (y around 330 or lower at scale 1.05 and above), or the cut edge shows.

## render.py project contract

```python
FPS = 30
DURATION = 13.0
SHOTS = [("unique_id", seconds, function), ...]   # function(t, dur) -> PIL image
```

A hard cut is the default between shots. For a transition, fade out inside one shot and in inside the next.
