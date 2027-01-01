<!-- search: search, find, look for, pattern, regex, regular expression, next match, previous match, hlsearch, incsearch, noh, highlight, case, whole word -->
# Searching

Find a text or a pattern in the file that you are in. To look through all files of a folder, use [the picker](picker.md).

| Key | What it does |
|:--|:--|
| `/` | Search forward: type `/name` and `Enter` |
| `?` | Search backward |
| `n` `N` | The next match, and the one before |
| `*` `#` | Search for the word at the cursor, forward and backward. In Visual mode, for the selected text |
| `g*` `g#` | The same, also inside longer words |
| `gn` | Select the match. `cgn` changes it, and then each `.` changes the next one |

While you type, iv already shows the matches and how many there are. `Ctrl-G` and `Ctrl-T` go to the next and the previous one without leaving the line.
`Enter` stays there, and `Escape` goes back to where you were. Then `Ctrl-O` also goes [back](going-back.md).

`:noh` or `Ctrl-L` takes the colour away until the next search.

## Small and large letters

Searches tell `name` and `Name` apart. Most people like it better if only large letters do. Put this in your settings:

```lua
iv.opt.ignorecase = true
iv.opt.smartcase = true
```

Then `/name` finds both, and `/Name` only `Name`. For one search, write `\c` anywhere in it to find both, or `\C` to tell them apart.

## Patterns

Patterns are those of Vim. Most characters stand for themselves. These don't:

| Write | To find |
|:--|:--|
| `.` | Any character |
| `^` `$` | The start and the end of a line |
| `\d` `\w` `\s` | A digit, a letter of a name, a space or a tab |
| `[abc]` `[^abc]` | One of these, or anything but these |
| `*` | As many as possible of what stands before it, or none |
| `\+` `\=` | At least one, one or none |
| `\{2,4}` `\{-}` | Two to four, as few as possible |
| `\<` `\>` | The start and the end of a word |
| `\(` `\)` | A group |
| `\n` `\_s` | The end of a line, a space or the end of a line |
| `\zs` `\ze` | Where the match starts and ends, if there is more around it |

`one\|two` finds one or the other. After `\v`, signs work without a backslash, as in other languages: `/\v(get|set)\w+`. After `\V`, everything stands for itself but the backslash.

## More than a pattern

- Nothing: `/` and `Enter` search for the same again.
- `/end/e` goes to the end of the match, `/end/+1` to the line below it.
- `/one/;/two` finds `two` behind the next `one`.
- After an operator, it is a motion: `d/end` deletes up to `end`, and `y?start` copies back to `start`.

## The line that you type in

`Up` and `Down` bring back what you have searched for before, if it begins as the line does. `Ctrl-R` and `Ctrl-W` put in the word at the cursor,
`Ctrl-R` and `"` what you have copied. `Ctrl-W` deletes a word, `Ctrl-U` everything.

See also: [Replacing text](replace.md), [Finding files and text](picker.md), [Typing in many places at once](many-cursors.md)
