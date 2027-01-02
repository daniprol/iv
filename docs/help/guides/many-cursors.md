<!-- search: several cursors, multiple cursors, multicursor, multi-cursor, edit in many places, number lines, Q, zq, q=, gQ, Ctrl-L -->
# Typing in many places at once

`Q` leaves a cursor here. Go on to the next place and press `Q` again, and then everything that you type or delete happens at all of them.

For example, `Q`, `j`, `Q`, `j` and then `A;` puts a `;` at the end of three lines: where you are now, you don't need a `Q`. `Ctrl-L` takes all cursors away but one.

| Keys | What they do |
|:--|:--|
| `Q` | Leaves a cursor here, or takes it away again |
| `Alt` and a click | The same, where you click |
| `zqw` | A cursor at every word from here on. After `zq`, every motion works: `zqj` is at every line, `zqf,` at every comma in the line. |
| `vipzqw` | The same, but only in what is selected |
| `VjjQ` | A cursor in each selected line |
| `q=` | Motions move all cursors, or only the main one again |
| `]C` and `[C` | Go to the next cursor, and back |
| `g Ctrl-A` | Types 1 at the first cursor, 2 at the second, and so on. `5g Ctrl-A` starts with 5. |
| `Ctrl-L` | Takes the cursors away |
| `gQ` | Brings them back |

- After `Q` and `zq`, motions move only the main cursor, so that you can get to the next place. After `Q` on a selection, they move all of them.
- Each cursor does what it would do alone. `ciw` changes a different word at each one, and each has its own copied text.
- After `Ctrl-L`, `p` puts in what all cursors have copied, one line for each.
- `u` takes back what all of them did.
- The line below the window says how many cursors there are.
