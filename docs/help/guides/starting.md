<!-- search: command line, arguments, options, nvim +10, +10, line number, several files, many files, folder, directory, stdin, standard input, pipe, pager, less, git diff, -c, -u NONE, --clean, clean start, without settings, without plugins, start, launch, open at line, EDITOR, xargs -->
# Starting iv

| In the shell | iv |
|:--|:--|
| `iv` | Starts with an empty text, and shows your recent projects |
| `iv notes.txt` | Opens a file, or starts a new one |
| `iv main.py test.py` | Opens both and shows the first. `]b` goes to the next |
| `iv main.py:12`, `iv main.py:12:5` | Goes to line 12, and to column 5. So you can paste what a compiler says |
| `iv +12 main.py` | Goes to line 12 too |
| `iv + log.txt` | Goes to the last line |
| `iv +/word notes.txt` | Goes to the first line with this word |
| `iv .` | Works in this folder, and shows its files [as a tree](file-tree.md) |
| `iv -c 'set nowrap' notes.txt` | Runs a [command](command-line.md) as soon as the file is open. You can write `-c` several times |
| `iv --clean` | Leaves your settings and plugins out, to find out whether a problem comes from them |
| `iv --window` | Opens [a window of its own](window.md). Everything above works there too |
| `iv ssh://web/srv/app/main.py` | Opens a file [on another computer](remote.md) |
| `iv --headless` | Edits files [without a screen](headless.md), for scripts |
| `iv ctl` | Shows files and changes in an iv that is [already open](ctl.md) |
| `iv -- -x.txt` | Opens a file whose name begins with a `-` or a `+` |

## A text from another program

```sh
git diff | iv
```

The text has no name yet. `:w notes.txt` saves it, and `:q` warns you as long as you haven't. `iv -` does the same, for programs that want to write the name of a file.

## As the editor of Git and other programs

Most programs start the editor that the variable `EDITOR` names. Write this into the settings of your shell, such as `~/.zshrc` or `~/.bashrc`:

```sh
export EDITOR=iv
```
