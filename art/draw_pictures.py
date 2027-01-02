#!/usr/bin/env python3
"""Draws the small pictures of the website, for the things that are part of iv. It needs Pillow.

    art/draw_pictures.py

Each one is 24 by 24 dots, with the colours of the banner and its light: cold from the left, warm from the right.
"""
from pathlib import Path

from PIL import Image, ImageDraw

INK = (12, 9, 26)
CASE = [(92, 76, 86), (138, 122, 120), (185, 171, 159), (222, 212, 200)]
RED = [(110, 10, 30), (178, 18, 42), (253, 48, 64), (255, 140, 142)]
LILAC = [(58, 44, 110), (92, 74, 160), (138, 118, 214), (190, 176, 244)]
GOLD = [(122, 70, 30), (190, 120, 44), (240, 180, 84), (255, 226, 160)]
TEAL = [(18, 72, 92), (34, 116, 132), (82, 178, 184), (176, 232, 226)]
CREAM = (254, 250, 242)


class Picture:
    def __init__(self):
        self.image = Image.new("RGBA", (24, 24))
        self.draw = ImageDraw.Draw(self.image)

    def box(self, left, top, right, bottom, shades):
        """A block with a dark edge, light at the top and left, and shade at the bottom and right."""
        self.draw.rectangle([left, top, right, bottom], fill=INK)
        self.draw.rectangle([left + 1, top + 1, right - 1, bottom - 1], fill=shades[2])
        self.line(left + 1, bottom - 1, right - 1, bottom - 1, shades[1])
        self.line(right - 1, top + 1, right - 1, bottom - 1, shades[1])
        self.line(left + 1, top + 1, right - 2, top + 1, shades[3])

    def line(self, x1, y1, x2, y2, colour): self.draw.line([x1, y1, x2, y2], fill=colour)
    def fill(self, left, top, right, bottom, colour): self.draw.rectangle([left, top, right, bottom], fill=colour)
    def dots(self, places, colour): self.draw.point(places, fill=colour)

    def letters(self, left, top, rows, colours):
        """Dots from text: each letter is a colour."""
        for y, row in enumerate(rows):
            for x, letter in enumerate(row):
                if letter in colours: self.image.putpixel((left + x, top + y), colours[letter])


def tree(p):
    """A folder with pages."""
    p.box(2, 3, 11, 9, GOLD)
    p.box(2, 5, 20, 20, GOLD)
    p.box(5, 2, 17, 14, [CASE[1], CASE[2], CREAM, CREAM])
    for y, end in ((5, 13), (7, 15), (9, 11)): p.line(8, y, end, y, LILAC[1])
    p.fill(6, 5, 6, 5, RED[2])
    p.box(1, 9, 22, 21, GOLD)
    p.line(3, 19, 20, 19, GOLD[1])
    p.fill(4, 12, 9, 14, CREAM)
    p.line(5, 13, 8, 13, GOLD[0])


def terminal(p):
    """The old computer."""
    p.box(2, 2, 21, 18, CASE)
    p.fill(4, 4, 19, 14, INK)
    p.fill(5, 5, 18, 13, (16, 14, 34))
    p.line(5, 5, 8, 5, LILAC[1])
    p.letters(7, 7, ["C....", ".C...", "..C..", ".C...", "C...."], {"C": CREAM})
    p.fill(12, 11, 16, 12, RED[2])
    p.dots([(18, 16)], RED[2])
    p.line(4, 16, 9, 16, CASE[0])
    p.box(5, 19, 18, 22, CASE)


def many_files(p):
    """An open book, whose pages come from several others."""
    p.box(1, 4, 22, 21, RED)
    p.fill(3, 3, 11, 19, INK); p.fill(12, 3, 20, 19, INK)
    p.fill(3, 4, 10, 18, CREAM); p.fill(13, 4, 20, 18, CREAM)
    p.fill(11, 4, 12, 19, CASE[1])
    p.line(10, 4, 10, 18, CASE[3]); p.line(13, 4, 13, 18, CASE[2])
    for y, colour in ((6, LILAC), (8, LILAC), (12, TEAL), (14, TEAL), (16, TEAL)): p.line(5, y, 8, y, colour[1])
    for y, colour in ((6, GOLD), (8, GOLD), (10, GOLD), (14, LILAC), (16, LILAC)): p.line(15, y, 18, y, colour[1])
    p.line(4, 10, 9, 10, RED[2]); p.line(14, 12, 19, 12, RED[2])


def many_cursors(p):
    """Three lines with a cursor in each."""
    p.box(1, 2, 22, 21, LILAC)
    p.fill(3, 4, 20, 19, INK)
    for y, start, end in ((6, 5, 9), (11, 5, 13), (16, 5, 7)):
        p.fill(start, y, end, y + 1, LILAC[3])
        p.fill(end + 2, y - 1, end + 4, y + 2, RED[2])
        p.line(end + 2, y - 1, end + 4, y - 1, RED[3])
    p.fill(15, 6, 18, 7, LILAC[1]); p.fill(13, 16, 17, 17, LILAC[1])


def themes(p):
    """Three bottles of colour."""
    for left, top, shades in ((1, 7, TEAL), (13, 7, GOLD), (7, 3, RED)):
        p.fill(left + 3, top, left + 6, top + 6, INK)
        p.fill(left + 4, top + 1, left + 5, top + 2, CASE[1]); p.fill(left + 4, top + 3, left + 5, top + 6, CASE[3])
        p.draw.rounded_rectangle([left, top + 5, left + 9, top + 15 if top > 4 else top + 19], 3, fill=INK)
        p.draw.rounded_rectangle([left + 1, top + 6, left + 8, top + 14 if top > 4 else top + 18], 2, fill=shades[2])
        bottom = top + 14 if top > 4 else top + 18
        p.line(left + 2, bottom, left + 7, bottom, shades[1]); p.line(left + 8, top + 8, left + 8, bottom - 2, shades[1])
        p.line(left + 2, top + 7, left + 7, top + 7, shades[0])
        p.line(left + 2, top + 9, left + 2, top + 11, CREAM)


def server(p):
    """A large key, for a far door."""
    p.draw.ellipse([1, 1, 13, 13], fill=INK)
    p.draw.ellipse([2, 2, 12, 12], fill=GOLD[2])
    p.draw.ellipse([5, 5, 9, 9], fill=INK)
    p.letters(3, 3, ["..lll", ".l...", "l....", "l....", "l...."], {"l": GOLD[3]})
    for n in range(11): p.fill(9 + n, 11 + n, 13 + n if n < 10 else 21, 12 + n, INK)
    for left, top in ((15, 12), (18, 15)): p.fill(left, top, left + 4, top + 4, INK)
    for n in range(10): p.fill(10 + n, 11 + n, 11 + n, 11 + n, GOLD[2]); p.dots([(12 + n, 12 + n)], GOLD[1])
    for left, top in ((16, 13), (19, 16)): p.fill(left, top + 1, left + 2, top + 2, GOLD[2]); p.line(left, top, left + 2, top, GOLD[3])
    p.dots([(11, 10), (10, 11), (12, 11)], GOLD[2])


def agents(p):
    """A letter with a red seal."""
    p.box(1, 4, 22, 20, [CASE[1], CASE[2], (240, 230, 216), CREAM])
    for n in range(10):
        p.dots([(2 + n, 5 + n * 7 // 9), (21 - n, 5 + n * 7 // 9)], CASE[0])
        p.dots([(2 + n, 6 + n * 7 // 9), (21 - n, 6 + n * 7 // 9)], CASE[2])
    p.line(2, 19, 7, 14, CASE[2]); p.line(21, 19, 16, 14, CASE[2])
    p.draw.ellipse([7, 8, 16, 17], fill=INK)
    p.draw.ellipse([8, 9, 15, 16], fill=RED[1])
    p.draw.ellipse([9, 9, 14, 14], fill=RED[2])
    p.letters(10, 10, ["C..C", "C..C", ".CC.", ".CC."], {"C": RED[0]})
    p.dots([(9, 11), (10, 9)], RED[3])


def help(p):
    """A closed book with a ribbon."""
    p.box(4, 1, 20, 22, LILAC)
    p.fill(5, 18, 19, 21, INK); p.fill(6, 18, 19, 20, CREAM); p.line(6, 19, 19, 19, CASE[2])
    p.fill(5, 2, 6, 17, LILAC[1]); p.line(7, 2, 7, 17, LILAC[0])
    p.letters(11, 5, [".CCC.", "C...C", "....C", "..CC.", "..C..", ".....", "..C.."], {"C": CREAM})
    p.fill(15, 18, 17, 23, RED[2]); p.dots([(16, 23)], (0, 0, 0, 0)); p.line(17, 18, 17, 23, RED[1])


def undo(p):
    """An hourglass whose sand is blood."""
    p.box(4, 1, 19, 4, GOLD); p.box(4, 19, 19, 22, GOLD)
    for y in range(5, 19):
        half = [6, 6, 6, 5, 4, 3, 2, 2, 3, 4, 5, 6, 6, 6][y - 5]
        p.line(11 - half, y, 12 + half, y, INK)
        p.line(12 - half, y, 11 + half, y, (70, 62, 120))
        p.dots([(12 - half, y)], LILAC[3])
    for y, half in ((8, 4), (9, 3), (10, 2), (16, 3), (17, 5), (18, 5)): p.line(12 - half, y, 11 + half, y, RED[2])
    p.fill(11, 10, 12, 15, RED[2]); p.line(8, 8, 15, 8, RED[3])
    p.line(7, 18, 16, 18, RED[1])


def changes(p):
    """A word crossed out, and a new one: what :s shows while you type."""
    p.box(2, 1, 21, 22, [CASE[1], CASE[2], CREAM, CREAM])
    p.fill(4, 5, 11, 6, CASE[1]); p.fill(13, 5, 18, 6, LILAC[2])
    p.fill(4, 10, 13, 11, RED[2]); p.line(3, 9, 14, 9, RED[1])
    p.fill(4, 14, 16, 16, TEAL[2]); p.line(4, 16, 16, 16, TEAL[1])
    p.fill(4, 19, 9, 19, CASE[1]); p.fill(11, 19, 17, 19, CASE[2])


def preview(p):
    """A page with a picture of the night in it."""
    p.box(2, 1, 21, 22, [CASE[1], CASE[2], CREAM, CREAM])
    p.fill(4, 3, 12, 4, INK)
    p.fill(4, 7, 19, 15, LILAC[0]); p.fill(13, 8, 16, 11, RED[2]); p.dots([(13, 8), (16, 8), (13, 11), (16, 11)], LILAC[0])
    for x, top in ((4, 13), (5, 12), (6, 11), (7, 10), (8, 11), (9, 12), (10, 13), (11, 14), (12, 13), (13, 14), (16, 14), (17, 13), (18, 12), (19, 13)):
        p.line(x, top, x, 15, INK)
    p.line(4, 18, 18, 18, CASE[1]); p.line(4, 20, 14, 20, CASE[1])


def keys(p):
    """A key of the keyboard, pressed."""
    p.draw.polygon([(3, 2), (20, 2), (23, 21), (0, 21)], fill=INK)
    p.draw.polygon([(4, 3), (19, 3), (22, 20), (1, 20)], fill=RED[1])
    p.draw.polygon([(1, 18), (22, 18), (22, 20), (1, 20)], fill=RED[0])
    p.fill(5, 3, 18, 15, RED[2]); p.line(5, 3, 18, 3, RED[3]); p.line(5, 3, 5, 15, RED[3])
    p.letters(9, 6, [".CCC.C", "C...CC", "C....C", "C...CC", ".CCC.C", ".....C", ".CCCC."], {"C": CREAM})


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent.parent / "website/pictures"
    for draw in (tree, terminal, many_files, many_cursors, themes, server, agents, help, undo, changes, preview, keys):
        picture = Picture()
        draw(picture)
        picture.image.resize((144, 144), Image.NEAREST).save(folder / f"{draw.__name__}.webp", lossless=True, quality=100, method=6)
