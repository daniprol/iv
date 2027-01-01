"""Colours and text objects of code. Both come from a worker, while somebody types."""

from session import Session

FUNCTION = """
@sealed
export class Shop{} extends Base {{
    async cheapest(kind: string): Promise<Product | undefined> {{
        return /^a+$/.test(kind) ? undefined : `one ${{kind}}`;
    }}
}}
"""


def test_types_in_the_middle_of_code(iv, folder):
    """The worker reads the code again after each key, and the window begins in the middle of a class."""
    file = folder / "shop.ts"
    file.write_text("".join(FUNCTION.format(i) for i in range(5000)))
    session = Session(iv, [str(file)], folder)
    session.wait_for("Shop0 ")
    session.type("20000G")
    session.wait_for("Shop2857 ")
    for letter in "const a = `${1":
        session.type("O" + letter + "\x1b")
        session.type("\x05")
    session.type(":filetype\r")
    session.wait_for("typescript")
    session.type(":q!\r")
    assert session.exit_code() == 0


def test_deletes_a_function(iv, folder):
    """Several commands at once. Each one needs to know what the one before it has left."""
    file = folder / "shop.py"
    file.write_text("@cache\ndef one(a, b):\n    return a\n\ndef two(a, b):\n    return b\n")
    session = Session(iv, [str(file)], folder)
    session.type("jdaf" "jfadaa" "jcifpass\x1b" ":wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == "\ndef two(b):\n    pass\n"


def test_folds(iv, folder):
    """All keys at once: closes a function, deletes it as one line, and closes everything that is left."""
    file = folder / "shop.py"
    file.write_text("def one(a):\n    b()\n    return a\n\n\ndef two(a):\n    b()\n    return a\n")
    session = Session(iv, [str(file)], folder)
    session.type("jzcdd" "zM")
    session.wait_for("def two(a): ⋯ 2 lines")
    session.type("zR")
    session.wait_until(lambda screen: "⋯" not in screen.text() and "return a" in screen.text(), "an open function")
    session.type(":wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == "\n\ndef two(a):\n    b()\n    return a\n"


def test_indents_code(iv, folder):
    """Enter and `else` find the depth of a line, with the four spaces that the file has already."""
    file = folder / "settings.lua"
    file.write_text("if a then\n    b()\nend\n")
    session = Session(iv, [str(file)], folder)
    session.type("jA\rif c then\rd()\relse\re()\rend\x1b:wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == (
        "if a then\n    b()\n    if c then\n        d()\n    else\n        e()\n    end\nend\n"
    )


def test_indents_old_code(iv, folder):
    """`=` with a motion, for a selection, and for the whole file. The steps are as wide as most lines of the file have them."""
    file = folder / "shop.js"
    file.write_text("one(() => {\n  two();\n});\n\nif (a) {\nb(`\n  c\n`);\n      if (d) {\ne();\n}\n}\n")
    session = Session(iv, [str(file)], folder)
    session.type("4j=apG" "ggjVj>gg=G" ":wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == (
        "one(() => {\n  two();\n});\n\nif (a) {\n  b(`\n  c\n`);\n  if (d) {\n    e();\n  }\n}\n"
    )
