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
    return f"file://{repository}"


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
    shutil.rmtree(folder / "server")
    session = Session(iv, ["a.js"], folder)
    session.type("gccjgcc:wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == "// one\n// two\n"


def test_says_which_plugin_it_cannot_get(iv, folder):
    write_settings(folder, f'iv.pack.add("file://{folder}/nothing.git")')
    session = Session(iv, [], folder)
    session.wait_for("Can't get the plugin nothing: ")
    session.type("ihello")
    session.wait_for("hello")
    session.type("\x1b:q!\r")
    assert session.exit_code() == 0
