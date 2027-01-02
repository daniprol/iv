<p align="center">
  <img src="art/banner.webp" alt="iv: an old computer with the letters iv on its screen, a bat asleep on top, and a drip that feeds it" width="100%">
</p>

# iv

A modal text editor for the terminal and the desktop, inspired by Neovim. It is written in
[Blood](https://github.com/anomalyco/blood) and set up in Lua.

**[See what iv looks like](https://daniprol.github.io/iv/)**

iv is an early preview. It has most keys of Vim, language servers, colours for 32 languages, Git from the first change to the push, a tree of your files, a list that finds files and text, programs in a window, files on other computers through SSH, and help with `F1`. Tab pages and spell checking are still missing: [what iv can't do yet](docs/help/guides/not-in-iv.md).

## Install

This line installs iv on macOS and Linux, after asking. It is an early preview, so don't use it for your only copy of something important.

```sh
curl -fsSL https://github.com/daniprol/iv/releases/latest/download/install.sh | sh
```

And this one on Windows 11, in PowerShell:

```powershell
irm https://github.com/daniprol/iv/releases/latest/download/install.ps1 | iex
```

`iv update` gets the newest version, and `iv uninstall` deletes it. [More about installing](docs/help/guides/install.md).

## Try it

To change iv, build it yourself. You need macOS 15 on Apple silicon or Linux, with Clang 16 or newer. In a clone of this repository:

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

Settings are Lua, in `~/.config/iv/init.lua`:

```lua
iv.opt.number = true
iv.keymap.set("n", "<C-s>", function() iv.cmd("write") end, { desc = "Save" })
```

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
| `plugins` | Plugins in Blood that come with iv, such as the Git signs |

- [docs/rfc.md](docs/rfc.md): how iv is built, and why
- [docs/speed.md](docs/speed.md): how fast iv is, next to Neovim, Helix and Zed
- [docs/plan.md](docs/plan.md): what gets built, in which order
- [docs/blood-style.md](docs/blood-style.md): how we write Blood, and what surprised us

`tools/check.sh` runs all tests, `tools/bench.sh` measures the speed, and `tools/compare_speed.sh` says if it got worse since `main`. They need Python 3 and `~/.blood/bin` in your `PATH`.

## Licence

[MIT](LICENSE). The skill in `.claude/skills/blood` is from Blood, and has [its own notice](.claude/skills/blood/LICENSE).
Tree-sitter and the grammars of the languages are in `parser/vendor`, each with its licence.
