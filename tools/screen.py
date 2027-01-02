"""A terminal without a window: it reads what a program writes, and knows what a person would see.

It understands the codes that text editors use. It stops at a code that it doesn't know, because guessing would make a
test pass or fail for the wrong reason.
"""

import base64
import codecs
import re
import unicodedata

# One thing that a program can write: a code such as "\x1b[2J", a control character, or plain text.
TOKEN = re.compile(
    r"\x1b\[(?P<marks>[<-?]*)(?P<numbers>[0-9:;]*)(?P<between>[ -/]*)(?P<name>[@-~])"
    r"|\x1b(?P<kind>[\]P_^X])(?P<message>.*?)(?:\x07|\x1b\\)"
    r"|\x1b(?P<escape>[ -/]*[0-OQ-WYZ\\`-~])"
    r"|(?P<control>[\x00-\x1a\x1c-\x1f\x7f])"
    r"|(?P<text>[^\x00-\x1f\x7f\x1b]+)",
    re.DOTALL,
)

# Codes that change colours, keys or the cursor's shape, and not which letters are where.
WITHOUT_LETTERS = {"m", "q", "n", "t", "u", "g"}

BLANK = " "
# What the second cell of a wide character contains.
COVERED = ""


class Screen:
    def __init__(self, rows, columns, name=""):
        self.rows, self.columns = rows, columns
        # What it says when a program asks for its name and version, such as "kitty(0.40.0)". Most terminals say nothing.
        self.name = name
        # Whether it says that it can draw a wavy line under letters. It doesn't show any.
        self.has_wavy_lines = False
        # The images that the program has sent: the number of each and its file. And where it shows them: the number and a
        # second one, with the numbers of the code, and the row and the column.
        self.images = {}
        self.shown_images = {}
        self._image_on_its_way = None
        self.cells = self._empty(rows)
        # Counted from 0.
        self.row, self.column = 0, 0
        # Programs can ask the terminal things. Whoever owns the screen sends these answers back.
        self.answers = b""
        # True while the program is in the middle of a picture, and has said so.
        self.is_half_drawn = False
        # True between "\x1b[?1049h" and "\x1b[?1049l", where editors live, and the shell's text is kept.
        self.is_alternate = False
        self.is_cursor_visible = True
        # The codes that are switched on, such as "2004" for pasting.
        self.modes = set()
        # How often the program has rung the bell.
        self.bells = 0
        self._scroll_top, self._scroll_bottom = 0, rows - 1
        self._saved_cursor = (0, 0)
        self._behind = None
        self._rest = ""
        self._decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")

    def lines(self):
        """The text of each row, without the spaces at its end."""
        return ["".join(row).rstrip() for row in self.cells]

    def text(self):
        return "\n".join(self.lines())

    def resize(self, rows, columns):
        """Keeps what fits. The program draws the rest again."""
        kept = [(row + [BLANK] * columns)[:columns] for row in self.cells[:rows]]
        self.rows, self.columns = rows, columns
        self.cells = kept + self._empty(rows - len(kept))
        self._scroll_top, self._scroll_bottom = 0, rows - 1
        self._move(self.row, self.column)

    def feed(self, output):
        """Takes bytes as the program wrote them. They can end in the middle of a code or a letter."""
        written = self._rest + self._decoder.decode(output)
        position = 0
        while position < len(written):
            token = TOKEN.match(written, position)
            if not token:
                break
            self._take(token)
            position = token.end()
        self._rest = written[position:]

    def _take(self, token):
        if token["text"]:
            for character in token["text"]:
                self._put(character)
        elif token["control"]:
            self._control(token["control"])
        elif token["name"]:
            self._code(token)
        elif token["escape"]:
            self._escape(token["escape"])
        else:
            self._message(token["kind"], token["message"])

    # Letters

    def _put(self, character):
        width = width_of(character)
        if width == 0:
            self._join_to_last(character)
            return
        if self.column + width > self.columns:
            self._move(self.row, 0)
            self._line_feed()
        self._uncover(self.column)
        self._uncover(self.column + width - 1)
        self.cells[self.row][self.column] = character
        if width == 2:
            self.cells[self.row][self.column + 1] = COVERED
        self.column += width

    def _join_to_last(self, character):
        """Accents and the like don't get a cell of their own."""
        column = self.column - 1
        while column > 0 and self.cells[self.row][column] == COVERED:
            column -= 1
        if column >= 0:
            self.cells[self.row][column] += character

    def _uncover(self, column):
        """Writing over one half of a wide character removes the other half."""
        row = self.cells[self.row]
        if row[column] == COVERED:
            row[column - 1] = row[column] = BLANK
        elif column + 1 < self.columns and row[column + 1] == COVERED:
            row[column + 1] = BLANK

    # Control characters and short codes

    def _control(self, character):
        # After the last column, the cursor is outside until the next letter. Every movement counts from inside.
        column = min(self.column, self.columns - 1)
        if character in "\n\v\f":
            self._line_feed()
        elif character == "\r":
            self.column = 0
        elif character == "\b":
            self.column = max(column - 1, 0)
        elif character == "\t":
            self.column = min((column // 8 + 1) * 8, self.columns - 1)
        elif character == "\a":
            self.bells += 1

    def _line_feed(self):
        if self.row == self._scroll_bottom:
            self._scroll(self._scroll_top, 1)
        elif self.row < self.rows - 1:
            self.row += 1

    def _reverse_line_feed(self):
        if self.row == self._scroll_top:
            self._scroll(self._scroll_top, -1)
        elif self.row > 0:
            self.row -= 1

    def _escape(self, code):
        if code == "7":
            self._saved_cursor = (self.row, self.column)
        elif code == "8":
            self._move(*self._saved_cursor)
        elif code == "D":
            self._line_feed()
        elif code == "E":
            self.column = 0
            self._line_feed()
        elif code == "M":
            self._reverse_line_feed()
        elif code not in ("=", ">", "\\", "(B", ")B"):
            raise ValueError(f"the test terminal doesn't know the code ESC {code}")

    # Codes with numbers, "\x1b[" and more

    def _code(self, token):
        name, marks, between = token["name"], token["marks"], token["between"]
        if marks or between:
            self._private_code(name, marks, between, token["numbers"])
            return
        numbers = [int(part.split(":")[0] or 0) for part in token["numbers"].split(";")]
        # For most codes, nothing and 0 both mean 1.
        count = max(numbers[0], 1)
        row, column = self.row, min(self.column, self.columns - 1)
        if name in "Hf":
            self._move(count - 1, max(numbers[1], 1) - 1 if len(numbers) > 1 else 0)
        elif name == "A":
            self._move(row - count, column)
        elif name in "Be":
            self._move(row + count, column)
        elif name in "Ca":
            self._move(row, column + count)
        elif name == "D":
            self._move(row, column - count)
        elif name == "E":
            self._move(row + count, 0)
        elif name == "F":
            self._move(row - count, 0)
        elif name in "G`":
            self._move(row, count - 1)
        elif name == "d":
            self._move(count - 1, column)
        elif name == "J":
            self._clear_screen(numbers[0])
        elif name == "K":
            self._clear_line(numbers[0])
        elif name == "X":
            self._blank(row, column, column + count)
        elif name == "@":
            self._shift_line(column, [BLANK] * count + self.cells[row][column:])
        elif name == "P":
            self._shift_line(column, self.cells[row][column + count:])
        elif name == "L":
            self._scroll(row, -count)
        elif name == "M":
            self._scroll(row, count)
        elif name == "S":
            self._scroll(self._scroll_top, count)
        elif name == "T":
            self._scroll(self._scroll_top, -count)
        elif name == "b":
            last = self.cells[row][self.column - 1]
            for _ in range(count):
                self._put(last)
        elif name == "r":
            bottom = numbers[1] if len(numbers) > 1 and numbers[1] else self.rows
            self._scroll_top, self._scroll_bottom = count - 1, min(bottom, self.rows) - 1
            self._move(0, 0)
        elif name == "s":
            self._saved_cursor = (self.row, self.column)
        elif name == "c":
            # "What are you?" A terminal of the kind that everybody imitates.
            self.answers += b"\x1b[?62;22c"
        elif name == "n" and numbers[0] == 5:
            # "Are you well?" Neovim waits for this answer before it draws.
            self.answers += b"\x1b[0n"
        elif name == "n" and numbers[0] == 6:
            self.answers += f"\x1b[{row + 1};{column + 1}R".encode()
        elif name not in WITHOUT_LETTERS and name not in "hl":
            raise ValueError(f"the test terminal doesn't know the code {token[0]!r}")

    def _private_code(self, name, marks, between, numbers):
        if marks == "?" and name in "hl" and not between:
            for mode in numbers.split(";"):
                self._switch(mode, name == "h")
        elif marks == "?" and name == "p":
            # "Do you know this mode?" We know 2026, which says where a picture starts and ends.
            self.answers += f"\x1b[?{numbers};{2 if numbers == '2026' else 0}$y".encode()
        elif marks == ">" and name == "q":
            if self.name:
                self.answers += f"\x1bP>|{self.name}\x1b\\".encode()
        elif name not in WITHOUT_LETTERS and name not in "cp":
            raise ValueError(f"the test terminal doesn't know the code ESC [ {marks}{numbers}{between}{name}")

    def _switch(self, mode, on):
        (self.modes.add if on else self.modes.discard)(mode)
        if mode == "2026":
            self.is_half_drawn = on
        elif mode == "25":
            self.is_cursor_visible = on
        elif mode == "1049" and on != self.is_alternate:
            self._switch_screen(on)

    def _switch_screen(self, to_alternate):
        self.is_alternate = to_alternate
        if to_alternate:
            self._behind = (self.cells, self.row, self.column)
            self.cells = self._empty(self.rows)
        else:
            self.cells, self.row, self.column = self._behind
            # The size can have changed in between.
            self.resize(self.rows, self.columns)

    def _message(self, kind, message):
        """Longer messages, such as the title of the window. We only answer the questions."""
        if kind == "]" and message.startswith("11;?"):
            self.answers += b"\x1b]11;rgb:0000/0000/0000\x1b\\"
        elif kind == "]" and message.startswith("10;?"):
            self.answers += b"\x1b]10;rgb:ffff/ffff/ffff\x1b\\"
        elif kind == "P" and message == "$qm" and self.has_wavy_lines:
            # "How do letters look now?" Programs ask that right after they have switched a wavy line on.
            self.answers += b"\x1bP1$r0;4:3m\x1b\\"
        elif kind == "P" and message.startswith("+q"):
            self.answers += b"\x1bP0+r\x1b\\"
        elif kind == "_" and message.startswith("G"):
            self._image(message[1:])

    def _image(self, message):
        """kitty's codes for images. https://sw.kovidgoyal.net/kitty/graphics-protocol"""
        settings, _, content = message.partition(";")
        values = dict(part.split("=") for part in settings.split(","))
        action = values.get("a")
        if self._image_on_its_way:
            if action:
                raise ValueError(f"an image isn't complete yet, and here comes {settings}")
            self._image_on_its_way[1].append(content)
        elif action == "t":
            self._image_on_its_way = (values["i"], [content])
        elif action == "p":
            if values["i"] not in self.images:
                raise ValueError(f"there is no image {values['i']}")
            self.shown_images[values["i"], values["p"]] = {**values, "row": self.row, "column": self.column}
        elif action == "d":
            # A capital letter also deletes the image itself.
            self.shown_images = {place: shown for place, shown in self.shown_images.items()
                                 if place[0] != values["i"] or values.get("p", place[1]) != place[1]}
            if values["d"] == "I":
                self.images.pop(values["i"], None)
        else:
            raise ValueError(f"the test terminal doesn't know the code for images {settings}")
        if self._image_on_its_way and values.get("m", "0") == "0":
            number, parts = self._image_on_its_way
            self.images[number] = base64.b64decode("".join(parts))
            self._image_on_its_way = None

    # Helpers

    def _empty(self, rows):
        return [[BLANK] * self.columns for _ in range(rows)]

    def _move(self, row, column):
        self.row = min(max(row, 0), self.rows - 1)
        self.column = min(max(column, 0), self.columns - 1)

    def _blank(self, row, start, end):
        end = min(end, self.columns)
        self.cells[row][start:end] = [BLANK] * (end - start)

    def _clear_line(self, part):
        column = min(self.column, self.columns - 1)
        start, end = [(column, self.columns), (0, column + 1), (0, self.columns)][part]
        self._blank(self.row, start, end)

    def _clear_screen(self, part):
        if part < 2:
            self._clear_line(part)
        rows = {0: range(self.row + 1, self.rows), 1: range(self.row)}.get(part, range(self.rows))
        for row in rows:
            self._blank(row, 0, self.columns)

    def _shift_line(self, column, rest):
        self.cells[self.row] = (self.cells[self.row][:column] + rest + [BLANK] * self.columns)[: self.columns]

    def _scroll(self, top, count):
        """Moves the rows from `top` up, or down if `count` is negative."""
        bottom = self._scroll_bottom + 1
        if not self._scroll_top <= top < bottom:
            return
        size = bottom - top
        new = self._empty(min(abs(count), size))
        rows = self.cells[top:bottom]
        self.cells[top:bottom] = (rows + new)[-size:] if count > 0 else (new + rows)[:size]


def width_of(character):
    """How many cells a character takes."""
    if character < "\u0300":
        return 1
    if unicodedata.combining(character) or unicodedata.category(character) in ("Mn", "Me", "Cf"):
        return 0
    return 2 if unicodedata.east_asian_width(character) in "WF" else 1
