<!-- search: range, ranges, line numbers, many lines, several lines, sort, sort lines, move lines, copy lines, duplicate line, delete lines, matching lines, :g, global, :norm, normal, retab, center, :center, :left, :right, align text, goto line, go to line -->
# Changing many lines at once

Commands after `:` can work on any lines of the file, wherever the cursor is.

| Type | What it does |
|:--|:--|
| `:20` | Goes to line 20 |
| `:5,8d` | Deletes the lines 5 to 8 |
| `:5,8m.` | Moves them below the cursor |
| `:5,8t.` | Copies them below the cursor |
| `:5,8>` | Moves them one step to the right |
| `:%sort` | Sorts all lines |
| `:%norm A;` | Types `A;` in every line, which adds a `;` at its end |
| `:g/TODO/d` | Deletes every line with `TODO` in it |
| `:v/TODO/d` | Deletes every line without it |

In Visual mode, `:` is for the selected lines. All [commands for lines](../reference/commands.md) have a short name.

## Which lines

Put one line in front of a command, or two with a comma.

| Write | Which line |
|:--|:--|
| `12` | Line 12 |
| `.` | The line of the cursor |
| `$` | The last line |
| `%` | All lines, the same as `1,$` |
| `'a` | The line of the [mark](going-back.md) `a` |
| `'<,'>` | The lines that you have selected last |
| `/end/` | The next line with `end` in it, and `?end?` the one before |
| `.+3` `$-1` | Three lines further, one line before |

After `;`, the next one counts from the line before it: `:/start/;+3d` deletes the line with `start` and three more.

## Every line that matches

`:g/pattern/` and a command run that command on each line with a match.

| Type | What it does |
|:--|:--|
| `:g/^$/d` | Deletes empty lines |
| `:g/^import/m0` | Moves all lines that begin with `import` to the top |
| `:g/name/s/old/new/g` | [Replaces](replace.md), but only in lines with `name` |
| `:g/name/norm @q` | Plays the [recorded keys](macros.md) in `q` on each of them |
| `:g/one/y A` | Collects them in the register `a` |

`:norm` and `:g` don't use your keymaps, so that they do the same for everybody.

## Sorting

| Type | What it does |
|:--|:--|
| `:sort` | Sorts by letters |
| `:sort!` | The other way around |
| `:sort n` | By the first number in each line |
| `:sort u` | Leaves out doubles |
| `:sort i` | Large and small letters are the same |
| `:sort /pattern/` | By what comes after the pattern |
| `:sort /pattern/ r` | By what the pattern finds |

`:%!sort` and the like use [another program](programs.md) for it.

## Moving lines to the middle or to the right

`:center` puts lines in the middle of 80 columns, and `:right` lets them end there. `:center 60` is for 60 columns. `:left` takes away the blanks at the start, and `:left 4` puts four there.

## Very large files

If a command takes long, iv draws in between, and `Ctrl-C` stops it. `u` takes back what it has done until then.

## More than one command

A `|` stands between two commands: `:%s/a/b/g | w` replaces, and then saves. To write a `|` in the name of a file, type `\|`.
`:g`, `:norm` and `:!` take everything behind them, also a `|`.

`@:` runs the last command again, and `u` takes back all that it has done.

See also: [Replacing text](replace.md), [Recording keys](macros.md), [Typing in many places at once](many-cursors.md)
