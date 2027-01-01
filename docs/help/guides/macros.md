<!-- search: record keys, replay, repeat commands, q, @, recording, automate, typing -->
# Recording keys and playing them

`qa` records all the keys that you press next, and `q` ends it. Then `@a` presses them again. That is called a macro.

For example, this puts a `;` at the end of 20 lines: `qa`, `A;`, `Escape`, `j`, `q`, and then `19@a`.

| Keys | What they do |
|:--|:--|
| `qa` to `qz` | Record into this register. The line below the window says so. |
| `qA` | Adds to what is in `a` already |
| `@a` | Plays it. `20@a` plays it 20 times. |
| `@@` | Plays the last one again |
| `Ctrl-C` | Stops one that takes too long |

- A macro stops when one of its keys can't do anything, such as `j` in the last line. So `999@a` is a good way to say "until the end".
- `u` undoes all that a macro has done at once.
- Macros and copied text are in the same registers. So `"ap` shows a macro as text, and after you have corrected it, `"ayy` takes it back.
- What you type while a macro plays comes after it.
