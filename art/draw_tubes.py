#!/usr/bin/env python3
"""Draws the history of Git as tubes of blood, in the style of the banner: art/tubes.webp, and the same without the wall for the website.
It needs Pillow.

    art/draw_tubes.py

The lower tube is the main branch. The upper one leaves it, has five valves, and comes back. The website puts its five steps under them.
Everything is drawn on a small canvas, and then each dot becomes a square of 3 by 3, as in the banner.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

WIDTH, HEIGHT, DOT = 640, 104, 3
UPPER, MAIN = 36, 78
VALVES = [WIDTH * (2 * n + 1) // 10 for n in range(5)]

SHADOW, WALL, SEAM, STONE = (8, 7, 20), (20, 16, 46), (11, 9, 27), (30, 24, 66)
# From the edge of a tube to its light.
BLOOD = [(70, 6, 22), (158, 12, 34), (214, 22, 46), (253, 48, 64), (255, 132, 136)]
GLASS = [(38, 30, 78), (58, 47, 112), (76, 63, 142), (104, 90, 178), (160, 148, 222)]
METAL = [(34, 27, 52), (92, 80, 118), (140, 126, 160), (190, 178, 204), (240, 232, 246)]
CREAM = (254, 250, 242)

# What is on the glass of each valve: stage, review, commit, push, history.
SIGNS = [
    ["..XXX..", "..XXX..", "XXXXXXX", "XXXXXXX", "XXXXXXX", "..XXX..", "..XXX.."],
    ["..XXX..", ".X...X.", "X.XXX.X", "X.XXX.X", "X.XXX.X", ".X...X.", "..XXX.."],
    ["......X", ".....XX", "X...XX.", "XX.XX..", ".XXX...", "..X....", "......."],
    ["...X...", "..XXX..", ".XXXXX.", "XXXXXXX", "..XXX..", "..XXX..", "..XXX.."],
    ["..XXX..", ".X.X.X.", "X..X..X", "X..XX.X", "X.....X", ".X...X.", "..XXX.."],
]

# It sleeps, and hangs from a tube.
FUR = {"D": (60, 39, 96), "P": (30, 18, 48), "L": (150, 114, 192), "R": (196, 48, 78), "E": (254, 226, 160), "W": CREAM}
BAT = """
......L...L......
......L...L......
.....LDL.LDL.....
....LDDDPDDDL....
...LDDDPDPDDDL...
..LDDDDPDPDDDDL..
..LDDDPDDDPDDDL..
..LDDDPDDDPDDDL..
..LDDDPDDDPDDDL..
..LDDDDPDPDDDDL..
...LDDDPDPDDDL...
...LDDDDPDDDDL...
....LDDDPDDDL....
....LPPPPPPPL....
...LDDWDDDWDDL...
...LDDDDRDDDDL...
...LDEEDDDEEDL...
...LDDEEDEEDDL...
....LDDDDDDDL....
...LRDDDDDDDRL...
...LRRDDLDDRRL...
....LRRD.DRRL....
....LRRL.LRRL....
.....LL...LL.....
""".split()


def draw_wall(image, chance):
    """Large stones in the dark, with some light from the left."""
    draw = ImageDraw.Draw(image)
    top, row = -6, 0
    while top < HEIGHT:
        left = -chance.randrange(10, 40)
        while left < WIDTH:
            width = chance.randrange(38, 66)
            shade = chance.choice([WALL, WALL, (23, 18, 53), (18, 14, 42)])
            draw.rectangle([left, top, left + width, top + 21], fill=shade, outline=SEAM)
            draw.line([left + 2, top + 1, left + width - 3, top + 1], fill=STONE)
            for _ in range(7):
                x, y = left + chance.randrange(2, width - 1), top + chance.randrange(2, 20)
                draw.line([x, y, x + chance.randrange(0, 4), y], fill=chance.choice([STONE, SEAM]))
            left += width + 1
        top, row = top + 22, row + 1


def along(points, steps=14):
    """A smooth line through corners: each part goes flat, then down or up, and flat again."""
    line = []
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        length = max(2, int(math.hypot(x2 - x1, y2 - y1)) * 2)
        for n in range(length + 1):
            part = n / length
            smooth = part if y1 == y2 else (1 - math.cos(part * math.pi)) / 2
            line.append((x1 + (x2 - x1) * part, y1 + (y2 - y1) * smooth))
    return line


def draw_tube(image, points, colours, radius=4):
    line = along(points)
    draw = ImageDraw.Draw(image)
    dot = lambda x, y, r, fill: draw.ellipse([round(x - r), round(y - r), round(x + r), round(y + r)], fill=fill)
    for x, y in line: dot(x + 1, y + 5, radius, SHADOW)
    for x, y in line: dot(x, y, radius + 1, SHADOW)
    for shade, size, up in ((0, radius, 0), (1, radius - 1, 0), (2, radius - 2, .5), (3, radius - 3, 1)):
        for x, y in line: dot(x, y - up, size, colours[shade])
    # The light on the glass has gaps.
    for n, (x, y) in enumerate(line):
        if n % 46 < 30: image.putpixel((min(WIDTH - 1, max(0, round(x))), round(y) - 2), colours[4])


def draw_ring(image, x, y, width=7, height=13):
    """A metal ring around a tube."""
    draw = ImageDraw.Draw(image)
    left, top = x - width // 2, y - height // 2
    draw.rectangle([left - 1, top - 1, left + width, top + height], fill=SHADOW)
    for row in range(height):
        part = row / (height - 1)
        shade = 3 if part < .15 else 4 if part < .32 else 3 if part < .5 else 2 if part < .75 else 1
        draw.line([left, top + row, left + width - 1, top + row], fill=METAL[shade])
    draw.line([left + width - 1, top, left + width - 1, top + height - 1], fill=METAL[1])
    draw.line([left + 2, top, left + 2, top + height - 1], fill=METAL[1])


def draw_valve(image, x, y, sign):
    """A round glass full of blood in a metal ring, with a sign on it."""
    draw = ImageDraw.Draw(image)
    disc = lambda r, fill, dx=0, dy=0: draw.ellipse([x - r + dx, y - r + dy, x + r + dx, y + r + dy], fill=fill)
    draw_ring(image, x - 18, y, 6, 15)
    draw_ring(image, x + 18, y, 6, 15)
    disc(17, SHADOW, 1, 3)
    disc(16, SHADOW)
    disc(15, METAL[1])
    disc(14, METAL[3], -1, -1)
    disc(13, METAL[2])
    disc(11, SHADOW)
    disc(10, BLOOD[0])
    disc(9, BLOOD[1])
    disc(6, (186, 16, 40), 0, 1)
    for angle in (45, 135, 225, 315):
        cx, cy = round(x + 12.6 * math.cos(math.radians(angle))), round(y + 12.6 * math.sin(math.radians(angle)))
        draw.point([(cx, cy), (cx + 1, cy)], fill=METAL[4] if angle > 180 else METAL[0])
    for row, letters in enumerate(sign):
        for column, letter in enumerate(letters):
            if letter == "X":
                image.putpixel((x - 3 + column, y - 2 + row), BLOOD[0])
                image.putpixel((x - 3 + column, y - 3 + row), CREAM)
    draw.line([x - 7, y - 5, x - 5, y - 7], fill=BLOOD[4])
    draw.point([(x - 8, y - 3), (x - 3, y - 8)], fill=BLOOD[4])


def draw_drop(image, x, y):
    for row, (start, letters) in enumerate([(0, "3"), (0, "3"), (-1, "333"), (-1, "432"), (-2, "34321"), (-2, "33321"), (-1, "221")]):
        for column, shade in enumerate(letters):
            image.putpixel((x + start + column, y + row), BLOOD[int(shade)])


def draw_bat(image, x, y):
    for row, letters in enumerate(BAT):
        for column, letter in enumerate(letters):
            if letter != ".": image.putpixel((x - 8 + column, y + row), FUR[letter])


def draw_wall_with_light(branch, main):
    image = Image.new("RGB", (WIDTH, HEIGHT), WALL)
    draw_wall(image, random.Random(4))
    light = Image.new("L", image.size)
    shine = ImageDraw.Draw(light)
    for points in (branch, main): shine.line(along(points), fill=90, width=12)
    for x in VALVES: shine.ellipse([x - 22, UPPER - 22, x + 22, UPPER + 22], fill=120)
    return Image.composite(Image.new("RGB", image.size, (150, 14, 44)), image, light.filter(ImageFilter.GaussianBlur(11)))


def draw_tubes(has_wall):

    empty = [(VALVES[2] - 46, MAIN), (VALVES[2] + 4, 97), (VALVES[3] + 2, 97), (VALVES[3] + 52, MAIN)]
    branch = [(4, MAIN), (40, UPPER), (WIDTH - 41, UPPER), (WIDTH - 5, MAIN)]
    main = [(-8, MAIN), (WIDTH + 8, MAIN)]

    image = draw_wall_with_light(branch, main) if has_wall else Image.new("RGBA", (WIDTH, HEIGHT))

    draw_tube(image, empty, GLASS, 3)
    draw_tube(image, branch, BLOOD)
    draw_tube(image, main, BLOOD)
    for x in (VALVES[0] + 14, VALVES[1] + 30, VALVES[4] - 30): draw_ring(image, x, MAIN)
    for x, y in ((VALVES[2] - 46, MAIN), (VALVES[3] + 52, MAIN), (10, MAIN), (WIDTH - 11, MAIN)): draw_ring(image, x, y, 9, 15)
    draw_ring(image, VALVES[2] + 60, 97, 6, 10)
    for x, sign in zip(VALVES, SIGNS): draw_valve(image, x, UPPER, sign)
    draw_bat(image, VALVES[3] - 62, UPPER + 5)
    draw_drop(image, VALVES[1] + 30, MAIN + 10)
    return image


if __name__ == "__main__":
    art = Path(__file__).resolve().parent
    for file, has_wall in ((art / "tubes.webp", True), (art.parent / "website/pictures/tubes.webp", False)):
        image = draw_tubes(has_wall).resize((WIDTH * DOT, HEIGHT * DOT), Image.NEAREST)
        image.save(file, lossless=True, quality=100, method=6)
        print(file, image.size)
    # A piece of the lower tube that can be repeated, up to the edges of a wide screen.
    image.crop([100 * DOT, 70 * DOT, 123 * DOT, 92 * DOT]).save(art.parent / "website/pictures/tube.webp", lossless=True, quality=100, method=6)
