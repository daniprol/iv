#!/usr/bin/env python3
"""Writes random patterns for random texts into cases/random.txt. They find mistakes that nobody thinks of.

The same number always gives the same cases: ./make_random_cases.py 1 1200
"""
import random
import sys

CHARACTERS = ["a", "b", "a", "b", ".", "\\w", "[ab]", "[^a]", "\\_[^b]", "\\_.", "\\n", " ", "é", "\\s", "\\_s"]
PLACES = ["^", "$", "\\_^", "\\_$", "\\<", "\\>", "\\zs", "\\ze"]
REPEATS = ["*", "\\+", "\\=", "\\{2}", "\\{1,2}", "\\{-}", "\\{-1,}", "\\{,2}", "\\{-,2}"]
LOOKS = ["\\@=", "\\@!", "\\@<=", "\\@<!", "\\@>", "\\@1<="]


class Writer:
    def __init__(self, seed):
        self.random = random.Random(seed)
        self.groups = 0
        self.has_first = False

    def pattern(self):
        self.groups = 0
        self.has_first = False
        return self.branches(2)

    def branches(self, depth):
        separators = ["\\|"] * 3 + ["\\&"]
        text = self.sequence(depth)
        while self.random.random() < 0.25:
            text += self.random.choice(separators) + self.sequence(depth)
        return text

    def sequence(self, depth):
        return "".join(self.piece(depth) for _ in range(self.random.randint(1, 3)))

    def piece(self, depth):
        kind = self.random.random()
        if kind < 0.12:
            return self.random.choice(PLACES)
        if kind < 0.16 and self.has_first:
            return "\\1"
        if kind < 0.45 and depth > 0:
            atom = self.group(depth - 1)
            if self.random.random() < 0.3:
                return atom + self.random.choice(LOOKS)
        else:
            atom = self.random.choice(CHARACTERS)
        return atom + self.random.choice(REPEATS) if self.random.random() < 0.4 else atom

    def group(self, depth):
        if self.groups == 9 or self.random.random() < 0.4:
            return "\\%(" + self.branches(depth) + "\\)"
        self.groups += 1
        number = self.groups
        text = "\\(" + self.branches(depth) + "\\)"
        self.has_first = self.has_first or number == 1
        return text

    def text(self):
        letters = ["a", "a", "b", "b", " ", "\\n", "é"]
        return "".join(self.random.choice(letters) for _ in range(self.random.randint(0, 9)))


def main():
    writer = Writer(int(sys.argv[1]))
    with open("cases/random.txt", "w", encoding="utf-8") as file:
        file.write(f"# Written by make_random_cases.py {sys.argv[1]} {sys.argv[2]}.\n")
        for _ in range(int(sys.argv[2])):
            file.write(f"text: {writer.text()}\n{writer.pattern()}\n")


main()
