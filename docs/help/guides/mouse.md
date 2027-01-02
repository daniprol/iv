<!-- search: mouse, drop, drag and drop, open path, click, right click, context menu, popup menu, middle click, double click, select, drag, wheel, resize, border, scroll sideways, suspend, ctrl-z, background, fg, shell, terminal -->
# Mouse and the shell

Click, select and scroll with the mouse, and go back to the shell for a moment.

| Do this | To |
|:--|:--|
| Click | Move the cursor, also to another window |
| Click twice, three times | Select a word, a line |
| Drag | Select text. After two clicks, whole words |
| Drag above or below the window | Select more than fits on the screen: the text follows |
| `Shift` and a click | Select up to there |
| `d`, `c` or `y` and a click | Delete, change or copy up to there |
| Drag the line between two windows, or a status line | Change their size |
| Turn the wheel | Scroll the window under the mouse |
| `Shift` and the wheel, or two fingers | Scroll to the side, if long lines don't wrap |
| Right button | Open a menu with what you can do here, and the key for each |
| `Ctrl` and a click | Go to where a name is defined. In iv's own window on a Mac it is `Cmd` |
| `Alt` and a click | Add a cursor there, or take it away |
| Middle button | Paste. On Linux, that is what you have selected last, in any program |

In the [picker](picker.md), a click selects and two clicks open. The wheel goes through the list, or scrolls the preview. A click next to it closes it.

Everything here has keys too, so you never need the mouse. `:menu` opens the menu at the cursor.

To let the terminal select text, hold `Shift` while you drag. Such a terminal also keeps the other uses of `Shift` for itself, and some do the same with `Ctrl` or `Alt`. In some terminals on macOS it is `Option` or `Fn`. If you always want that:

```lua
iv.opt.mouse = false
```

To copy and paste between iv and other programs, see [Copying and pasting](clipboard.md).

If you paste the path of a file in Normal mode, iv opens the file. Most terminals paste the path when you drop a file on them, so you can drop files on iv there too. In Insert mode, a path is text like any other.

## Back to the shell

`Ctrl-Z` or `:suspend` stops iv and gives you the shell. `fg` brings it back, with everything as it was. Windows can't do that. [`:terminal`](terminal.md) opens a shell inside iv there, and everywhere else.

## Messages

Messages are in the last line until the next key. One that is too long for it gets a box. `:messages` shows the last ones again.

See also: [Copying and pasting](clipboard.md), [Several windows](windows.md)
