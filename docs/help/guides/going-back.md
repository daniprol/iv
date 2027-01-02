<!-- search: jump back, last position, where was I, marks, bookmark, Ctrl-O, Ctrl-I, jumplist, changelist, :marks, :jumps, :changes, list, forward, place, edit -->
# Going back to a place

`Ctrl-O` goes back to where you were before the last jump, also in another file, and `Ctrl-I` goes forward again. Jumps are the keys that go far, such as `G`, `gg`, `%`, `(`, `}` and `'a`. Each window remembers its own last 100.

## Where you changed something

| Keys | Where they go |
|:--|:--|
| `g;` and `g,` | To the change before, and to the next one |
| `` `. `` | To the last change |
| `gi` | To where you typed last, and you can go on typing |
| `gv` | Selects again what you selected last |

## Marks: places with a name

`ma` gives the place at the cursor the name `a`. Then `` `a `` goes there, and `'a` goes to the first character in that line. All of this works after an operator too: `` d`a `` deletes up to the mark.

- `a` to `z` belong to one file, so each file has its own.
- `A` to `Z` are for all files. `` `A `` opens the other file if it has to. They are still there after you quit iv.
- A mark moves along when the text before it changes. It goes away when its line is deleted.
- `` `` `` goes back to where you were before the last jump in this file. Press it again to go there and back.

`:marks` lists them with their lines. Type a few letters to find one, and `Enter` goes there. `:jumps` does the same for the places of `Ctrl-O`, and `:changes` for those of `g;`.

`:delmarks A` deletes a mark. `a` to `z` and the jumps are gone when you quit iv. Setting `A` in another file moves it there, also if that is in another project: there is one `A`.
