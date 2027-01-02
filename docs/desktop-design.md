# iv on the desktop

What the window of iv does better than a terminal, how it looks and feels, and who builds which part. [plan.md](plan.md) says when: workstreams O1 to O7.

This page takes the place of the proposal "Native GUI & Web Client" (version 1.0). [What we changed](#what-changed-from-the-proposal) is at the end.
What Blood's packages can do was read in the source of Blood 0.0.30. Where we have tried something, it says **(tried)**.

## What we want

1. **It opens at once.** That comes before everything else on this page. Nobody waits for a picture, a list of projects or a menu.
2. **Your hands don't notice the difference.** The same keys, commands, settings and plugins as in the terminal. What your system does everywhere, such as `Cmd-S`, works too.
3. **Text looks better than in any terminal.** Your font, letters as sharp as the screen allows, and prose that is set like prose.
4. **Nothing is in the way.** No bar with icons, no toolbar, no panel that you didn't ask for. The text has the window.
5. **It belongs to your system.** You can drop a file on it, and it has a menu on a Mac, and dark and light follow the system.

**One rule decides what goes where:** a feature is built in `iv`, and both frontends show it. The window may show it *better*: a real picture instead of its size and format. It never has a
feature that is missing in the terminal. What belongs to the system, such as menus and dropped files, is the exception, and each of those only runs a command that exists anyway.

## What we leave out

- **Bars with icons, toolbars, and web pages inside the window.**
- **Animations.** What you typed is there in the next picture. Only scrolling with a wheel glides, because jumps are hard to follow.
- **A table view for CSV, and a colour picker.** Plugins can add them.
- **One program for all windows.** Each window is a program of its own. So a crash takes one window with it, and nothing has to be shared. The price is a little memory, and on a Mac an icon in the Dock for
  each window. If that turns out to be annoying, we think again.
- **A browser version, and QR codes to pair with it.** It comes with step 4, after SSH. Blood's `ui.web` draws with JavaScript of its own, so it is a third frontend, and not this window compiled again. Its first part exists, for the website: [web](../web/README.md).

## How fast

| What | Limit | Measured by |
|:--|--:|:--|
| What iv adds to an empty window, with settings and a small file | 10 ms | `bench/window.py` |
| A real Mac: from the start to the first picture | 100 ms is the goal | Somebody with a Mac, until we have a machine with a screen |
| A key: the work of iv until the picture is handed over, 1 MB file, a window with 200 columns and 60 rows | 4 ms, 99 of 100 | The same |
| One step of scrolling, in the same window | 4 ms, 99 of 100 | The same |
| Work while nobody types | 20 ms in 3 seconds | The same |

What the graphics card does after that isn't in these numbers, because our test machines have none. [window-speed.md](window-speed.md) has the results.

4 ms is half of the time between two pictures on a screen that shows 120 per second. The other half belongs to the system.

What isn't needed for the first picture comes after it: other fonts, recent projects, the menu, the `PATH` of your shell, images.

## How it looks

[interface.md](interface.md) has the rules for colours, boxes and the status line, and they hold here too. The window adds:

- **Code is monospaced, prose isn't.** Prose is a help page, the card on `K`, documentation from a language server, and a Markdown preview. Code examples in them stay monospaced. Lists in the picker too,
  because paths line up that way.
- **Two fonts, and not more:** `guifont` for code and everything else, `proportionalfont` for prose. Without these settings, the system's own.
- **Lines are thin:** one point between windows, one around a box. A box has a soft shadow and slightly round corners, so that it stands above the text without a loud colour.
- **Nothing jumps.** A sign, a message or a picture that arrives later never moves the text that you read.

**Larger headings.** All rows of a window are equally high. Scrolling, splits and the mouse depend on that, and it keeps them simple. Proportional and bold letters fit into it. A heading is larger than its row: 1.28 times
the size of the text, and 1.65 times for a title. Its letters start at the top of the row, and use a little of the empty row below. So we don't need rows with different heights. Above a large heading there are two
empty rows instead of one, which also shows that it belongs to what follows.

**Who knows where a letter stands.** Only the window can measure letters, and only the package `iv` wraps lines. So the window measures the common letters once, after its first picture, and gives the widths to the
editor as plain data: `Editor.letters`. From them, `iv/help/letters.blood` decides where each letter of a page stands. The cursor, a selection, a click and the picture all use these places, so they can't
disagree. In a terminal there are no widths, and none of this runs. Anything else that wants prose, such as a preview, passes `editor.letters` to `page_from_markdown`.

## Keys of your system

On a Mac, no key of Vim uses `Cmd`. So these work in every mode, as in all other programs. On Linux, `Ctrl` belongs to Vim. There, the keys are those of terminals: `Ctrl-Shift` and a letter.

| On a Mac | On Linux | Does |
|:--|:--|:--|
| `Cmd-S` | `Ctrl-Shift-S` | Saves |
| `Cmd-C`, `Cmd-X`, `Cmd-V` | `Ctrl-Shift-C`, `-X`, `-V` | Copies, cuts and pastes with the clipboard |
| `Cmd-Z`, `Cmd-Shift-Z` | `Ctrl-Shift-Z`, `Ctrl-Shift-Y` | Undoes and redoes |
| `Cmd-A` | `Ctrl-Shift-A` | Selects everything |
| `Cmd-O` | `Ctrl-Shift-O` | Finds a folder to work in |
| `Cmd-P`, `Cmd-F` | `Ctrl-Shift-P`, `Ctrl-Shift-F` | Finds a file, or text in this file |
| `Cmd-N`, `Cmd-W` | `Ctrl-Shift-N`, `Ctrl-Shift-W` | Opens a new window of the system, and closes this split or window |
| `Cmd-Plus`, `Cmd-Minus`, `Cmd-0` | `Ctrl-Plus`, `Ctrl-Minus`, `Ctrl-0` | Larger and smaller letters, and back |
| `Cmd-,` | `Ctrl-Shift-,` | Opens your settings |

A keymap with the same keys comes before them, so you can change each one. Only pasting is fixed, because the window does it and not the editor. `Cmd` is written `<D-s>`, as in Neovim. A menu item
runs the same command as its key. The list is in `iv/system_keys.blood`. `Cmd-F` comes as soon as iv can search with `/` (workstream H).

## Started without a terminal

A program that starts from the Dock or a list of apps is in no folder, and knows little of your system:

- **Programs.** macOS gives it a `PATH` without Homebrew, so `gopls` or `rg` can't be found. iv asks your shell for its `PATH` once, in the background, after the first picture. A program that iv should run before
  the answer is there waits for it.
- **The folder.** It is your home folder, and not `/`. Opening a project goes to the folder of the project.
- **Without a file,** the start screen shows your recent projects and files. `Enter` opens the list of them, you type to find one, and `Enter` opens it. The terminal shows the same.

## What Blood can't do yet

We don't wait for Blood, and we don't keep a changed copy of its `ui`. A small package of ours, `desktop`, talks to the system where `ui` doesn't. It may have C code, and is the second exception after `parser`. Each part
has the shape that it would have in Blood, so that we can offer it there, and delete ours when Blood has it. Sending a change to Blood is a step that Dani decides.

| Missing in 0.0.30 | Until Blood has it | Part |
|:--|:--|:--|
| A menu of our own on a Mac. `ui` builds a fixed one; its type `ui.Menu` exists, but nothing uses it | `desktop` changes the menu after the window is open | O5 |
| Dropped files. Only a flag for it is reserved | `desktop`, on a Mac first. On Linux, a paste of a path opens it | O5 |
| Notifications on Linux. `ui.desktop` has them on macOS only | The program `notify-send`, which a worker runs. In the terminal, the sequence OSC 9 | O5 |
| Bringing a window to the front on Linux. A click on a notification runs its command, but another window can still cover iv | Nothing | |
| Pinching with two fingers | Nothing. `Cmd-Plus` does the same | |
| Input methods on Linux under Wayland | Nothing, the help says so. It's too much for a package of ours | |
| Letters that the font doesn't have, on Linux | iv knows the names of good fonts for Japanese, Chinese, Korean, Thai and four scripts of India, and looks for them when a text needs them. Done | O1 |
| Font features on Linux, such as `ss01` | Ligatures work where a font has them under `calt`, as most fonts for code do. Others don't | |
| Screen readers on Linux | Nothing, the help says so. On a Mac, `ui` passes on what `window/accessibility.blood` tells it, but it knows nothing of letters and words in a text, so iv says those itself. Done | O6 |
| Some SVG: round gradients, style sheets, masks and filters | We show what Blood's `svg` can, and a line that says what is missing | O4 |

## The parts

Each part ends with pictures of every new screen on Linux and macOS, light and dark, next to the same screen of Zed or Neovide. Somebody looks at them as a designer, against [interface.md](interface.md), before
it counts as done.

| | Part | Owns | Waits for | Done when |
|:--|:--|:--|:--|:--|
| O1 | **Opening speed and the basics.** The limits above, measured in CI. Fonts and their size, the keys of the system, `PATH` and folder, dark and light | `window/font.blood`, `window/keys.blood`, `window/screen.blood`, `app_window/`, `bench/window.py` | nothing | The limits hold in CI; each key in the table above works on both systems; an app that was started from the Finder runs a program from Homebrew |
| O2 | **Prose** (done). Proportional letters for help, cards and documentation, larger headings, shadows and round corners | `iv/help/letters.blood`, `view/prose.blood`, `window/prose.blood`, `window/drawing.blood` | O1's fonts, N's pages | A help page reads as well as the website with the same text; its cursor, search and selection are exact to the letter; drawing it takes less than 4 ms |
| O3 | **Projects.** Recent projects and files on the start screen and in the picker, in both frontends. `:projects`, and opening one in a new window | `iv/projects/`, `view/start_screen.blood` | K, which is done | From an empty window to a file in another project with five keys; the first picture isn't a millisecond later because of it |
| O4 | **More than text.** Images with zoom and moving, a Markdown preview that follows the cursor, colours shown next to their code. In the terminal: size and format of an image, and the picture itself where the terminal can show it | `iv/viewing/`, `view/image.blood`, `workers/images/`, `window/image.blood`, `term/image.blood` | The preview needs N's pages. Images don't wait | A photo of 20 megapixels shows in 200 ms and never holds up a key; every view works with keys alone; a broken file gives a message |
| O5 | **The system.** Menu on a Mac, dropped files, notifications for long work, and the package `desktop` | `desktop/`, `window/system.blood` | nothing | Each menu item runs a command and shows its key; files and folders dropped on the window or the Dock icon open; a click on a notification leads to what it is about |
| O6 | **Screen readers** on a Mac. What is at the cursor, what changes, lists and messages | `window/accessibility.blood` | O1 | Somebody edits, saves and uses the picker with VoiceOver and a dark screen |
| O7 | **Windows** | `window/`, `tools/` | O1 to O5 | iv installs and starts on a fresh Windows 11 |

O1, O3, O5 and the images of O4 can go on at the same time. All of them add lines to `window/draw.blood` and `window/wait.blood`, which belong to nobody: keep the lines few, and call a file of your own.

**What Windows is like (tried on Windows Server 2025, which has the desktop of Windows 11).** Blood's `ui` has a window for Windows of its own, with Direct3D and the system's fonts and input methods. iv needs these things besides:

- **Paths have `/` inside iv,** also `C:/Users/ada`. `iv/paths.blood` knows what is different. What comes from outside goes through `iv.with_slashes` once.
- **Blood's `ui` has no dropped files, and no notifications** there. `desktop/windows/desktop.c` adds them.
- **Blood only starts `.exe` files.** Many language servers are `.cmd` files, so `workers/programs.blood` starts those with `cmd.exe`.
- **Writing to a program waits** in Blood until the program reads. A language server that hangs holds up the other servers for ten seconds, and never the editor.
- **Programs need `vcruntime140.dll`,** which a new Windows doesn't have. It is in our download.
- **Windows can't pause a program,** so `:suspend` only says that. `:terminal` works, with PowerShell. Nothing there wakes iv when a program in a window writes, so iv looks again and again: every 4 ms while something happens, and otherwise every 40 ms.
- **There is no `sh`,** unless somebody has Git for Windows in the `PATH`. So `cmd` runs the lines of `:!`.
- **No small program reads the clipboard,** so iv in a terminal asks Windows itself: `workers/windows_clipboard.blood`.

Missing: a signature for the programs, which costs money each year, Narrator, which nobody has tried, and a program for ARM.

**All of it is done when** somebody who has used Zed or Neovide for a year works in iv's window for a week, and has nothing to complain about that is on this page.

## What changed from the proposal

| The proposal | Here | Why |
|:--|:--|:--|
| Keyboard first, no permanent bars, proportional letters for prose, launcher, images, Markdown preview, menu, dropped files | The same | These are the best ideas in it |
| A `Scene` tree with positions in pixels, zoom and pan, made by the core | `view.Picture` | It exists, and the core really knows nothing of pixels |
| No features only for the window, but then a list of some | They are in both | You shouldn't lose a feature over SSH |
| 120 pictures per second | Opening speed first, then 4 ms for a picture | iv promises that it opens instantly |
| Windows share one program | One program for each | Simpler, and a crash stays small |
| Browser with the same code, QR codes | Step 4 | Blood draws differently there |
| | Fonts and their size, keys of the system, `PATH`, screen readers | Missing there |
