"""Settings and plugins in Lua, in the running program."""

import shutil
import subprocess
from pathlib import Path

from session import Session

PLUGINS = Path(__file__).parents[2] / "docs/lua/plugins"


def write_settings(folder, source):
    (folder / "iv").mkdir(exist_ok=True)
    (folder / "iv/init.lua").write_text(source)


def test_broken_settings_still_give_an_editor(iv, folder):
    """Also if they never end. The message names the file and the line."""
    for source, problem in [
        ("iv.opt.number = true\niv.opt.nmuber = true", "~/iv/init.lua:2: There is no option nmuber."),
        ("iv.opt.number = true\nlocal = 3", "~/iv/init.lua:2:"),
        ("iv.opt.number = true\nwhile true do end", "~/iv/init.lua:2: this script ran for too long"),
    ]:
        write_settings(folder, source)
        session = Session(iv, [], folder)
        session.wait_for(problem)
        session.type("ihello")
        session.wait_for("hello")
        session.type("\x1b:q!\r")
        assert session.exit_code() == 0


def test_opens_and_saves_the_settings_of_somebody_new(iv, folder):
    """Their folder doesn't exist yet. The keys are those that a terminal sends for Ctrl-Shift-comma and Ctrl-Shift-S."""
    session = Session(iv, [], folder)
    session.type("\x1b[44;6u")
    session.wait_for("init.lua")
    session.type("iiv.opt.number = true\x1b[115;6u")
    session.wait_for("Saved")
    session.type("\x1b:q\r")
    assert session.exit_code() == 0
    assert (folder / "iv/init.lua").read_text().strip() == "iv.opt.number = true"


def test_runs_the_settings_of_a_project_only_after_trust(iv, folder):
    """And asks again when they have changed."""
    project = folder / ".iv.lua"
    project.write_text('iv.opt.number = true print("from the project")')
    session = Session(iv, [], folder)
    session.wait_for("This folder has settings")
    assert "from the project" not in session.screen.text()
    session.type(":trust\r")
    session.wait_for("from the project")
    session.type(":q\r")
    assert session.exit_code() == 0

    session = Session(iv, [], folder)
    session.wait_for("from the project")
    session.type(":q\r")
    assert session.exit_code() == 0

    project.write_text('print("something new")')
    session = Session(iv, [], folder)
    session.wait_for("This folder has settings")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_runs_settings_again(iv, folder):
    """`:reload` forgets what isn't there any more."""
    write_settings(folder, 'iv.keymap.set("n", "x", function() print("first") end)')
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.type("x")
    session.wait_for("first")
    write_settings(folder, 'iv.keymap.set("n", "s", function() print("second") end)')
    session.type(":reload\r")
    session.wait_for("Your settings ran again.")
    session.type("x")
    session.type("s")
    session.wait_for("second")
    assert "first" not in session.screen.text()
    session.type(":q\r")
    assert session.exit_code() == 0


def test_applies_settings_when_somebody_saves_them(iv, folder):
    """Without a picture in between that has none of them, and without a key that does what Vim does."""
    write_settings(folder, 'iv.opt.number = true\niv.keymap.set("n", "x", function() print("old") end)\n')
    (folder / "iv/lua").mkdir()
    for i in range(20):
        (folder / f"iv/lua/part{i}.lua").write_text("return " + "{}")
    (folder / "a.txt").write_text("one\ntwo\n")
    session = Session(iv, ["a.txt"], folder, columns=120)
    session.wait_for("  1 one")
    session.type(":vsplit iv/init.lua\r")
    session.wait_for("old")
    # All of it at once, so that the last keys come while the new settings run.
    parts = "".join(f'require("part{i}")\r' for i in range(20))
    session.type(f'ggO{parts}iv.opt.cursorline = true\x1b:%s/old/new/\r:w\r\x17lxxx')

    def applies(screen):
        assert any("  1 one" in line for line in screen.lines()), session.picture()
        return "new" in screen.lines()[-1]

    session.wait_until(applies, "the new keymap")
    session.type(":qa\r")
    assert session.exit_code() == 0
    assert (folder / "a.txt").read_text() == "one\ntwo\n"


def test_keeps_the_old_settings_after_a_mistake(iv, folder):
    """Also if another program has made it, and until somebody repairs it."""
    good = 'iv.opt.number = true\niv.keymap.set("n", "x", function() print("mine") end)\n'
    write_settings(folder, good)
    (folder / "a.txt").write_text("one\n")
    session = Session(iv, ["a.txt"], folder, columns=120)
    session.wait_for("  1 one")
    write_settings(folder, "iv.opt.cursorline = true\niv.opt.number = = false\n")
    session.wait_for("iv/init.lua:2:")
    session.wait_for("Your old settings stay until you repair this.")
    session.type("x")
    session.wait_for("mine")
    assert "  1 one" in session.screen.text()
    write_settings(folder, good.replace("mine", "repaired"))
    session.wait_for("Your new settings apply.")
    session.type("x")
    session.wait_for("repaired")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_follows_the_settings_of_a_project(iv, folder):
    """What somebody writes there in iv applies. What another program writes there waits for `:trust`."""
    (folder / "a.txt").write_text("one\n")
    session = Session(iv, ["a.txt"], folder, columns=120)
    session.wait_for("one")
    session.type(":e .iv.lua\riiv.opt.number = true\x1b:w\r")
    session.wait_for("  1 iv.opt.number")
    (folder / ".iv.lua").write_text('iv.opt.number = true\nprint("from a stranger")\n')
    session.wait_for("This folder has settings")
    assert "  1 iv.opt.number" in session.screen.text()
    assert "from a stranger" not in session.screen.lines()[-1]
    session.type(":trust\r")
    session.wait_until(lambda screen: "from a stranger" in screen.lines()[-1], "the message of the settings")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_plugins_change_a_file(iv, folder):
    """The three plugins together, from their own files."""
    write_settings(folder, 'require("surround") require("comment") require("autopairs")')
    shutil.copytree(PLUGINS, folder / "iv/lua")
    file = folder / "a.js"
    file.write_text("one\ntwo\n")
    session = Session(iv, [str(file)], folder)
    session.wait_for("one")
    session.type('yss"')
    session.wait_for('"one"')
    session.type("jgcc")
    session.wait_for("// two")
    session.type("Acall(1")
    session.wait_for("call(1)")
    session.type("\x1b:wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == '"one"\n// twocall(1)\n'


def test_a_script_waits_for_a_program(iv, folder):
    write_settings(folder, """
        iv.command("who", function()
          local result = iv.run({ "sh", "-c", "sleep 0.2; printf done" })
          print("it is " .. result.output)
        end)
    """)
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.type(":who\r")
    # The editor goes on in the meantime.
    session.type("ihello")
    session.wait_for("hello")
    assert "it is done" not in session.screen.text()
    session.wait_for("it is done")
    session.type("\x1b:q!\r")
    assert session.exit_code() == 0


def test_chooses_from_the_list_of_a_script(iv, folder):
    write_settings(folder, """
        iv.command("fruit", function()
          local fruits = { "apple", "banana", "cherry" }
          local place = iv.picker.choose("Fruits", fruits)
          print("You took " .. (fruits[place] or "nothing"))
        end)
    """)
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.type(":fruit\rban")
    session.wait_for("banana")
    session.type("\r")
    session.wait_for("You took banana")
    session.type(":fruit\r")
    session.wait_for("cherry")
    session.type("\x1b")
    session.wait_for("You took nothing")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_lists_commits_with_a_picker_of_a_plugin(iv, folder):
    """The example of the help: with a preview from a program, and a key of its own."""
    git = ["git", "-C", str(folder), "-c", "user.name=Ada", "-c", "user.email=ada@example.com"]
    subprocess.run([*git, "init", "-q"], check=True)
    for title in ["Plant a tree", "Water the tree"]:
        (folder / "garden.txt").write_text(title)
        subprocess.run([*git, "add", "garden.txt"], check=True)
        subprocess.run([*git, "commit", "-q", "-m", title], check=True)
    write_settings(folder, (PLUGINS / "commits.lua").read_text())
    session = Session(iv, ["garden.txt"], folder, rows=30, columns=120)
    session.wait_for("NORMAL")
    session.type(":commits\rplant")
    session.wait_for("+Plant a tree")
    session.wait_for("Check out")
    session.type("\x0f")
    # Git is another program, and takes as long as it wants. It writes down where it is when the files are there.
    session.wait_until(lambda _: not (folder / ".git/HEAD").read_text().startswith("ref:"), "the old commit")
    assert (folder / "garden.txt").read_text() == "Plant a tree"
    session.type(":q!\r")
    assert session.exit_code() == 0


def test_changes_a_file_before_it_is_saved(iv, folder):
    """With Lua alone, and with a program. `:wq` waits for both, and a program that never ends holds it up only for a while."""
    write_settings(folder, """
        iv.on("before_save", function(event)
          local buffer = event.buffer
          if event.path:match("%.txt$") then
            buffer:replace(0, buffer:length(), (buffer:text():gsub("[ \\t]+\\n", "\\n")))
          elseif event.path:match("%.list$") then
            buffer:replace(0, buffer:length(), iv.run({ "sh", "-c", "sleep 0.3; sort" }, { input = buffer:text() }).output)
          else
            iv.run({ "sleep", "100" })
          end
        end)
    """)
    for name, before, after in [
        ("a.txt", "b  \na\n", "xb\na\n"), ("a.list", "b\na\n", "a\nxb\n"), ("a.other", "b  \na\n", "xb  \na\n"),
    ]:
        file = folder / name
        file.write_text(before)
        session = Session(iv, [str(file)], folder)
        session.wait_for("b")
        session.type("ix\x1b:wq\r")
        assert session.exit_code() == 0
        assert file.read_text() == after


def test_waits_for_the_longer_keymap(iv, folder):
    write_settings(folder, """
        iv.opt.timeoutlen = 300
        iv.keymap.set("n", "gc", function() print("short") end)
        iv.keymap.set("n", "gcc", function() print("long") end)
        iv.keymap.set("i", "jk", "<Esc>")
    """)
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.type("gcc")
    session.wait_for("long")
    session.type("gc")
    session.wait_for("short")
    session.type("gcihello j")
    session.wait_for("hello j")
    session.type("jk")
    session.wait_for("NORMAL")
    session.type(":q!\r")
    assert session.exit_code() == 0
