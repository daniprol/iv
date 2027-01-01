<!-- search: mouse, click, select, drag, wheel, suspend, ctrl-z, background, fg, shell, terminal -->
# Mouse and the shell

Click, select and scroll with the mouse, and go back to the shell for a moment.

| Do this | To |
|:--|:--|
| Click | Move the cursor, also to another window |
| Click twice, three times | Select a word, a line |
| Drag | Select text |
| Turn the wheel | Scroll the window under the mouse |

To let the terminal select text, hold `Shift` while you drag. In some terminals on macOS it is `Option` or `Fn`. If you always want that:

```lua
iv.opt.mouse = false
```

To copy and paste between iv and other programs, see [Copying and pasting](clipboard.md).

## Back to the shell

`Ctrl-Z` or `:suspend` stops iv and gives you the shell. `fg` brings it back, with everything as it was.

## Messages

Messages are in the last line until the next key. One that is too long for it gets a box. `:messages` shows the last ones again.

See also: [Copying and pasting](clipboard.md), [Several windows](windows.md)
