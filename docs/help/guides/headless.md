<!-- search: headless, batch, script, shell, pipe, filter, stdin, stdout, standard input, ci, automation, command line, exit code, sed, argdo, nvim -es, nvim -l, ex mode, silent, without a screen, many files, clean, update plugins -->
# Editing files from a script

`iv --headless` edits files without opening a screen, with the keys and commands that you know.

```sh
iv --headless -c '%s/colour/color/g' -c w notes.txt
```

| Write | What it does |
|:--|:--|
| `-c COMMAND` | Runs a command, as you type it after the `:` |
| `-k KEYS` | Presses keys, written as in your settings: `-k 'ggdd<C-a>'` |
| `-l SCRIPT` | Runs a file with Lua. What it prints goes to the standard output |
| `--clean` | Leaves out your settings, so that the script does the same for everybody |
| `--` | Everything after it is a file, also if it begins with `-` |

You can use `-c`, `-k` and `-l` as often as you like. iv does them in this order, and each one waits until the one before it is done. Then iv ends, so there is no `:q` to forget.

## Many files

iv does all steps with one file after the other. Nothing stays from one to the next.

```sh
iv --headless --clean -c '%s/colour/color/ge' -c w docs/*.md
```

The `e` says that a file without a match is fine. See [Replacing text](replace.md).

## As a part of a pipe

With `-` as the file, iv takes the text from the standard input, and writes it to the standard output at the end.

```sh
sort names.txt | iv --headless -k 'ggO# Names<Esc>' - > list.txt
```

## With Lua

A script does what it does in your settings. [Writing a Lua plugin](lua-plugin.md) has the functions.

```lua
-- count.lua
local buffer = iv.api.buffer()
print(buffer:path(), buffer:line_count())
```

`iv --headless -l count.lua *.md` prints the length of each file. With `-l -`, the script itself comes from the standard input.

To test a plugin, let your script call `error("what went wrong")`.

## Updating your plugins

`iv --headless -c 'pluginupdate!'` takes the newer versions of [your plugins](plugins.md), and ends when they are there.

## If something goes wrong

The first step that fails ends the work on a file. So a `-c w` after it doesn't save something half done. iv goes on with the next file, and says at the end that something has failed:

| Exit code | What it means |
|:--|:--|
| 0 | Everything has worked |
| 1 | Something has failed, and the error output says what and where |
| 2 | iv didn't understand its arguments, and has done nothing |

These count as failures too:

- Your settings have a mistake. `--clean` leaves them out.
- A key can't do anything, such as `fx` in a line without an `x`.
- A text has changed, and nobody has saved it. Write `-c w`, or `-c 'q!'` if that is what you want.
- A script waits for a key at the end.

Everything else that iv says, such as `Saved notes.txt.`, goes to the error output. Put `2>/dev/null` behind the command if you don't want to see it.

## What is different from iv with a screen

Language servers and [Git signs](git.md) don't start, scripts may run for longer than a second, and iv keeps no copy of what isn't saved.

## If you know Neovim

| Neovim | iv |
|:--|:--|
| `nvim --headless -c 'CMD' -c 'wq' FILE` | `iv --headless -c 'CMD' -c w FILE` |
| `nvim --headless -c 'argdo CMD \| w' -c qa FILES` | `iv --headless -c 'CMD' -c w FILES` |
| `nvim -l script.lua` | `iv --headless --clean -l script.lua` |
| `nvim -es -c 'norm …'` | `iv --headless -k '…'` |
| `… \| nvim -es '+CMD' '+%print' '+q!' /dev/stdin` | `… \| iv --headless -c 'CMD' -` |

See also: [Replacing text](replace.md), [Running programs](programs.md), [Your settings](settings.md)
