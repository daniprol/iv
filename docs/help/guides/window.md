<!-- search: gui, menu, menu bar, drag and drop, drop, finder, open with, notification, gvim, neovide, desktop, graphical, app, icon, dock, launcher, mouse, font, guifont, font size, zoom, cmd-s, command key, shortcuts, ime, input method, japanese, chinese, korean, hindi, thai, emoji, size, mac, application, dark mode, light mode, voiceover, screen reader, accessibility, a11y, blind, speech, proportionalfont, proportional font, reading font, serif, sans, font of the help -->
# In a window

iv can run in a window of its own instead of the terminal.

```sh
iv --window notes.txt
```

The same keys, commands and settings work in both. `iv --window` starts the program `iv-window`, and ends when you close the window.

## What is different

- **Scrolling is smooth.** With a trackpad, the text follows your fingers. The cursor stays visible, as in Vim.
- **The keys of your system work,** such as `Cmd-S`. They are [below](#keys-of-your-system).
- **[The mouse](mouse.md)** moves the cursor, selects, scrolls, and drags the borders between windows. What you copy goes to the clipboard of the system.
- **Closing the window** is like `:quitall`: it stays open if something isn't saved.

## Font and size

```lua
iv.opt.guifont = "JetBrains Mono:h14"
```

The number after `:h` is the size in points. Without this setting, iv uses the font that your system has for code. For settings that you share between computers, write several names:
`"JetBrains Mono,Menlo:h14"`. iv takes the first one that the computer has.

`Cmd-Plus` and `Cmd-Minus` make all letters larger and smaller until you close the window, and `Cmd-0` goes back to your setting. On Linux and Windows, it is `Ctrl` instead of `Cmd`. The command is `:zoom in`,
`:zoom out` or `:zoom reset`.

### The font for reading

This help, the card on `K` and documentation from a language server have letters as in a book, which aren't all equally wide. Without a setting, they come from your system. To use another font:

```lua
iv.opt.proportionalfont = "Georgia:h16"
```

It is written like `guifont`. Without a size, its letters are a little larger than those of your code, because they look smaller. Code inside a page always has the font of `guifont`.

## Keys of your system

They work in every mode, also while you type.

| On a Mac | On Linux and Windows | Does |
|:--|:--|:--|
| `Cmd-S` | `Ctrl-Shift-S` | Saves |
| `Cmd-C`, `Cmd-X` | `Ctrl-Shift-C`, `Ctrl-Shift-X` | Copies or cuts out what is selected |
| `Cmd-V` | `Ctrl-Shift-V`, `Shift-Insert` | Pastes |
| `Cmd-Z`, `Cmd-Shift-Z` | `Ctrl-Shift-Z`, `Ctrl-Shift-Y` | Undoes, and makes the change again |
| `Cmd-A` | `Ctrl-Shift-A` | Selects everything |
| `Cmd-O`, `Cmd-Shift-F` | `Ctrl-Shift-O`, `Ctrl-Shift-F` | Finds a file, or text in all files |
| `Cmd-N`, `Cmd-W` | `Ctrl-Shift-N`, `Ctrl-Shift-W` | Opens another window of iv, and closes this split or window |
| `Cmd-,` | `Ctrl-Shift-,` | Opens your settings |

On Linux and Windows they have `Shift`, because `Ctrl-C` and most others are keys of Vim. A terminal that passes them on can use them too.

Except for pasting, you can give each of them another meaning. `Cmd` is `D` in settings:

```lua
iv.keymap.set({ "n", "i" }, "<D-k>", ":pick commands<CR>")
iv.keymap.set("n", "<C-S-s>", ":wquit<CR>")
```

`Cmd-Q`, `Cmd-H` and `Cmd-M` belong to the Mac, and `Ctrl-Q` and the Windows key to Linux and Windows. You can't use them in keymaps.

## The menu on a Mac

Each item of the menu runs a command that you can also type, and shows the key for it. If you give a command a key with `Cmd`, the menu shows yours. The search field in Help finds an item for you.

A dot in the red button says that something isn't saved.

## Files from other programs

**On a Mac**, drop files on the window, and they open in the split under the mouse. Dropping them on iv in the Dock works too, and so does "Open With" in the Finder. iv works in a folder that you drop, and lists its files.

**On Windows**, drop files or folders on the window. In the Explorer, "Open with" and then "Choose another app" lets you pick `iv-window.exe` in iv's [folder](install.md#where-things-are).

**On Linux**, the window doesn't hear of dropped files yet. Copy the file in your file manager and paste it in Normal mode.

## Notifications

A plugin can tell you that something has ended while you look at another program, with [`iv.notify`](lua-plugin.md#telling-that-something-has-ended). On a Mac, the system asks you once whether iv may do that.
On Linux, iv uses the program `notify-send`, which most desktops have. On Windows, an icon of iv is next to the clock as long as the notification is there. A click runs what the plugin has chosen for it, but on Linux the window doesn't come to the front by itself.

## Dark and light

The window is dark or light like your system, and changes with it. With two names, your own themes do that too:

```lua
iv.opt.theme = "gruvbox-dark,gruvbox-light"
```

With one name, the theme always stays: `blood` is iv's dark one, and `blood-light` the light one. [Themes](themes.md) has all of them.

On Windows, the setting is "Choose your mode" under Personalization and Colors. iv looks at it when you go back to its window. On Linux, this works with GNOME, KDE and others that tell programs what you have chosen. Without an answer, iv is dark.

## With VoiceOver

On a Mac, iv works with VoiceOver, the screen reader of the system. `Cmd-F5` turns it on. iv says what a key has done:

| You | You hear |
|:--|:--|
| go to another line | the line, and its number after a jump such as `G` |
| go along a line | the letter after one step, and the word after a longer one, such as `w` |
| type or delete | what you typed, or what is gone |
| change the mode | the mode |
| close a fold | how many lines are hidden now |
| select | what is at the cursor, and whether it is selected |
| search with `/`, `n` or `*` | the line, and which match it is: `3 of 14` |
| choose from a list, such as `Ctrl-P` | the item, and its place in the list |
| do anything else | the message that iv shows |

Signs such as `(` have names when you go to them or type them. Inside a line, VoiceOver decides which ones it reads: see "Punctuation" in the VoiceOver Utility, under Verbosity.

The keys of VoiceOver itself, `Ctrl-Option` with an arrow, go through the texts, lists and messages of the window.

If you stop after the first key of a command, such as `g`, you hear which keys can come next. Your next key ends that, and `:set nokeyhints` turns it off.

On Linux, screen readers can't read the window yet, and on Windows nobody has tried it with Narrator. Use iv in a terminal that works with yours.

## Started from the Dock or a list of apps

Your language servers and other programs work there too, also those from Homebrew or `~/.local/bin`. iv asks your shell where programs are, when it needs one for the first time. So what you have set as
`PATH` in the settings of your shell counts. This works with zsh, bash, fish, and others that understand `-l -i -c`.

iv works in your home folder then, so lists of files start there.

If your shell needs more than 5 seconds to start, iv goes on without it, and finds only the programs of the system.

## Japanese, Chinese, Korean and others

The font of your code often doesn't have the letters of other languages. Then they come from another font of your computer. On Linux, the best ones are those of Google's Noto: the package `fonts-noto-cjk` in Debian and Ubuntu, `google-noto-sans-cjk-fonts` in Fedora, and `noto-fonts-cjk` in Arch. If there is no font for a letter, you see an empty box. Windows and a Mac have fonts for nearly everything.

On a Mac and on Windows, input methods work as in other programs. What you are still composing is underlined at the cursor. In Normal mode, switch the input method off, as in a
terminal, or it will compose your commands too.

On Linux, input methods don't work in the window yet. To write in these languages, use iv in the terminal until then.

## With an icon

**On a Mac**, [the installer](install.md) brings an app with iv's icon, and Spotlight finds it. If you have built iv yourself, this makes the app:

```sh
tools/make_app.sh target/iv-window ~/Applications
```

For `iv --window`, make a file `iv-window` in a folder of your `PATH` that starts the app, and make it executable with `chmod +x`. A link isn't enough, because then macOS
doesn't know the app's name:

```sh
#!/bin/sh
exec "$HOME/Applications/iv.app/Contents/MacOS/iv-window" "$@"
```

**On Windows**, the icon is in the program, and the installer puts iv in the start menu.

**On Linux**, the installer brings the icon and the entry for the menu. If you have built iv yourself, this adds them:

```sh
install -Dm644 app_window/iv.desktop ~/.local/share/applications/iv.desktop
install -Dm644 art/icon.svg ~/.local/share/icons/hicolor/scalable/apps/iv.svg
```

## Linux

[The installer](install.md) brings the window to every desktop from about 2022 or later. It draws with Vulkan, for which the desktop brings the driver. If
`iv --window` says that there is none, install `mesa-vulkan-drivers`.

To build the window yourself, you need Clang 19 and these packages (the names are those of Debian and Ubuntu):

```sh
sudo apt install clang-19 pkg-config libwayland-dev libxkbcommon-dev libxcb1-dev libxcb-randr0-dev libfreetype-dev libharfbuzz-dev libfontconfig-dev mesa-vulkan-drivers
```

It also needs the library [wgpu-native](https://github.com/gfx-rs/wgpu-native/releases), version 29. Put its files in `/usr/local/lib` and its two headers in
`/usr/local/include/webgpu`. Then build it as on a Mac, see the [README](../../../README.md#try-it).
