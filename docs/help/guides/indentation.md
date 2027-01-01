<!-- search: indent, tabs, spaces, tab width, expandtab, shiftwidth, softtabstop, tabstop, autoindent, smartindent, cindent, indentexpr, editorconfig, sleuth, retab -->
# Tabs, spaces and indentation

iv indents a file as it already is, and a new file as most people do in its language. You don't have to set anything.

```text
if ready:⏎        the next line is deeper
    start()⏎      and this one stays there
else:             goes back as soon as you have typed it
```

- **Enter** and `o` go one step deeper after `{`, `:`, `then`, `<div>` and the like, in all languages with [exact colours](colours.md) and in Blood.
- **What closes a block**, such as `}`, `end` or `</div>`, goes one step back.
- **Tab** and **Backspace** go one step further or back. So do `>>` and `<<` for lines that are there already.
- **A line that you have indented yourself** stays where you have put it.

## Choosing another indentation

`indent` is for files that have no indentation yet. Write it in [your settings](settings.md):

```lua
iv.opt.indent = 4
```

| Value | Means |
|:--|:--|
| `"auto"` | What most people use in the language. Without a language, tabs |
| `"tabs"` | Tabs |
| `4` | So many spaces |

It takes the place of `expandtab`, `shiftwidth` and `softtabstop` in Neovim. `iv.opt.tabstop = 4` says how wide a tab looks.

See also: [Folding code](folds.md), [Your settings](settings.md)
