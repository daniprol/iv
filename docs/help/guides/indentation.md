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

`iv.opt.tabstop = 4` in [your settings](settings.md) says how wide a tab looks.

See also: [Folding code](folds.md), [Your settings](settings.md)
