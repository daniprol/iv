<!-- search: undo, redo, undo tree, undotree, undolist, history of changes, earlier, later, time travel, go back in time, ten minutes ago, restore old text, g-, g+, U, revert -->
# Undoing changes

`u` takes back the last change, and `Ctrl-R` makes it again.

What you typed between `i` and `Escape` is one change, and so is everything that one command or one macro has done.

| Keys | What they do |
|:--|:--|
| `u`, `3u` | Takes back one change, or three |
| `Ctrl-R` | Makes again what you have taken back |
| `U` | Takes back all changes in the line that you changed last |

## As the text was ten minutes ago

| Type | What you get |
|:--|:--|
| `:earlier 10m` | The text of ten minutes ago. Seconds are `s`, hours are `h`, and days are `d` |
| `:later 10m` | Ten minutes further again |
| `:earlier 5` | The text before the last five changes |
| `:earlier f` | The text as it is in the file |

## If you have typed something after an undo

Then `Ctrl-R` can't go back to what you had before. But iv never forgets a text: `g-` goes through all texts in the order in which you had them, one by one, and `g+` goes forward. `:earlier` and `:later` do that too.

When you quit iv, the changes that it remembers are gone.

See also: [Going back to a place](going-back.md), [Opening and saving files](files.md#if-iv-or-the-computer-crashes)
