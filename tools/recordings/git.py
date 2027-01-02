"""Git: review, stage, commit, push, and the history."""

import project
from recording import WORK, Recording

folder = project.make(WORK / "git", WORK / "node_modules")


def change(file, *replacements):
    text = (folder / file).read_text()
    for old, new in replacements:
        assert old in text, old
        text = text.replace(old, new)
    (folder / file).write_text(text)


change(
    "src/server.ts",
    ('"node:fs/promises"\n', '"node:fs/promises"\nimport { join, normalize } from "node:path"\n'),
    (
        "    const path = options.root + req.url\n",
        '    const { pathname } = new URL(req.url ?? "/", "http://localhost")\n'
        "    const path = join(options.root, normalize(pathname))\n",
    ),
    ('end("not found")', 'end("There is no such file.")'),
)
change("src/types.ts", ('  css: "text/css",\n', '  css: "text/css",\n  js: "text/javascript",\n'))
change("src/server.test.ts", ("server.close()", 'server.on("listening", () => server.close())'))

iv = Recording(folder, "src/server.ts")
iv.wait_for("NORMAL")
iv.hold(3)
iv.type("16G", 0.01)
iv.hold(0.5)

iv.say("Space g d", "Review all your changes as one text")
iv.begin()
iv.hold(1)
iv.type(" gd", 0.16)
iv.wait_for("Review")
iv.hold(1.3)
for _ in range(3):
    iv.type("]c", 0.1)
    iv.hold(0.5)
iv.hold(0.7)
iv.type(":q\r", 0.08)
iv.hold(0.3)

iv.say("Space g g", "Stage a file, one change, or only some lines")
iv.hold(0.4)
iv.type(" gg", 0.14)
iv.wait_for("Recent commits")
iv.hold(1.2)
iv.type("\t")
iv.hold(1.3)
iv.type("jjjj", 0.14)
iv.hold(0.3)
iv.type("s")
iv.wait_for("Staged a part")
iv.hold(1.3)
iv.type(":3\r", 0.02)
iv.hold(0.2)
iv.type("s")
iv.wait_for("Staged 3 files")
iv.hold(1.5)

iv.say("c c", "Write the commit right here")
iv.hold(0.5)
iv.type("c")
iv.hold(1.3)
iv.type("c")
iv.wait_for("COMMIT_EDITMSG")
iv.hold(1)
iv.type("i", 0.1)
iv.type("Keep requests inside the folder", 0.05)
iv.type("\x1b")
iv.hold(0.9)
iv.type(":wq\r", 0.14)
iv.wait_for("Nothing has changed")
iv.hold(1.6)

iv.say("p p", "Push the branch")
iv.hold(0.5)
iv.type("p")
iv.hold(1.7)
iv.type("p")
iv.wait_for("Pushed to")
iv.hold(1.8)

iv.say("l", "Read the history, with its branches")
iv.hold(0.3)
iv.type("/Recent\r", 0.02)
iv.type("l")
iv.wait_for("History")
iv.hold(3)
iv.save("git")
