# The plan

What we build, in which order, and who can work at the same time. The reasons are in [rfc.md](rfc.md), the rules for code in
[blood-style.md](blood-style.md).

A **step** ends when its "done when" is true, and not at a date. One thread owns one **workstream**, and with it the folders that are
listed there.

```text
 0 Foundation ──► 1 First usable editor ──► 2 Daily driver ──► 3 Yours ──► 4 Beyond
   one thread       seven at a time            six               four        four
```

## Step 0: the foundation

One thread, alone. It is small on purpose: everybody else waits for it.

Three folders in the project's shared files have code that compiles with Blood 0.0.30. Use them, and improve them:

| `iv/spike/…` | What it shows |
|:--|:--|
| `packages` | All parts working together: text, editor, Lua, a plugin, a worker, the terminal. It needs the folder `luna` of daniprol/lua.blood next to it, without its tests |
| `text_pieces` | The list of pieces, a test against a plain string, and the benchmark |
| `shapes` | The shared types below |

**To do**

1. `workspace.blood` with `toolchain: "0.0.30"`, `blood-lint.json` with `{"lexicon": true}`, `package.lock`, README, licence (MIT), `AGENTS.md`,
   the docs and the skills from `iv/repo`.
2. Blood's own skill at `.claude/skills/blood`, copied from `skills/blood` of anomalyco/blood **at the tag `v0.0.30`**. The newest version
   describes names that 0.0.30 doesn't have: what is `std.tasks.Tasks.Live` there is `std.tasks.PoolTasks` here.
3. The packages `edit`, `vim`, `iv`, `view`, `script`, `workers`, `term` and `app`, each with a manifest, `caps`, and a comment on what it is for.
   `window` and `app_window` come with workstream D.
4. luna as a dependency of `script`, pinned to a commit. Run its tests on 0.0.30 first. If something has to change, change it in
   daniprol/lua.blood.
5. The shared types, in the packages where they belong.
6. One thin path through everything: start, run `init.lua`, show a file, move with `h j k l`, insert with `i`, leave with Escape, save with
   `:w`, quit with `:q`. Each part may be naive. Its place has to be right.
7. `tools/check.sh`: `blood check`, `blood lint`, the tests, and the walls: only `script` names luna, only `parser` and `desktop` have C code.
   `tools/bench.sh`: time to first picture, time from key to picture, and the text benchmark.
8. CI on Linux x86-64 and macOS arm64 that runs both, and keeps the numbers.

**Done when** a stranger can clone the repository, run two commands from the README, and edit a file; CI is green; and the small file is on
the screen within 10 ms, with an `init.lua`.

### The shared types

Other workstreams build on these, so they come first. They are in the code now, with comments. This is the overview.

| Package | Types |
|:--|:--|
| `edit` | `Text`, `Side`, `Change { start, end, added }`, `Edit { changes }`, `Selection { anchor, head }`, `Selections { all, main }`, `Marks`, `Restored`, `Buffer` with `apply`, `end_step`, `undo` and `redo` |
| `vim` | `Mode`, `Key`, `keys("dw<Esc>")`, `State`, `Outcome`, and `State.press(key, mut buffer, mut selections) -> Outcome` |
| `iv` | `Editor`, `Window`, `Layout`, `Ruler`, `FloatingBox`, `Input`, `Request`, `Reply`, `Keymap`, `ScriptCall`, `service Plugins`, and the lists of commands and options |
| `view` | `Tone`, `Span`, `Cursor`, `Row`, `StatusLine`, `BoxPicture`, and `picture(mut editor, column_width, extra_rows, measure) -> Picture`, which has everything that a frontend draws |
| `script` | `ask_for_settings(folders, mut editor)` and then `Engine.start(folders, jobs, mut editor)`, and `Engine.run(mut editor, source, name)`. What goes wrong is in `editor.message`. `Engine.run_calls(mut editor)` after every key and reply. No type of luna is visible |
| `workers` | Two channels, one for requests and one for replies. `work` runs on another thread, `submit` and `next_reply` in the main loop |

`Editor` lends itself to nobody: `app` runs the loop, and carries requests to the workers and script calls to the engine. Read `app/run.blood`
and `main_loop/session.blood` first. They show how the parts work together.

**Changing a shared type** is allowed. Do it in a small pull request of its own, with every use in it, and say so in the workstreams that
use the type. Adding a variant to `Request` or `Reply`, or a field with a default, needs nobody's permission.

### The logo

Everything that shows iv's logo takes it from [`art/`](../art/README.md), and nobody draws another one: the start screen and the installer use
`logo.txt`, the app on the desktop `icon.png`, and the README `banner.webp`. What doesn't exist yet should use these:

- **The help in iv (N):** the first page starts with the rows of `view/start_screen.blood`, and the start screen gets a line for `:help`.
- **The website (Q):** `icon.svg` and `icon.png` are its favicons (`theme/favicon.svg` and `theme/favicon.png` for mdBook), `logo.svg` stands
  at the top of the first page, and a JPEG made of `banner.webp` is the picture that other sites show with a link.

### How several threads stay out of each other's way

- **A feature is a folder.** `plugins/git_tools/`, with its state in one struct and its commands in one list. It touches shared files in two
  lines: a field in `Editor`, and its list in `iv/commands.blood`.
- **You change files that you own.** If you need something from others, send a small pull request to their folder, or ask.
- **Small pull requests**, merged often, each with tests. Nobody keeps a branch for days.
- **`main` always works.** What is half done isn't reachable: no command and no key leads to it.

## Step 1: the first usable editor

These seven can start together once step 0 is in.

### A. Text — owns `edit/`

The complete `Text`: replace ranges, slices, lines, iterating over characters that belong together on the screen. Edits with many changes, and the edit that
undoes one. Marks with sides. The undo tree. Merging selections. Old edits for late replies.

**Done when** random edits with up to 100 cursors match a plain string, undo and redo give back every byte, marks end up where a slow and
obvious version puts them, and typing one letter in 100 MB takes less than 50 µs.

### B. Vim keys — owns `vim/`, `tests/vim/`

1. **The judge first.** A tool that plays keys in real Neovim (`nvim --headless -u NONE`) and writes down text, cursor and registers, and a test that
   plays the same in iv. CI has a fixed version of Neovim.
2. Normal mode: counts, all motions of `:help motion.txt`, operators, text objects, registers, `.`, marks, jumps, macros.
3. Insert, Replace, and the three Visual modes. `Ctrl-A`, `gv`, `gJ` and the other small ones.
4. The same with many cursors.

**Done when** at least 1,000 cases pass, every key of Neovim's `:help index` has the state "done", "later" or "never, because", and nothing is left
in "later" for normal, insert and visual mode except what needs another workstream.

### C. Terminal — owns `view/`, `term/`

How everything looks, also what H, J and N will add, is in [interface.md](interface.md).

Rows: tabs, wrapping, wide characters, control characters, horizontal scrolling, cursor line, selections, `scrolloff`. Splits, status line, command line,
messages. Mouse, paste, clipboard, cursor shapes, resizing, `Ctrl-Z`.

For K, J and N: wrapping between words with the indent kept (`linebreak`, `breakindent`), and a box that floats over the text, for pickers, completion and help cards.

**Done when** everything from step 0 works in a terminal of any size, `:split` and `:vsplit` work, tests compare the rows, and a key takes less than 2 ms in a file of 1 MB.

### D. Desktop, first part — owns `window/`, `app_window/`

**Measure first:** the time until an empty `ui` window shows, on macOS and Linux, in numbers, with what takes the time. Then draw `view`'s rows
on a surface of our own, with smooth scrolling and text input for languages such as Japanese.

**Done when** the measurement is written down in `docs/`, the limit in the RFC has a number, and you can edit and save a file in a window.

If this session has no screen, it says so early. Somebody's own computer can run the measurement then.

### E. Lua — owns `script/`, `docs/lua/`

`iv.opt`, `iv.keymap`, `iv.cmd`, `iv.on`, `iv.api` for buffers, windows and marks, `require`. Functions that wait, as coroutines, starting with `iv.fs` and
`iv.run`. Step limits. Errors with file and line, shown in the editor. `.iv.lua` of a project, after asking. `:source` and reloading.

For N: every function is registered with its name, arguments and description, as data that the editor can read. Options, keymaps and commands remember the file and the line that set them.

Early on: test luna hard. Write three plugins that people really use, for example surround, comment and autopairs, and time them. Keep the files that talk to luna few, so that changing the Lua stays a change of one package.

**Done when** those three work, a script with an endless loop stops with a message, a broken `init.lua` still gives you an editor, every `iv.*`
function has a description and a test in Lua, and `script` is the only package with luna in its manifest.

### F. Files and programs — owns `workers/`

The threads and their queues. Reading and saving: atomic, with links, permissions, encodings and line endings kept. The first part of large
files. Recovery. Watching for changes by others. Running programs with input, output, a time limit, and a way to stop them.

**Done when** a simulated power cut at every step of saving leaves the old file or the new one, a killed iv brings back all but the last seconds, and a program
that never ends doesn't hold anything up.

### G. Proof — owns `bench/`, `tests/whole/`, `tests/tools/`, `.github/`

To add a test of the whole program, write a function `test_…(iv, folder)` in a file of `tests/whole/`. `tests/whole/run.py` finds it.

CI compares the speed of each pull request with `main`, and `tools/compare_speed.sh` does the same here. What counts as too slow is the table in
`bench/program.py`. If a change is worth being slower, say why in the pull request, with the numbers, and give it the label `slower on purpose`. The
limits hold for it all the same.

After a change in `vim` or `iv`, `python3 tests/whole/random_keys.py target/iv` looks for a minute for keys that stop iv.

GitHub gives us only a few Macs at a time. So Linux checks every push, and a Mac only checks pull requests with the label `ready`. `tools/merge.sh`
sets it when somebody runs it for the first time, and stops. When all checks are green, run it again. Nothing merges without the Mac. If you have to
push several times after that, take the label away until you are done.

When several pull requests are ready at the same time, join them, because each would wait for the same Macs. One thread does it:

1. Ask the others for the commit that is ready, and to stop pushing until the joined one is in.
2. Merge them one after the other into one branch from `main`: `git merge --no-ff -m "Merge pull request #12: TITLE" COMMIT`. Run
   `blood check --all-errors` after each. Keep both sides of a conflict, unless they do the same. Don't merge `iv/help/pages` by hand:
   `tools/help/make_pages.py` makes it again.
3. Run `tools/check.sh` and the random keys. New features that have never met are where the crashes are.
4. Leave out what breaks the others. It goes on the next round.
5. `tools/merge.sh NUMBER --joined`, and the same again when CI is green. GitHub then shows all of them as merged.

Tests of the whole program through a pseudo-terminal. The speed limits of the RFC in CI, with room for noisy machines: compare with `main` on the same
machine, several runs. The comparison with Neovim, Helix and Zed.

**Done when** a pull request that makes the start 2 ms slower fails, and a page shows all editors side by side.

### R. Installing — owns `install.sh`, `install.ps1`, `tools/package.sh`, `tools/package.ps1`, `tools/build_linux_window.sh`, `.github/workflows/release.yml`, `tests/whole/install.py`, `tests/desktop/`

One line with `curl` that installs iv without Blood, `iv update` and `iv uninstall`. Each asks first. Ready-built downloads for Linux on x86-64 and arm64, and for macOS
on arm64. On Windows, a line for PowerShell does the same with `install.ps1`. `iv update` runs the newest installer, so there is one way to replace iv and not two.

Where there is a desktop, the same line brings iv in a window, with its icon and its place in the menu. On Linux, the library that draws (wgpu-native) is inside the program. We
build it on an old system, so that it runs on desktops from 2022 on.

Later: packages for package managers, and Flatpak. The website (Q) shows the line, and can offer a shorter address for it.

**Done when** the line installs, updates and deletes iv on a fresh macOS, a Debian from 2021 and Alpine, and the window opens a file and saves it on Ubuntu, Debian and Fedora. CI tests
that before each release, and a release is a merged pull request that changes one file.

**Step 1 is done when** we write iv's own code in iv, with settings in Lua, and nobody lost a file.

## Step 2: the daily driver

| | Workstream | Owns | Waits for | Done when |
|:--|:--|:--|:--|:--|
| H | **Search and `:` commands.** `/`, `:s` with preview, `:g`, ranges, `:norm`, `:sort`, `:!`, quickfix list, history, completion. A command that runs for more than a few seconds tells its end with `editor.notify` | `patterns/`, `vim/command/`, `iv/search/`, `iv/command_line/`, `iv/bottom/`, `iv/places/`, `iv/programs/` | A, B | `:help index` has no "later" for commands that edit, and Neovim agrees in 300 cases |
| I | **Colours and structure.** `syntax` for the first picture. Then the C library, 32 languages inside, folds, indentation, text objects | `parser/`, `workers/syntax/`, `iv/syntax/` | A, C, F | Editing 1 MB of TypeScript stays below 2 ms per key, and the first picture has colours |
| J | **Language servers.** Starting and restarting, diagnostics, hover, definition, references, rename, code actions, completion, inlay hints | `lsp/`, `workers/servers/`, `iv/language/` | A, E, F | It works with `gopls`, `rust-analyzer`, TypeScript, Pyright and Blood's server, and a server that hangs is not noticed while typing |
| K | **Picker.** Files, buffers, text, symbols, commands. Uses Blood's `fuzzy` and `walk` | `iv/picker/`, `workers/search/` | C, F | In a folder with 100,000 files the first results show within 50 ms, and typing never waits |
| L | **Git signs,** as a Blood plugin. Signs, preview, stage and undo a hunk, blame | `plugins/git_tools/`, `workers/changes/` | A, C, F | It needs nothing that other plugins can't use |
| N | **Help.** Search with preview, pages with contents and links, cards on `K`, `:describe`, your values and keys, which-key popup, the tool that checks pages. Design: [help-design.md](help-design.md) | `docs/help/`, `iv/help/`, `tools/help/`, `tests/help/` | C, E, K | 200 searches, half of them in the words of Vim users, have the right page among the first three; every option, command and Lua function has an entry; every example runs; somebody new to iv changes three settings with nothing but the help |

**Trying real language servers:** `tests/whole/language_servers.py` uses a small server of its own, which can also hang and crash. After a change in `lsp/` or
`workers/servers/`, try two real ones too, since each has habits of its own: `gopls`, `rust-analyzer`, `tsc` from version 7 on, `pyright` and `blood lsp`. Open a project, wait until `:servers`
says "ready", and try `K`, `gd`, `grr`, `:rename`, `gra` and a mistake. To see a server that hangs, stop it with `kill -STOP` and go on typing.

**Languages that many will miss:** C#, Kotlin, Swift and SQL have no exact colours yet, and C# has none at all. Their tables are so large that they don't belong in a program that everybody downloads, and the way we had planned, libraries that iv opens, doesn't work with our program for Linux. [The RFC](rfc.md#colours-and-structure) says what would. nginx waits for a better grammar.

**Step 2 is done when** we use iv for a week instead of Neovim, and write down what was missing.

## Step 3: yours

| | Workstream | Owns | Done when |
|:--|:--|:--|:--|
| M | **Plugins.** `iv.pack` with lock file and loading on first use. `iv build` for Blood plugins. A template for each kind | `iv/pack/`, `workers/pack/`, `app/build/` | 50 waiting plugins cost 1 ms, and somebody who knows no Blood can build the template plugin |
| Q | **Learning iv.** The website with mdBook, "your first ten minutes", "coming from Neovim", "learn Blood with iv", pages from plugins in the search | `docs/help/`, `.github/` for the website | The website has the same pages as iv, and somebody who uses Neovim has moved their settings with the guide alone |
| O | **Desktop, all of it.** Seven parts, O1 to O7, with their folders and limits in [desktop-design.md](desktop-design.md#the-parts). O1, O3, O5 and the images of O4 can start at once, and don't wait for step 3 | `window/`, `app_window/`, `desktop/`, `iv/projects/`, `iv/viewing/` | Each part is done, step 2 works in the window, and the limits for its speed hold |
| P | **Changing files, and a terminal.** iv shows what would happen to files before it does it, and can take it back; the file tree uses that. Folders as text are finished but not in iv, until Dani decides (commit f144f694). A terminal in a window, with Blood's `vt` and `pty` | `iv/directory/`, `workers/directory/`, `iv/terminal/`, `workers/terminals/` | A hundred files renamed after a preview; `htop` looks right |

**Step 3 is done when** version 0.1 is out, with downloads, and people that we don't know have written plugins.

## Step 4: beyond

- **Text from several files in one buffer** is done for the list of places, so for searches, compilers and references: `:cedit`, and [how it works](many-files.md).
  A rename in several files is shown there before it is saved.
- **Agents:** [`iv ctl`](iv-ctl.md) is done: `iv/control/`, `workers/connections/` and `app/ctl/`. So is `:gitreview`, which shows all
  changes that aren't staged [in such a buffer](agent-edits.md), for an agent's edits and your own. Next comes the Agent Client Protocol, if people miss it.
- **Git,** all of what people open lazygit for: status, commits, branches, conflicts, side by side, worktrees, and notes for agents. The design and its pieces G1 to G8 are in
  [git-design.md](git-design.md).
- **`iv --headless`** is done: iv without a screen, which runs keys, commands and Lua on files. `app/headless.blood` is its main loop.
- **Remote** over SSH is done for one person in a terminal: open, edit, save, search, programs and language servers on another computer. [remote.md](remote.md) says how it
  works, and what comes later: the window, the browser, and several clients on one text.

We plan these in detail when step 3 is close. Each gets a page in `docs/` first.

## What could go wrong

| Risk | How we notice | What we do |
|:--|:--|:--|
| A desktop window takes too long to open | D measures it first | Look where the time goes, tell Blood's authors, or keep a window ready in the background |
| luna is too slow or lacks something | E writes three real plugins early | Improve luna, or move the slow function to Blood |
| Vim's details never end | The list of keys, and the judge | Order by use. "Never" is an answer, with a reason |
| A list of pieces is too slow somewhere | The benchmark in CI | Larger pieces for large files, then a tree, inside `edit` |
| Blood changes | We pin the version | One thread moves everybody to the next version, in one pull request |
| Many agents, many styles | Lint, skills, and reviews against the style page | Fix the style page, not only the code |

## Before something counts as done

1. `tools/check.sh` passes, with tests for what is new.
2. Somebody tried it in the running program, and not only in a test.
3. New commands, options and Lua functions have their description. Its first sentence is enough on its own.
   A feature that people see has a page in `docs/help/`, from step 1 on. [How to write one](help-design.md#writing-a-page).
4. A reader who doesn't know Blood can follow the code. If you had to explain it in the pull request, explain it in the code.
