<!-- search: split, vsplit, pane, side by side, window, <C-w>, ctrl-w, resize, drag border, mouse, close, layout -->
# Several windows

See two files, or two places of one file, at the same time.

```text
:split              a second window above this one
:vsplit notes.txt   a second window next to this one, with another file
```

`Ctrl-W` and then `h`, `j`, `k` or `l` goes to the window on the left, below, above or on the right. A click with the mouse does too.

## Opening and closing

| Keys | Command | Does |
|:--|:--|:--|
| `Ctrl-W s` | `:split` | A second window above this one |
| `Ctrl-W v` | `:vsplit` | A second window next to this one |
| `Ctrl-W n` | `:new` | A window with an empty text |
| `Ctrl-W c` | `:close` | Closes this window |
| `Ctrl-W q` | `:quit` | Closes this window, or quits if it is the last one |
| `Ctrl-W o` | `:only` | Closes all other windows |
| | `:quitall` | Quits, with all windows |

`:split`, `:vsplit`, `:new` and `:vnew` also take the name of a file.

A window doesn't close if its text isn't saved and no other window shows it. In Neovim such a text goes on without a window, where it is easy to forget.
`:close!` closes the window, and the changes are lost.

New windows open above or on the left, as in Neovim. To have them below or on the right:

```lua
iv.opt.splitbelow = true
iv.opt.splitright = true
```

## Going from one to another

| Keys | Goes to |
|:--|:--|
| `Ctrl-W h` `j` `k` `l`, or arrow keys | The window in that direction |
| `Ctrl-W w`, `Ctrl-W W` | The next one, the one before |
| `Ctrl-W p` | The window where you were before |
| `Ctrl-W t`, `Ctrl-W b` | The first one, the last one |

`:windo set nu` runs a command in each window. `:wincmd h` does what `Ctrl-W h` does, for your own commands.

## Size and place

| Keys | Does |
|:--|:--|
| `Ctrl-W +`, `Ctrl-W -` | Higher, less high |
| `Ctrl-W >`, `Ctrl-W <` | Wider, narrower |
| `Ctrl-W _`, `Ctrl-W \|` | As high as possible, as wide as possible |
| `Ctrl-W =` | All windows equally large |
| `:resize 20`, `:resize +3`, `:resize -3` | 20 rows high, three higher, three less high |
| `:vertical resize 80` | 80 columns wide |
| Drag the line between two windows, or a status line | Gives one more room, and the other less |
| `Ctrl-W H` `J` `K` `L` | Moves the window to that edge of the screen |
| `Ctrl-W x` | Exchanges this window and the next one |
| `Ctrl-W r`, `Ctrl-W R` | Moves all windows of this row or column by one place, or back |

See also: [Long lines and scrolling](scrolling.md), [Mouse and the shell](mouse.md)
