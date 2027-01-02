<!-- search: theme, themes, colorscheme, colourscheme, color scheme, colour scheme, colors, highlight, hi, dark mode, light mode, background, termguicolors, truecolor, catppuccin, tokyonight, gruvbox, kanagawa, rose pine, everforest, nord, dracula, onedark, palette, appearance, italic, italics, cursive, bold, font style, undercurl, curly underline, wavy lines, squiggle, squiggly, underline colour -->
# Themes

Change the colours of iv.

Type `:theme` and go through the list with `Down` and `Up`. Your text shows each theme while it is selected. `Enter` takes it, and `Escape` goes back to the one before.

To keep a theme, put its name in your `init.lua`:

```lua
iv.opt.theme = "gruvbox-dark"
```

| Family | Dark | Light |
|:--|:--|:--|
| iv's own | `blood` | `blood-light` |
| [Catppuccin](https://catppuccin.com) | `catppuccin-mocha` | `catppuccin-latte` |
| [Dracula](https://draculatheme.com) | `dracula` | |
| [Everforest](https://github.com/sainnhe/everforest) | `everforest-dark` | `everforest-light` |
| [Gruvbox](https://github.com/morhetz/gruvbox) | `gruvbox-dark` | `gruvbox-light` |
| [Kanagawa](https://github.com/rebelot/kanagawa.nvim) | `kanagawa-wave` | `kanagawa-lotus` |
| [Nord](https://www.nordtheme.com) | `nord` | |
| [One Dark](https://github.com/navarasu/onedark.nvim) | `onedark` | |
| [Rosé Pine](https://rosepinetheme.com) | `rose-pine` | `rose-pine-dawn` |
| [Tokyo Night](https://github.com/folke/tokyonight.nvim) | `tokyonight-moon`, `tokyonight-night` | `tokyonight-day` |

`default` means no theme. In a terminal, iv then uses the 16 colours that you have chosen for the terminal, and its background. The window then uses `blood` or `blood-light`, whichever fits your system.

`:theme nord` takes a theme without the list. `:colorscheme nord` does the same.

## Dark by night, light by day

Name two themes, a dark one and a light one, with a comma:

```lua
iv.opt.theme = "gruvbox-dark,gruvbox-light"
```

On the desktop, iv takes the one that fits your system, also when you change that while iv runs. In a terminal, it takes the one that fits the background of the terminal.

## Your own theme

Start with a theme, and name the colours that you want to change:

```lua
iv.theme.add("mine", { from = "gruvbox-dark", keyword = "#ff8800", comment = "#a0a0a0" })
iv.opt.theme = "mine"
```

Your themes are in the list of `:theme` too. One with the name of a theme of iv replaces it. To share a theme, write such a line in a [plugin](lua-plugin.md).

| For | Names |
|:--|:--|
| The text | `background`, `foreground`, `cursor`, `cursor_line`, `selection`, `line_number`, `current_line_number` |
| Status lines | `bar`, `bar_text`, and for the window that you are in `active_bar`, `active_bar_text`, `mode`, `mode_text` |
| Around boxes, and between windows | `frame` |
| Code | `keyword`, `string`, `comment`, `number`, `constant`, `type`, `function`, `property`, `parameter`, `operator`, `punctuation`, `tag`, `attribute`, `builtin`, `escape`, `heading` |
| Changes, and what was found | `added`, `changed`, `removed`, `matched` |
| What is wrong | `problem` for errors, `warning`. Advice has the colour of `comment` |

In Lua, `function` is a word with a meaning of its own, so write `["function"] = "#ff8800"`.

## Italic and bold letters

A theme also says which code is italic or bold. Most show comments in italics. In `tokyonight` and `kanagawa`, keywords are italic too, and in `nord` and `dracula` nothing is.

For other ones, name what should be italic or bold in a theme of your own:

```lua
iv.theme.add("mine", { from = "gruvbox-dark", italic = { "comment", "keyword" }, bold = { "function" } })
iv.opt.theme = "mine"
```

The names are those of the row "Code" above. An empty list, `{}`, means nothing.

Your font needs italic letters. JetBrains Mono, Cascadia Code and Consolas have some, Fira Code has none. Without them, the letters stand upright: iv never leans them over by itself.

On Windows, the window uses Cascadia Mono, which usually comes without its italic letters. Consolas has them: `iv.opt.guifont = "Consolas"`.

If you don't like italics at all, switch them off in every theme:

```lua
iv.opt.italic = false
```

## The lines under mistakes

Errors and warnings have a wavy line, and advice has a dotted one. Old code that you should replace is struck through.

Some terminals have only straight lines, and then the letters have the colour of the mistake too. iv asks your terminal what it can do. If you see straight lines although your terminal has wavy ones, tmux is probably between them. Tell it what your terminal can, in `~/.tmux.conf`:

```text
set -as terminal-features ",*:usstyle"
```

## The colours look wrong

Themes need a terminal that shows 16 million colours. Most do, and tell programs so with the variable `COLORTERM`. Without it, iv takes the nearest of 256 colours.

- **With SSH,** the variable often gets lost. Write `export COLORTERM=truecolor` in the settings of the shell on the other computer.
- **In GNU screen,** there are only 256 colours.

See also: [Finding files and text](picker.md), [In a window](window.md)
