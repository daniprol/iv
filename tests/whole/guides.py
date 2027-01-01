"""Does what the guides of the help say, so that no step in them stops working."""

import re
from pathlib import Path

from session import Session

GUIDES = Path(__file__).parents[2] / "docs/help/start"


def examples(page, language):
    return re.findall(rf"```{language}\n(.*?)```", (GUIDES / page).read_text(), re.DOTALL)


def test_first_ten_minutes(iv, folder):
    """All keys are those of the guide, in its order."""
    page = "first-ten-minutes.md"
    garden = folder / "garden.txt"
    session = Session(iv, ["garden.txt"], folder, rows=24, columns=90)

    def press(keys, first_line):
        session.type(keys)
        session.wait_until(lambda screen: screen.lines()[0] == first_line, f"{first_line!r} after {keys!r}")

    session.wait_for("NORMAL")
    session.type("i")
    session.wait_for("INSERT")
    session.type(examples(page, "text")[0].strip().replace("\n", "\r") + "\x1b")
    session.wait_for("Call the red cross")

    # Move and save. Three words on from the first one is "Plant" in the second line.
    session.type("ggwwG" + "gg0" + "3w")
    session.wait_for(" 2:1 ")
    session.type(":w\r")
    session.wait_for("Saved garden.txt.")
    assert garden.read_text().strip() == examples(page, "text")[0].strip()

    press("gg0", "Water the roses")
    press("x", "ater the roses")
    press("u", "Water the roses")
    press("dd", "Plant three red tulips")
    session.type("p")
    session.wait_until(lambda screen: screen.lines()[1] == "Water the roses", "the line below")
    press("uu", "Water the roses")
    press("gg0ww" + "cwlilies\x1b", "Water the lilies")

    press("ggI- \x1b" + "j.j.j.", "- Water the lilies")
    session.wait_for("- Call the red cross")
    session.type("/red\r")
    session.wait_for("of 2")
    session.type("ncgnwhite\x1b.")
    session.wait_until(lambda screen: screen.text().count("white") == 2, "both changes")
    session.type("ggVj")
    session.wait_for("V-LINE")
    press("d", "- Buy a new blue hose")
    press("u", "- Water the lilies")

    session.type(":settings\r")
    session.wait_for("init.lua")
    session.type("i" + examples(page, "lua")[0].strip().replace("\n", "\r") + "\x1b:w\r")
    session.wait_for("Saved")
    session.type(":reload\r")
    session.wait_for("  1 iv.opt.number")
    session.type(":e garden.txt\r")
    session.wait_for("  1 - Water the lilies")
    session.type(":wq\r")
    assert session.exit_code() == 0
    assert garden.read_text().strip() == "- Water the lilies\n- Plant three white tulips\n- Buy a new blue hose\n- Call the white cross"


def test_coming_from_neovim(iv, folder):
    """The settings of the guide work, and those of Neovim lead to the guide."""
    (folder / "iv").mkdir()
    settings = folder / "iv/init.lua"
    settings.write_text("vim.opt.number = true\n")
    (folder / "notes.txt").write_text("my notes")
    session = Session(iv, ["notes.txt"], folder, columns=150)
    session.wait_for("See :help coming from Neovim")
    # The search has the guide at the top, with a preview.
    session.type(":help coming from Neovim\r")
    session.wait_for("Your fingers know iv already")
    session.type("\r")
    session.wait_for("Help › Coming from Neovim")
    session.type("q")
    _, moved, trim = examples("from-neovim.md", "lua")
    settings.write_text(moved + trim)
    session.type(":reload\r")
    session.wait_for("Your settings ran again.")
    session.wait_for(" 1  my notes")
    session.type(" ff")
    session.wait_for("Files")
    session.type("\x1b")
    # The space bar and w save, and the blanks are gone from the file too.
    session.type("Aone  \r")
    session.wait_for("INSERT")
    session.type("\x1b")
    session.wait_for("NORMAL")
    session.type(" w")
    session.wait_for("Saved")
    session.type(":qa\r")
    assert session.exit_code() == 0
    assert (folder / "notes.txt").read_text().startswith("my notesone\n")
