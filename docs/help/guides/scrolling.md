<!-- search: gj, gk, g0, g$, wrap, nowrap, word wrap, soft wrap, line numbers, relative numbers, cursorline, scrolloff, center, zz, page down, half page, long, lines, centre, smooth, ^M, hidden, characters, listchars, tabs, list, whitespace, invisible, trailing spaces, nbsp, indent guides, colorcolumn, ruler, 80 columns, print margin, vertical line -->
# Long lines and scrolling

Choose how long lines look, and move the text without moving the cursor.

```lua
iv.opt.wrap = true          -- long lines go on in the next row
iv.opt.linebreak = true     -- but only between words
iv.opt.breakindent = true   -- and with the same indent
```

Only the picture changes. Your file doesn't get any new lines.

`j` goes to the next line, also if that is three rows further down. These keys stop at each row:

| Keys | Does |
|:--|:--|
| `gj`, `gk` | One row down or up |
| `g0`, `g$` | To the start or the end of the row |
| `gm` | To the middle of the row |

If you want `j` and `k` to do that too, put this in your settings:

```lua
iv.keymap.set({ "n", "v" }, "j", "gj")
iv.keymap.set({ "n", "v" }, "k", "gk")
```

With `iv.opt.wrap = false`, each line has one row, and the window moves sideways with the cursor.

## Scrolling

| Keys | Does |
|:--|:--|
| `Ctrl-D`, `Ctrl-U` | Half a window down or up, with the cursor |
| `Ctrl-F`, `Ctrl-B` | A whole window down or up |
| `Ctrl-E`, `Ctrl-Y` | One row down or up. The cursor stays where it is, if it can |
| `zt`, `zz`, `zb` | Puts the line of the cursor at the top, in the middle, at the bottom |
| `z Enter`, `z.`, `z-` | The same, and the cursor goes to the start of the line |

Without wrapping, these scroll sideways:

| Keys | Does |
|:--|:--|
| `zl`, `zh` | One column to the right, to the left |
| `zL`, `zH` | Half a window to the right, to the left |
| `zs`, `ze` | Puts the cursor at the left edge, at the right edge |

To always see some rows around the cursor:

```lua
iv.opt.scrolloff = 5
iv.opt.sidescrolloff = 10   -- the same for columns, without wrapping
```

## Finding your place

```lua
iv.opt.number = true           -- the number of each line
iv.opt.relativenumber = true   -- how far away each line is, for 5j and the like
iv.opt.cursorline = true       -- highlights the line of the cursor
```

With both kinds of numbers, the line of the cursor shows its own number, and the others show how far away they are.

## Tabs and blanks that you can see

```lua
iv.opt.list = true
```

A tab is `»` now, a blank at the end of a line `·`, and a blank where a line can't wrap `␣`. These signs aren't part of your text: you can't copy them, and they don't get saved.
A blank that you have just typed has no sign until the cursor goes away, because mostly a word comes next.

To choose the signs yourself:

```lua
iv.opt.listchars = { tab = "→ ", trail = "·", nbsp = "␣" }
```

| Name | Where the sign stands |
|:--|:--|
| `tab` | In a tab. The second sign fills it, and a third one would stand at its end |
| `trail`, `lead` | In blanks after the last letter, before the first letter |
| `leadmultispace` | The same as `lead`, with several signs that take turns. `"│   "` draws a line for every 4 blanks |
| `space` | In all other blanks |
| `nbsp` | In blanks where a line can't wrap |
| `eol` | At the end of every line |
| `extends`, `precedes` | At the edge of the window, if a line goes on there. Only with `wrap = false` |

What you leave out has no sign. In Neovim, the option is the same, but the signs that iv starts with look nicer.

## A line for the longest lines

```lua
iv.opt.colorcolumn = 80          -- or { 80, 120 } for two
iv.opt.colorcolumn = "+1"        -- the column after textwidth
```

In a terminal, column 80 has another background. On the desktop, there is a thin line left of it. So text that touches it has 80 letters or more.

## What the signs mean

| You see | It is |
|:--|:--|
| `~` | The text has ended above |
| `^M` | A control character, here the one that Windows puts at the end of lines |
| `<200b>` | A character that can't be seen, with its number in Unicode. Some of these make code look different from what it does |

See also: [Several windows](windows.md)
