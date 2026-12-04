"""Small 2D cel-animation engine (Pillow + numpy).

All coordinates are in a 1280x720 "stage" space. The engine draws at
SS times the output size and downsamples, which gives smooth line art.
"""
import math
import random
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
SS = 2  # supersampling factor; render.py lowers it for drafts


# ---------------------------------------------------------------- timing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def seg(t, start, end):
    """Progress 0..1 of t inside [start, end]."""
    return clamp((t - start) / max(end - start, 1e-6))


def ease_in(t):
    return t ** 3


def ease_out(t):
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2


def overshoot(t, k=1.7):
    t -= 1
    return 1 + t * t * ((k + 1) * t + k)


def on_twos(t, fps=30, step=2):
    """Quantise time so a drawing is held for `step` frames (limited animation).
    Use for characters and effects; keep camera moves on raw t."""
    return math.floor(t * fps / step + 1e-6) * step / fps


def blink(t, period=3.1, offset=1.2, length=0.14):
    """Eye openness 0..1 with a periodic blink."""
    p = (t + offset) % period
    if p > length:
        return 1.0
    return abs(p / length * 2 - 1)


# ---------------------------------------------------------------- drawing
def new_layer(color=(0, 0, 0, 0)):
    return Image.new("RGBA", (W * SS, H * SS), color)


class Pen:
    """Draws on a layer using stage coordinates."""

    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img, "RGBA")

    def _p(self, pts):
        return [(x * SS, y * SS) for x, y in pts]

    def poly(self, pts, fill=None, line=None, width=0):
        p = self._p(pts)
        if fill:
            self.d.polygon(p, fill=fill)
        if line and width:
            self.d.line(p + p[:2], fill=line, width=max(1, int(width * SS)), joint="curve")

    def line(self, pts, fill, width):
        w = max(1, int(width * SS))
        self.d.line(self._p(pts), fill=fill, width=w, joint="curve")
        r = w / 2
        for x, y in (self._p(pts)[0], self._p(pts)[-1]):  # round caps
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def ellipse(self, cx, cy, rx, ry, fill=None, line=None, width=0):
        if rx <= 0 or ry <= 0:
            return
        self.d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS],
                       fill=fill, outline=line, width=int(width * SS))

    def rect(self, x0, y0, x1, y1, fill):
        self.d.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=fill)


def curve(p0, p1, p2, n=24):
    """Quadratic Bezier as a point list."""
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c
                         for a, b, c in zip(p0, p1, p2)))
    return out


def shape(*segments):
    """Join several curves into one closed outline."""
    pts = []
    for s in segments:
        pts += curve(*s)
    return pts


def gradient(top, bottom, mid=None):
    h = H * SS
    y = np.linspace(0, 1, h)[:, None]
    stops = [0, .5, 1] if mid else [0, 1]
    cols = [top, mid, bottom] if mid else [top, bottom]
    col = np.stack([np.interp(y[:, 0], stops, [c[i] for c in cols]) for i in range(3)], 1)
    arr = np.repeat(col[:, None, :], W * SS, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


@lru_cache(maxsize=64)
def _glow_sprite(r, color):
    yy, xx = np.mgrid[-r:r, -r:r]
    a = np.clip(1 - np.sqrt(xx ** 2 + yy ** 2) / r, 0, 1) ** 2 * 255
    arr = np.zeros((2 * r, 2 * r, 4), np.uint8)
    arr[..., :3] = color[:3]
    arr[..., 3] = (a * (color[3] / 255 if len(color) > 3 else 1)).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def glow(img, x, y, radius, color):
    """Soft light bloom."""
    r = max(2, int(radius * SS))
    sprite = _glow_sprite(r, tuple(color))
    tmp = Image.new("RGBA", img.size)
    tmp.paste(sprite, (int(x * SS) - r, int(y * SS) - r))
    img.alpha_composite(tmp)


# ---------------------------------------------------------------- text
_FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]


@lru_cache(maxsize=32)
def font(size):
    for path in _FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size * SS)
    return ImageFont.load_default(size * SS)


def text(img, x, y, s, size=40, fill=(255, 255, 255, 255), stroke=(20, 16, 40, 255),
         stroke_width=4, anchor="mm"):
    ImageDraw.Draw(img).text((x * SS, y * SS), s, font=font(size), fill=fill, anchor=anchor,
                             stroke_width=stroke_width * SS, stroke_fill=stroke)


# ---------------------------------------------------------------- effects
def speed_lines(img, t, cx=W / 2, cy=H / 2, n=90, inner=260, color=(255, 255, 255, 200), seed=0):
    """Radial focus lines. Redrawn on threes so they jitter like hand-drawn cels."""
    rnd = random.Random(seed + int(t * 10))
    pen = Pen(img)
    for _ in range(n):
        a = rnd.uniform(0, math.tau)
        r0 = inner * rnd.uniform(.9, 1.8)
        w = rnd.uniform(.003, .012)
        far = 1100
        pen.poly([(cx + math.cos(a) * r0, cy + math.sin(a) * r0),
                  (cx + math.cos(a - w) * far, cy + math.sin(a - w) * far),
                  (cx + math.cos(a + w) * far, cy + math.sin(a + w) * far)], fill=color)


def particles(img, t, n=60, color=(255, 183, 206, 230), vx=-70, vy=80, size=9, seed=3, petal=True):
    """Looping petals, snow, embers (negative vy) or dust. Deterministic."""
    rnd = random.Random(seed)
    pen = Pen(img)
    for _ in range(n):
        x0, y0 = rnd.uniform(0, W + 200), rnd.uniform(0, H + 100)
        depth, phase = rnd.uniform(.4, 1.4), rnd.uniform(0, math.tau)
        x = (x0 + vx * depth * t + math.sin(t * 2 + phase) * 18) % (W + 200) - 100
        y = (y0 + vy * depth * t) % (H + 100) - 50
        r = size * depth
        if petal:
            a = t * 2.4 * depth + phase
            c, s = math.cos(a), math.sin(a)
            squash = .35 + .3 * abs(math.sin(a * 1.3))
            pts = [(-r, 0), (-r * .2, -r * squash), (r, -r * .15), (r * .75, 0),
                   (r, r * .15), (-r * .2, r * squash)]
            pen.poly([(x + px * c - py * s, y + px * s + py * c) for px, py in pts], fill=color)
        else:
            pen.ellipse(x, y, r / 2, r / 2, fill=color)


def sparkle(img, x, y, r, color=(255, 255, 255, 255)):
    k = r * .16
    Pen(img).poly([(x, y - r), (x + k, y - k), (x + r, y), (x + k, y + k),
                   (x, y + r), (x - k, y + k), (x - r, y), (x - k, y - k)], fill=color)


def camera(img, zoom=1.0, cx=W / 2, cy=H / 2, shake=0.0, t=0.0, roll=0.0):
    """Virtual camera: zoom/pan/shake/roll over a finished stage image."""
    zoom = max(zoom, 1.0)
    if shake:
        rnd = random.Random(int(t * 30))
        zoom = max(zoom, 1 + shake / 200)
        cx += rnd.uniform(-shake, shake)
        cy += rnd.uniform(-shake, shake)
    if roll:
        img = img.rotate(roll, Image.BICUBIC, center=(cx * SS, cy * SS))
        zoom = max(zoom, 1 + abs(roll) / 25)
    vw, vh = W / zoom, H / zoom
    cx = clamp(cx, vw / 2, W - vw / 2)
    cy = clamp(cy, vh / 2, H - vh / 2)
    box = ((cx - vw / 2) * SS, (cy - vh / 2) * SS, (cx + vw / 2) * SS, (cy + vh / 2) * SS)
    return img.resize(img.size, Image.BICUBIC, box=box)


def fade(img, amount, color=(0, 0, 0)):
    """amount 0 = untouched, 1 = solid colour."""
    if amount <= 0:
        return img
    return Image.blend(img.convert("RGBA"), Image.new("RGBA", img.size, color + (255,)), clamp(amount))


def letterbox(img, amount=1.0, bar=64):
    p, h = Pen(img), bar * amount
    p.rect(0, 0, W, h, (0, 0, 0, 255))
    p.rect(0, H - h, W, H, (0, 0, 0, 255))


# ---------------------------------------------------------------- encoding
def ffmpeg_writer(path, fps, out_w, out_h, crf=18):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{out_w}x{out_h}", "-r", str(fps), "-i", "-", "-an", "-c:v", "libx264",
           "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p", str(path)]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)
