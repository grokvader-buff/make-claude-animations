"""An original, parametric anime-style bust: restyle it by editing a palette,
act with it by changing expression, gaze, blink, mouth and wind."""
import math
from engine import Pen, shape, curve

LINE = (45, 28, 52, 255)

DEFAULT = {
    "skin": (255, 224, 205, 255), "skin_shade": (240, 188, 176, 255),
    "hair": (88, 76, 170, 255), "hair_shade": (62, 50, 128, 255), "hair_light": (150, 140, 230, 255),
    "eye": (36, 170, 190, 255), "eye_dark": (20, 70, 110, 255),
    "outfit": (240, 244, 252, 255), "collar": (44, 52, 100, 255), "accent": (240, 84, 110, 255),
}


def draw_character(img, x, y, scale=1.0, t=0.0, expression="neutral", eye_open=1.0,
                   mouth=0.0, look=(0.0, 0.0), wind=0.3, palette=None, tilt=0.0):
    """(x, y) is the centre of the face. At scale=1 the head is about 300 px tall.
    expression: neutral | happy | surprised | determined | sad
    mouth: 0 closed .. 1 wide (drive this for lip flaps)
    look: pupil offset, each axis -1..1
    wind: 0 still .. 1 strong
    """
    c = dict(DEFAULT, **(palette or {}))
    pen = Pen(img)
    ca, sa = math.cos(tilt), math.sin(tilt)

    def P(px, py):
        return (x + (px * ca - py * sa) * scale, y + (px * sa + py * ca) * scale)

    def S(*segs):
        return shape(*[[P(*p) for p in s] for s in segs])

    def C(a, b, d):
        return curve(P(*a), P(*b), P(*d))

    def sway(k, amp=26):
        return (math.sin(t * 3.4 + k) * .6 + 1.0) * amp * wind

    lw = 3.2 * scale

    # back hair
    s1, s2 = sway(0, 40), sway(1.7, 40)
    pen.poly(S(((-150, -40), (-165, -200), (0, -196)), ((0, -196), (165, -200), (150, -40)),
               ((150, -40), (190 + s1, 120), (165 + s1 * 1.6, 260)),
               ((165 + s1 * 1.6, 260), (110 + s1, 190), (80, 200)),
               ((80, 200), (0, 150), (-80, 200)),
               ((-80, 200), (-120 + s2, 210), (-180 + s2 * 1.4, 270)),
               ((-180 + s2 * 1.4, 270), (-180 + s2, 110), (-150, -40))),
             fill=c["hair_shade"], line=LINE, width=lw)

    # neck, shoulders, collar
    pen.poly([P(-36, 90), P(36, 90), P(40, 190), P(-40, 190)], fill=c["skin"], line=LINE, width=lw)
    pen.poly([P(-36, 110), P(36, 110), P(36, 140), P(0, 160), P(-36, 140)], fill=c["skin_shade"])
    pen.poly(S(((-44, 165), (-190, 185), (-230, 420)), ((-230, 420), (0, 440), (230, 420)),
               ((230, 420), (190, 185), (44, 165)), ((44, 165), (0, 215), (-44, 165))),
             fill=c["outfit"], line=LINE, width=lw)
    for side in (-1, 1):
        pen.poly([P(side * 44, 165), P(side * 135, 195), P(side * 70, 268), P(0, 228)],
                 fill=c["collar"], line=LINE, width=lw)
    pen.poly([P(0, 224), P(-34, 300), P(0, 284), P(34, 300)], fill=c["accent"], line=LINE, width=lw)

    # ears and face
    for side in (-1, 1):
        pen.ellipse(*P(side * 120, 20), 20 * scale, 30 * scale, fill=c["skin"], line=LINE, width=lw)
    face = S(((-122, -50), (-128, 60), (-76, 100)), ((-76, 100), (-30, 142), (0, 148)),
             ((0, 148), (30, 142), (76, 100)), ((76, 100), (128, 60), (122, -50)),
             ((122, -50), (110, -160), (0, -165)), ((0, -165), (-110, -160), (-122, -50)))
    pen.poly(face, fill=c["skin"], line=LINE, width=lw)

    # eyes
    wide = 1.15 if expression == "surprised" else 1.0
    squint = .82 if expression == "determined" else 1.0
    openness = eye_open * squint
    for side in (-1, 1):
        ex, ey = side * 58, 18
        if expression == "happy" or openness < .18:
            lift = -22 if expression == "happy" else 10
            pen.line(C((ex - 34, ey + 6), (ex, ey + lift), (ex + 34, ey + 6)), LINE, 7 * scale)
            continue
        rx, ry = 33 * wide, 39 * wide * openness
        pen.poly(S(((ex - rx, ey), (ex - rx * .9, ey - ry), (ex, ey - ry)),
                   ((ex, ey - ry), (ex + rx * .9, ey - ry), (ex + rx, ey - 4)),
                   ((ex + rx, ey - 4), (ex + rx * .7, ey + ry), (ex, ey + ry)),
                   ((ex, ey + ry), (ex - rx * .8, ey + ry), (ex - rx, ey))), fill=(255, 255, 255, 255))
        ix, iy = ex + look[0] * 8, ey + 3 + look[1] * 6
        small = .62 if expression == "surprised" else 1.0
        irx, iry = 23 * small, min(33 * small, ry * .92)
        pen.ellipse(*P(ix, iy), irx * scale, iry * scale, fill=c["eye_dark"])
        pen.ellipse(*P(ix, iy + iry * .3), irx * .82 * scale, iry * .62 * scale, fill=c["eye"])
        pen.ellipse(*P(ix, iy), irx * .4 * scale, iry * .42 * scale, fill=(14, 20, 40, 255))
        pen.ellipse(*P(ix - 9, iy - iry * .42), 8 * scale, min(10, iry * .35) * scale, fill=(255, 255, 255, 255))
        pen.ellipse(*P(ix + 10, iy + iry * .4), 4 * scale, 4 * scale, fill=(255, 255, 255, 230))
        # thick upper lid with outer flick
        pen.line(C((ex - side * 36, ey - 6), (ex, ey - ry - 12), (ex + side * 38, ey - ry * .35)), LINE, 9 * scale)
        pen.line(C((ex - 14, ey + ry + 4), (ex, ey + ry + 7), (ex + 14, ey + ry + 3)), LINE, 2.5 * scale)

    # brows: (inner dy, outer dy)
    inner, outer = {"neutral": (0, 0), "happy": (-6, -4), "surprised": (-18, -14),
                    "determined": (18, -8), "sad": (-16, 8)}[expression]
    for side in (-1, 1):
        pen.line(C((side * 28, -44 + inner), (side * 58, -56 + (inner + outer) / 2),
                   (side * 90, -44 + outer)), c["hair_shade"], 6 * scale)

    # blush, nose, mouth
    if expression in ("happy", "surprised"):
        for side in (-1, 1):
            for k in range(3):
                bx = side * 76 + (k - 1) * 12
                pen.line([P(bx + 4, 66), P(bx - 4, 78)], (240, 110, 130, 190), 3 * scale)
    pen.line([P(2, 58), P(-3, 68)], c["skin_shade"], 4 * scale)
    my = 100
    if mouth > .08:
        h = 8 + 30 * mouth
        mouth_pts = S(((-24, my - 4), (0, my - 8), (24, my - 4)), ((24, my - 4), (14, my + h), (0, my + h)),
                      ((0, my + h), (-14, my + h), (-24, my - 4)))
        pen.poly(mouth_pts, fill=(150, 48, 72, 255), line=LINE, width=lw)
        pen.ellipse(*P(0, my + h * .7), 11 * scale, h * .2 * scale, fill=(244, 128, 140, 255))
    else:
        bend = {"happy": 16, "sad": -12, "determined": -3, "neutral": 6, "surprised": 0}[expression]
        pen.line(C((-18, my), (0, my + bend), (18, my)), LINE, 4 * scale)

    # fringe: pointed locks over the forehead
    s = sway(.8, 14)
    fringe = [((-140, 10), (-150, -190), (0, -190)), ((0, -190), (150, -190), (140, 10)),
              ((140, 10), (118, -20), (112 + s, 34)), ((112 + s, 34), (100, -40), (74, -66)),
              ((74, -66), (68, -20), (38 + s, -18)), ((38 + s, -18), (42, -50), (30, -84)),
              ((30, -84), (4, -26), (-34 + s, -8)), ((-34 + s, -8), (-22, -50), (-34, -82)),
              ((-34, -82), (-56, -36), (-90 + s, -24)), ((-90 + s, -24), (-86, -52), (-92, -66)),
              ((-92, -66), (-112, -20), (-112 + s, 38)), ((-112 + s, 38), (-128, -10), (-140, 10))]
    pen.poly(S(*fringe), fill=c["hair"], line=LINE, width=lw)
    pen.line(C((-92, -128), (-30, -166), (40, -150)), c["hair_light"], 11 * scale)
    pen.line(C((60, -142), (80, -134), (94, -118)), c["hair_light"], 9 * scale)
    # side locks
    for side, k in ((-1, 2.2), (1, 3.9)):
        d = sway(k, 24)
        pen.poly(S(((side * 112, -70), (side * 152, 40), (side * 130 + d, 180)),
                   ((side * 130 + d, 180), (side * 118, 60), (side * 100, -40))),
                 fill=c["hair"], line=LINE, width=lw)
    # one loose strand
    d = sway(5, 22)
    pen.line(C((6, -184), (30 + d, -240), (66 + d, -214)), c["hair"], 7 * scale)
