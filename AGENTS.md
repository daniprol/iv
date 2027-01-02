# For coding agents

iv is a modal editor for the terminal and the desktop, written in Blood and set up in Lua.

Read these before you change something:

1. `docs/rfc.md`: how iv is built, and why.
2. `docs/plan.md`: your workstream, which folders it owns, and when it is done.
3. `docs/blood-style.md`: how we write Blood.

Skills: `iv-code` before you write Blood, `iv-feature` to add a command, an option or a feature, `blood` for the language.

Rules that always hold:

- The main loop never waits. Slow work is a `Request` for the package `workers`.
- `edit`, `vim`, `iv`, `view` and `script` have `caps: []`. Don't add any.
- Only `script` knows luna. Only `parser` and `desktop` have C code.
- Change the folders of your workstream. For others, send a small pull request of its own.
- Run `tools/check.sh` before you push. It builds, because `blood check` alone misses some errors.
- Merge with `tools/merge.sh NUMBER`, and never in another way. The first time, it asks for the checks on a Mac. When they are green, run it again.
- Don't copy code from other editors. Learn from how they behave.
- Say what you tested and what you didn't.
