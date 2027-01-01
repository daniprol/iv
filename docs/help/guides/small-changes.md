<!-- search: numbers, increment, decrement, count up, wrap lines, line width, reflow, format, comments, textwidth, gq, gw, Ctrl-A, Ctrl-X -->
# Counting up, and breaking long lines

`Ctrl-A` adds 1 to the number at the cursor or after it, and `gqip` breaks the long lines of a paragraph.

## Numbers

| Keys | What they do |
|:--|:--|
| `Ctrl-A` and `Ctrl-X` | Add 1, or take 1 away. `10 Ctrl-A` adds 10. |
| `g Ctrl-A` on selected lines | Adds 1 to the first number, 2 to the second, and so on. So ten lines with a 0 become a list from 1 to 10. |

This also works with numbers such as `0xff` and `0b101`.

## Long lines

| Keys | What they do |
|:--|:--|
| `gqip` | Makes the lines of this paragraph as long as they may be, and no longer |
| `gqq` | The same for one line. `gq` takes every motion, and what is selected. |
| `gw` | Like `gq`, and the cursor stays where it is |

- Lines end before column 80. `iv.opt.textwidth = 100` chooses another width, and then iv also starts a new line while you type.
- In a comment, each new line starts with `//` or whatever the comment has. In a list, the text stays behind the `-`.
- `J` is the opposite, and makes one line out of two. It takes away the `//` in the middle.
