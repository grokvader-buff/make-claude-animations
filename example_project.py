"""'Petal Signal' - a 13-second original short. Copy this file and rewrite it.

Beat sheet: calm sky (hook) -> she notices -> eyes snap open -> resolve -> title.
"""
import math
from engine import (W, H, Pen, new_layer, gradient, glow, particles, sparkle, speed_lines,
                    camera, fade, letterbox, text, seg, lerp, ease_out, ease_in_out,
                    overshoot, on_twos, blink)
from character import draw_character

FPS = 30
DURATION = 13.0


def sky(t, scroll=0.0):
    img = gradient((46, 52, 130), (255, 190, 160), mid=(150, 120, 200))
    glow(img, 940, 470, 340, (255, 230, 170, 220))
    pen = Pen(img)
    pen.ellipse(940, 470, 62, 62, fill=(255, 244, 214, 255))
    for i, (y, s, speed) in enumerate([(150, 1.0, 9), (260, .7, 15), (95, .55, 6)]):
        x = (i * 470 + t * speed - scroll * .2) % (W + 500) - 250
        for dx, dy, r in [(-90, 12, 44), (-35, -14, 62), (40, -4, 54), (100, 14, 38)]:
            pen.ellipse(x + dx * s, y + dy * s, r * s, r * s * .72, fill=(255, 226, 232, 255))
    for layer, (base, amp, col, par) in enumerate([(540, 60, (112, 86, 156, 255), .4),
                                                   (610, 45, (62, 50, 104, 255), .8)]):
        pts = [(x, base + amp * math.sin((x + scroll * par) / (170 - layer * 50) + layer * 2))
               for x in range(-20, W + 40, 20)]
        pen.poly(pts + [(W + 40, H), (-20, H)], fill=col)
    return img


def s1_sky(t, dur):
    p = ease_in_out(t / dur)
    img = sky(t, scroll=p * 160)
    particles(img, t, n=45)
    img = camera(img, zoom=lerp(1.18, 1.0, p), cx=W / 2, cy=lerp(260, 360, p))
    letterbox(img)
    return fade(img, 1 - seg(t, 0, .7))


def s2_notice(t, dur):
    img = sky(t + 3, scroll=300)
    a = on_twos(t)
    turn = ease_out(seg(t, 1.2, 1.8))
    draw_character(img, 500, 330, 1.05, t=a, eye_open=blink(a, 2.6, 2.0),
                   look=(turn, -.5 * turn), tilt=-.05 * turn, wind=.35)
    particles(img, t + 3, n=35)
    img = camera(img, zoom=lerp(1.0, 1.08, t / dur), cx=540, cy=330)
    letterbox(img)
    return img


def s3_eyes(t, dur):
    img = gradient((70, 60, 150), (190, 130, 200))
    a = on_twos(t)
    opened = a > .45
    draw_character(img, 640, 330, 2.5, t=a, expression="surprised" if opened else "neutral",
                   eye_open=1.0 if opened else .55, wind=.5)
    if opened:
        speed_lines(img, t, cy=390, inner=430, color=(255, 255, 255, 170))
        sparkle(img, 850, 300, 46 * overshoot(seg(t, .45, .75)))
    img = camera(img, zoom=lerp(1.0, 1.07, t / dur), cy=380, t=t,
                 shake=14 * (1 - seg(t, .45, .85)) if opened else 0)
    letterbox(img)
    return img


def s4_resolve(t, dur):
    img = sky(t + 7, scroll=300 + t * 240)
    a = on_twos(t)
    smile = a > 2.4
    speaking = .5 < a < 1.9
    flap = [0, .35, .8, .35][int(a * 10) % 4] if speaking else 0
    draw_character(img, 760, lerp(390, 340, ease_out(seg(t, 0, .6))), 1.15, t=a,
                   expression="happy" if smile else "determined", mouth=flap,
                   eye_open=blink(a, 2.2, 1.0), look=(-.3, 0), wind=.9)
    particles(img, t, n=90, vx=-420, vy=70)
    img = camera(img, zoom=lerp(1.12, 1.0, ease_out(t / dur)), cx=700)
    letterbox(img)
    if speaking:
        text(img, W / 2, H - 100, "I heard you. I'm coming.", 38)
    return img


def s5_title(t, dur):
    img = sky(t + 11, scroll=900)
    particles(img, t + 11, n=70, vx=-160)
    pop = overshoot(seg(t, .15, .65))
    if pop > .05:
        glow(img, W / 2, 300, 380, (255, 255, 255, 130))
        text(img, W / 2, 300, "PETAL SIGNAL", int(96 * max(.2, pop)), stroke_width=7)
        text(img, W / 2, 392, "episode one", 34)
    letterbox(img)
    img = fade(img, 1 - seg(t, 0, .25), (255, 255, 255))
    return fade(img, seg(t, dur - .6, dur - .05))


SHOTS = [("s1_sky", 3.0, s1_sky), ("s2_notice", 3.0, s2_notice), ("s3_eyes", 1.8, s3_eyes),
         ("s4_resolve", 3.4, s4_resolve), ("s5_title", 1.8, s5_title)]
