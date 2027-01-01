<!-- search: replace, substitute, search and replace, find and replace, replace all, change all, rename in file, :s, :%s, gdefault -->
# Replacing text

Replace a text or a pattern with something else, in a line, in some lines or in the whole file.

| Type | What it does |
|:--|:--|
| `:%s/old/new/g` | Replaces every `old` in the file |
| `:%s/old/new/gc` | The same, but asks each time |
| `:s/old/new/` | Replaces the first `old` in this line |
| `:s/old/new/g` | Replaces every `old` in this line |
| `:%s//new/g` | Replaces what you have [searched for](search.md) last |

While you type, the window already shows how the lines will look. Nothing has changed until you press `Enter`, and `Escape` leaves it all as it was.

To replace only in some lines, select them in Visual mode and press `:`. iv writes `'<,'>` for you, which means those lines: `:'<,'>s/old/new/g`.
There are [more ways to name lines](many-lines.md).

`u` takes all of it back at once.

## One at a time

With `c` at the end, iv goes from match to match and asks.

| Key | What it does |
|:--|:--|
| `y` | Replace this one |
| `n` | Leave this one |
| `a` | Replace this one and all others |
| `l` | Replace this one, and stop |
| `q` or `Escape` | Stop |

## What you can write in the new text

| Write | What it stands for |
|:--|:--|
| `&` or `\0` | What was found: `:s/name/"&"/` puts it in quotes |
| `\1` to `\9` | What the first to ninth `\(..\)` of the pattern found |
| `\r` or `\n` | A new line |
| `\t` | A tab |
| `\u` `\l` | The next character becomes large or small |
| `\U` `\L` | Everything up to `\E` becomes large or small |
| `~` | The new text of the last time |
| `\&` `\~` `\/` `\\` | The character itself |

`:%s/\v(\w+) (\w+)/\2 \1/` swaps the first two words of each line.

If your texts have a `/` in them, take another sign between the parts: `:s#/usr/bin#/opt/bin#`.

## Letters at the end

| Letter | What it does |
|:--|:--|
| `g` | All matches in a line, and not only the first one |
| `c` | Asks each time |
| `i` `I` | Large and small letters are the same, or not |
| `n` | Only counts, and changes nothing |
| `e` | No message if there is no match |

If you always want `g`, put `iv.opt.gdefault = true` in your settings. Then `g` means only the first one.

## Again

| Key | What it does |
|:--|:--|
| `&` | The last `:s` again, in this line |
| `g&` | The last `:s` again in the whole file, for what you have searched for last |

To replace something in many files, use [a list of places](places.md#changing-all-of-them).

See also: [Searching](search.md), [Changing many lines at once](many-lines.md), [Typing in many places at once](many-cursors.md)
