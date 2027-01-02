<!-- search: mouse, drop, drag and drop, open path, click, select, drag, wheel, copy, paste, clipboard, suspend, ctrl-z, background, fg, system, pbcopy, shell, terminal -->
# Mouse, pasting and the shell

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

## Pasting

Paste as in every program of your terminal, often with `Ctrl-Shift-V` or `Cmd-V`. iv takes the text as it is: no key in it is a command.

If you paste the path of a file in Normal mode, iv opens the file. Most terminals paste the path when you drop a file on them, so you can drop files on iv there too. In Insert mode, a path is text like any other.

## Back to the shell

`Ctrl-Z` or `:suspend` stops iv and gives you the shell. `fg` brings it back, with everything as it was. Windows can't do that, so open another tab of your terminal there.

## Messages

Messages are in the last line until the next key. One that is too long for it gets a box. `:messages` shows the last ones again.

See also: [Several windows](windows.md)
