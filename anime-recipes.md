# Anime recipes

Snippets assume the imports in `assets/example_project.py`, with `t` and `dur` from the shot.

## Rain
```python
rnd = random.Random(5)
pen = Pen(img)
for _ in range(220):
    x0, y0, v = rnd.uniform(0, 1500), rnd.uniform(0, 800), rnd.uniform(900, 1300)
    x, y = (x0 - 220 * t) % 1500 - 100, (y0 + v * t) % 800 - 40
    pen.line([(x, y), (x - 6, y + 28)], (200, 220, 255, 120), 1.5)
```

## Night sky with twinkling stars
```python
img = gradient((8, 10, 36), (52, 40, 96))
rnd = random.Random(11)
for i in range(120):
    x, y = rnd.uniform(0, W), rnd.uniform(0, 480)
    sparkle(img, x, y, 2 + 3 * abs(math.sin(t * 2 + i)))
```

## Snow, embers, dust
```python
particles(img, t, petal=False, color=(255,255,255,220), vx=-20, vy=60)             # snow
particles(img, t, petal=False, color=(255,150,60,230), vx=15, vy=-90, size=7)      # embers
particles(img, t, petal=False, color=(255,240,200,120), vx=8, vy=-6, n=40, size=5) # dust
```

## Impact flash (use once)
```python
img = fade(img, 1 - seg(t, 0, .12), (255, 255, 255))
```

## Power-up aura
```python
pulse = 1 + .08 * math.sin(on_twos(t) * 20)
glow(img, 640, 360, 420 * pulse, (120, 220, 255, 200))   # before the character
# draw the character, then:
particles(img, t, petal=False, color=(180,240,255,255), vx=0, vy=-300)
```

## Running, faked
Keep the character centred, bob `y` with `abs(math.sin(t * 12)) * 14`, scroll the background fast, add horizontal streaks.
```python
rnd = random.Random(2)
pen = Pen(img)
for _ in range(30):
    y = rnd.uniform(60, 660)
    x = (rnd.uniform(0, 1700) - 2600 * t) % 1700 - 200
    pen.line([(x, y), (x + rnd.uniform(80, 260), y)], (255,255,255,150), 3)
```

## Silhouette reveal
Draw the character with every palette entry set to one dark colour, then switch to the real palette on the beat. Eyes stay white, which gives a "glare in the dark" look.

## Transitions
- Fade to black: `fade(img, seg(t, dur - .5, dur))` out, `fade(img, 1 - seg(t, 0, .5))` in.
- White-out: same with `(255, 255, 255)`; good for memories.
- Wipe: a large polygon whose edge crosses the screen in 0.25 s, continuing in the next shot.
- Match cut: place a circle (sun, eye, button) at the same position and size in both shots.

## Chibi comedy beat
Draw a very large head with a tiny body, dot eyes, and a big drop of sweat. Hold it completely still for 1 s with silence, then move. The stillness is the joke.

## Eye close-up
Use scale 2.5 to 3. Add one sparkle, brief shake, and speed lines with a large `inner` so the face stays clear.
