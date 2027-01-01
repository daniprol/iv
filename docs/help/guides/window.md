<!-- search: gui, gvim, neovide, desktop, graphical, app, mouse, font, ime, input method, japanese, chinese, korean, emoji -->
# In a window

iv can run in a window of its own instead of the terminal.

```sh
iv --window notes.txt
```

The same keys, commands and settings work in both. `iv --window` starts the program `iv-window`, and ends when you close the window.

## What is different

- **Scrolling is smooth.** With a trackpad, the text follows your fingers. The cursor stays visible, as in Vim.
- **Paste** is `Cmd-V` on a Mac, and `Ctrl-Shift-V` or `Shift-Insert` on Linux. `Ctrl-V` stays a key of Vim.
- **Closing the window** is like `:quitall`: it stays open if something isn't saved.
- On Linux, `Ctrl-Q` closes the window too, so you can't use it in keymaps. `Cmd` on a Mac, and the Windows key on Linux, belong to the system.

## Japanese, Chinese and Korean

On a Mac, input methods work as in other programs. What you are still composing is underlined at the cursor. Switch the input method off for commands in Normal
mode, as in a terminal.

On Linux, input methods don't work in the window yet, and characters that the font DejaVu Sans doesn't have are shown as empty boxes. Use iv in the terminal for these
languages until then.

## Linux

Until there is a finished package, you build the window yourself. You need:

- Clang 19 and `lld`
- the development packages of Wayland, xkbcommon, XCB, FreeType, HarfBuzz and Fontconfig
- the library [wgpu-native](https://github.com/gfx-rs/wgpu-native), version 29, and a Vulkan driver

`blood guide ui` has the details.
