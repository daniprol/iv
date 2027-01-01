"""Colours of code, which come from a worker while somebody types."""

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
