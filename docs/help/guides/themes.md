<!-- search: theme, themes, colorscheme, colourscheme, color scheme, colour scheme, colors, highlight, hi, dark mode, light mode, background, termguicolors, truecolor, catppuccin, tokyonight, gruvbox, kanagawa, rose pine, everforest, nord, dracula, onedark -->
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

`default` means no theme. In a terminal, iv then uses the 16 colours that you have chosen for the terminal, and its background. The window then uses `blood`.

`:theme nord` takes a theme without the list. `:colorscheme nord` does the same.

## The colours look wrong

Themes need a terminal that shows 16 million colours. Most do, and tell programs so with the variable `COLORTERM`. Without it, iv takes the nearest of 256 colours.

- **With SSH,** the variable often gets lost. Write `export COLORTERM=truecolor` in the settings of the shell on the other computer.
- **In GNU screen,** there are only 256 colours.

See also: [Finding files and text](picker.md), [In a window](window.md)
