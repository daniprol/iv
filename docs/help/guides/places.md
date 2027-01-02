<!-- search: quickfix, quickfix list, location list, :grep, :vimgrep, :make, :copen, :cn, :cnext, :cdo, :cfdo, ]q, [q, compiler errors, build errors, search and replace in files, replace in project, rename everywhere, all files, project wide -->
# Going through a list of places

Find something in all files, or let a compiler tell you what is wrong, and go from one place to the next. Vim calls this the quickfix list.

Type `:grep TODO`. iv lists every line with `TODO` in a window at the bottom. `Enter` goes to one, and `]q` to the next.

## Where a list comes from

| Type | What is in the list |
|:--|:--|
| `:grep name` | Each line with `name` in the files of the project |
| `:grep` | The same for the word at the cursor |
| `:grep -w "two words" src` | Whole words, only in the folder `src` |
| `:make` | Each place where `make` says that something is wrong |
| `:make test` | The same for `make test` |
| `Ctrl-Q` in the [picker](picker.md#going-through-everything-that-matches) | All files or lines that match, or those that you have marked with `Tab` |

You can go on working while they run. `Ctrl-C` in Normal mode stops them.

`:grep` runs `rg` if you have it, with the words behind it as in a terminal. Without it, iv takes `git grep`, or else `grep`. It looks in files as they are saved.

To see results while you type, use [`:pick text`](picker.md), and press `Ctrl-Q` when they are right.

## Going through it

| Type | Where it goes |
|:--|:--|
| `]q` or `:cn` | The next place |
| `[q` or `:cp` | The place before |
| `[Q` and `]Q` | The first one and the last one |
| `]Ctrl-Q` and `[Ctrl-Q` | The next file, and the one before |
| `:cc 5` | The fifth place |
| `:cope` and `:ccl` | Opens and closes the window with the list. In it, `q` closes it too |
| `:col` and `:cnew` | An older list, and a newer one. iv keeps ten |

The places stay right when you add or delete lines above them.

## Changing all of them

Press `i` in the list, or type `:cedit`, to [edit all the places as one text](many-files.md). You see what you change, and `:w` saves all the files.

Without looking at them, `:cdo` runs a command at each place, and `:cfdo` once in each file. To replace a name in the whole project:

1. `:grep -w total` lists the lines.
2. `:cdo s/total/sum/g` changes them. iv stops at the first place where something goes wrong.
3. Look at the files, and go back with `u` in one that you don't like.
4. `:wa` saves all of them.

If a [language server](language-servers.md) knows your code, `:rename` is better for names.

See also: [Editing many files at once](many-files.md), [Replacing text](replace.md), [Finding files and text](picker.md), [Running other programs](programs.md)
