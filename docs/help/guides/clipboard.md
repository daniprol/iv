<!-- search: copy, paste, clipboard, yank, register, registers, :reg, :registers, :display, system, unnamedplus, pbcopy, xclip, wl-copy, wl-clipboard, osc 52, ssh, tmux, browser, other program, ctrl-c, ctrl-v, cmd-c, cmd-v, highlight on yank, TextYankPost, flash, copyflash -->
# Copying and pasting

What you copy with `y`, you can paste in every other program.

| Keys | What they do |
|:--|:--|
| `yy`, `yiw`, or `y` on selected text | Copies, for iv and for other programs |
| `p`, `P` | Puts in what you copied or deleted last in iv, after or before the cursor |
| `"+p` | Puts in what you copied in another program |
| `"+d` | Deletes, and other programs can paste it |
| `Ctrl-R +` | The same as `"+p`, while you type |

You can also paste as in every program of your terminal, often with `Ctrl-Shift-V` or `Cmd-V`. iv takes the text as it is: no key in it is a command.

What `y` has copied has another colour for a moment, so that you see whether it was what you wanted.

```lua
iv.opt.copyflash = 300   -- in milliseconds. iv starts with 150, and 0 turns it off
```

What you delete stays in iv, so it never takes the place of something that you copied elsewhere.

## Everything that you have copied and deleted

`:reg` lists what is in the registers. Type a few letters to find it, and `Enter` puts it after the cursor. The last nine lines or larger texts that you have deleted are there, from `"1` to `"9`.

## Choosing what goes to the clipboard

```lua
iv.opt.clipboard = "copied"       -- what y copies. This is how iv starts
iv.opt.clipboard = "unnamedplus"  -- also what you delete, and p pastes from there
iv.opt.clipboard = ""             -- nothing, unless you type "+ before y, as Neovim starts
```

## If nothing arrives

- **On Linux,** some terminals need help, such as the one of GNOME. Install the package `wl-clipboard`, or `xclip` if your desktop uses X11.
- **Over SSH,** your terminal has to take the text. Most do, but not the terminals of macOS and GNOME. `"+p` can't see the clipboard of your computer there, so paste
  with the keys of your terminal.
- **In tmux,** it works from version 3.2 on.

See also: [Mouse and the shell](mouse.md), [Typing in many places at once](many-cursors.md)
