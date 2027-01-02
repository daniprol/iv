<!-- search: indent, reindent, format, tabs, spaces, tab width, expandtab, shiftwidth, softtabstop, tabstop, autoindent, smartindent, cindent, indentexpr, editorconfig, sleuth, retab -->
# Tabs, spaces and indentation

iv indents a file as it already is, and a new file as most people do in its language. You don't have to set anything.

```text
if ready:⏎        the next line is deeper
    start()⏎      and this one stays there
else:             goes back as soon as you have typed it
```

- **Enter** and `o` go one step deeper after `{`, `:`, `then`, `<div>` and the like, in all languages with [exact colours](colours.md) and in Blood.
- **What closes a block**, such as `}`, `end` or `</div>`, goes one step back.
- **After `return`** in Python, the next line goes one step back too, because nothing can follow it in its block. The same is true for `raise`, `pass`, `break` and `continue`.
- **Tab** and **Backspace** go one step further or back. So do `>>` and `<<` for lines that are there already.
- **A line that you have indented yourself** stays where you have put it.

## Code that is there already

`=` indents it again, for example after you have pasted something or put an `if` around it:

| Keys | What they do |
|:--|:--|
| `==` | This line |
| `=ap` | The paragraph around the cursor |
| `=i{` | What is between the braces |
| `gg=G` | The whole file |
| `=` in Visual mode | What you have selected |

A line that goes on with the one above keeps its distance to it, so what you have aligned stays aligned. Texts over several lines and comments keep their inner shape too. And where iv can't read the code because something is missing, it leaves the lines alone.

In Python and YAML the indentation is a part of the code, so `=` can't know it. There it only indents what is in brackets.

`=` only moves lines. To have a program write your code in its way, see [Language servers](language-servers.md).

## Choosing another indentation

In [your settings](settings.md), say how new files are indented:

```lua
iv.opt.expandtab = true    -- with spaces, and not with tabs
iv.opt.shiftwidth = 4      -- four of them for each step
iv.opt.softtabstop = 4     -- also for the Tab key
```

Now this counts for all languages, apart from Makefiles, which only work with tabs. A file that is indented already still keeps its way.

`iv.opt.tabstop = 4` says how wide a tab looks.

See also: [Folding code](folds.md), [Your settings](settings.md)
