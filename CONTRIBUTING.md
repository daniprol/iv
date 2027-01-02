# Working on iv

iv is written in [Blood](https://github.com/anomalyco/blood). If you know Python or JavaScript but not Blood, start with [Learn Blood with iv](docs/help/inside/learn-blood.md).

## Build it

You need macOS 15 on Apple silicon or Linux, with Clang 16 or newer. In a clone of this repository:

```sh
tools/install_blood.sh
~/.blood/bin/blood run app.main --release -- notes.txt
```

The first command installs Blood, in the version that iv needs, in the folder `~/.blood`.

On Windows, install "Desktop development with C++" of Visual Studio and LLVM first, and then run `tools\install_blood.ps1` instead.

For a window of its own, build the second program, and put `iv-window` in a folder of your `PATH`. Then `iv --window` works too.

```sh
~/.blood/bin/blood build app_window.main --release -o target/iv-window
target/iv-window notes.txt
```

macOS needs nothing else for it. Linux needs more: [In a window](docs/help/guides/window.md#linux) says what.

## Find your way

`app/run.blood` is the main loop, and a good place to start reading, together with `main_loop/session.blood`. From there:

| Folder | What is in it |
|:--|:--|
| `edit` | The text, changes, selections |
| `patterns` | Vim's search patterns |
| `vim` | What keys do: modes and motions |
| `iv` | The editor: buffers, windows, commands, options, keymaps, plugins |
| `view` | Which rows are visible, and how they look |
| `script` | Lua |
| `parser` | What is a function, a text or a comment in a file, in 32 languages |
| `lsp` | What iv and a language server say to each other |
| `workers` | Files, programs and language servers, on other threads |
| `term` | The terminal |
| `window` | The window on the desktop |
| `desktop` | The menu of a Mac, dropped files, notifications |
| `main_loop` | What the terminal and the desktop do in the same way |
| `app`, `app_window` | The programs `iv` and `iv-window`, which put them together |
| `web` | The iv that you can try on the website, as WebAssembly |
| `plugins` | Plugins in Blood that come with iv, such as Git |

- [docs/rfc.md](docs/rfc.md): how iv is built, and why
- [docs/plan.md](docs/plan.md): what gets built, in which order
- [docs/blood-style.md](docs/blood-style.md): how we write Blood, and what surprised us
- [docs/README.md](docs/README.md): all other documents

## Check your change

| Command | What it does |
|:--|:--|
| `tools/check.sh` | Builds iv and runs all tests |
| `tools/bench.sh` | Measures the speed |
| `tools/compare_speed.sh` | Says if it got worse since `main` |

They need Python 3, and `~/.blood/bin` in your `PATH`.

[AGENTS.md](AGENTS.md) has the rules that always hold, such as: the main loop never waits.
The skill in `.claude/skills/blood` is from Blood, and has [its own notice](.claude/skills/blood/LICENSE).
