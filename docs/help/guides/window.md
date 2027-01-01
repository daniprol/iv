<!-- search: gui, gvim, neovide, desktop, graphical, app, icon, dock, launcher, mouse, font, ime, input method, japanese, chinese, korean, emoji -->
# In a window

iv can run in a window of its own instead of the terminal.

```sh
iv --window notes.txt
```

The same keys, commands and settings work in both. `iv --window` starts the program `iv-window`, and ends when you close the window.

## What is different

- **Scrolling is smooth.** With a trackpad, the text follows your fingers. The cursor stays visible, as in Vim.
- **Paste** is `Cmd-V` on a Mac, and `Ctrl-Shift-V` or `Shift-Insert` on Linux. `Ctrl-V` stays a key of Vim.
- **The mouse** moves the cursor, selects, and scrolls the window under it. What you copy goes to the clipboard of the system.
- **Closing the window** is like `:quitall`: it stays open if something isn't saved.
- On Linux, `Ctrl-Q` closes the window too, so you can't use it in keymaps. `Cmd` on a Mac, and the Windows key on Linux, belong to the system.

## Japanese, Chinese and Korean

On a Mac, input methods work as in other programs. What you are still composing is underlined at the cursor. In Normal mode, switch the input method off, as in a
terminal, or it will compose your commands too.

On Linux, input methods don't work in the window yet, and characters that the font DejaVu Sans doesn't have are shown as empty boxes. Use iv in the terminal for these
languages until then.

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
