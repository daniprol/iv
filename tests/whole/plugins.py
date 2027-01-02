"""Plugins in Lua that iv gets from Git, in the running program."""

import shutil

from git_signs import git
from scripts import PLUGINS, write_settings
from session import Session


def make_plugin(folder, name):
    """A repository with one of the plugins in docs/lua/plugins. Answers its address."""
    repository = folder / "server" / f"{name}.git"
    (repository / "lua").mkdir(parents=True)
    shutil.copy(PLUGINS / f"{name}.lua", repository / "lua")
    (repository / "init.lua").write_text(f'require("{name}")\n')
    git(repository, "init", "-q")
    git(repository, "add", ".")
    git(repository, "commit", "-qm", "Start")
    return f"file://{repository.as_posix()}"


def test_gets_plugins_and_uses_them_at_once(iv, folder):
    """The first start gets them, and the second one finds them there."""
    comment, surround = make_plugin(folder, "comment"), make_plugin(folder, "surround")
    write_settings(folder, f"""
        iv.pack.add("{comment}", {{ keys = {{ "gc" }} }})
        iv.pack.add("{surround}")
        require("surround")
    """)
    file = folder / "a.js"
    file.write_text("one\ntwo\n")
    session = Session(iv, ["a.js"], folder)
    session.wait_for("Got comment and surround.")
    session.type("gcc")
    session.wait_for("// one")
    session.type('jyss"')
    session.wait_for('"two"')
    session.type(":q!\r")
    assert session.exit_code() == 0

    # Without the server, and with keys that come faster than the plugin.
    (folder / "server").rename(folder / "another place")
    session = Session(iv, ["a.js"], folder)
    session.type("gccjgcc:wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == "// one\n// two\n"


def test_shows_updates_and_takes_them(iv, folder):
    address = make_plugin(folder, "comment")
    settings = f'iv.pack.add("{address}", {{ keys = {{ "gc" }} }})'
    write_settings(folder, settings)
    session = Session(iv, [], folder)
    session.wait_for("Got comment.")

    repository = folder / "server" / "comment.git"
    (repository / "init.lua").write_text('iv.command("newer", function() print("Newer!") end)\n')
    git(repository, "commit", "-qam", "Add a command")
    session.type(":pluginupdate\r")
    session.wait_for("New: comment.")
    session.type(":plugins\r")
    session.wait_for("Add a command")
    session.type("q:pluginupdate!\r")
    session.wait_for("Got comment.")
    session.type("gc\x1b:newer\r")
    session.wait_for("Newer!")

    write_settings(folder, "")
    session.type(":reload\r")
    session.wait_for("Your settings ran again.")
    session.type(":pluginclean\r")
    session.wait_for("Not in your settings: comment.")
    session.type(":pluginclean!\r")
    session.wait_for("Deleted comment.")
    session.type(":q!\r")
    assert session.exit_code() == 0
    assert "comment" not in (folder / "iv" / "plugins.lock").read_text()


def test_says_which_plugin_it_cannot_get(iv, folder):
    write_settings(folder, f'iv.pack.add("file://{folder.as_posix()}/nothing.git")')
    session = Session(iv, [], folder)
    session.wait_for("Can't get the plugin nothing: ")
    session.type("ihello")
    session.wait_for("hello")
    session.type("\x1b:q!\r")
    assert session.exit_code() == 0


def test_finds_the_pages_of_a_plugin_in_the_help(iv, folder):
    """Its folder is one of ours, so a change is there the next time that the help opens."""
    (folder / "shout/docs").mkdir(parents=True)
    (folder / "shout/init.lua").write_text("")
    (folder / "shout/README.md").write_text("# Shout\n\nMakes words loud. See [the options](docs/options.md).\n")
    options = folder / "shout/docs/options.md"
    options.write_text("# Options of shout\n\nHere you choose the megaphone.\n")
    write_settings(folder, f'iv.pack.add("{folder.as_posix()}/shout")')
    session = Session(iv, [], folder)
    session.type(":help megaphone\r")
    session.wait_for("plugin shout")
    session.type("\r")
    session.wait_for("Here you choose the megaphone.")
    session.type("q")
    options.write_text("# Options of shout\n\nHere you choose the trumpet.\n")
    session.type(":help trumpet\r")
    session.wait_for("plugin shout")
    session.type("\x1b:plugins\r")
    session.wait_for("Your plugins")
    session.type("/shout\r\r")
    session.wait_for("Makes words loud.")
    session.type("q:q\r")
    assert session.exit_code() == 0
