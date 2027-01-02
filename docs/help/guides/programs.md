<!-- search: shell, terminal, external program, command line, run, filter, pipe, make, build, :!, bang, :r, :read, output, sort with a program, format with a program, jq, prettier -->
# Running other programs

Run a program without leaving iv, or send a part of your text through one.

| Type | What it does |
|:--|:--|
| `:!make` | Runs `make` and shows what it writes |
| `:!!` | Runs the last program again |
| `:%!jq .` | Sends the whole file through `jq`, and takes its output instead |
| `:r !date` | Puts the output of `date` below this line |
| `:w !wc` | Gives the text to `wc`, and shows its output |

You can go on working while `:!make` runs. `Ctrl-C` in Normal mode stops it. Keys that you type after `:%!` or `:r !` wait for the output, because they are for the new text.

If a program fails, your text stays as it was, and iv shows what went wrong. `u` takes an output back.

## Only some lines

| Press | Then type | What it does |
|:--|:--|:--|
| `!ip` | `sort` | Sorts this paragraph |
| `!!` | `sh` | Runs this line as a command, and puts the output in its place |
| `3!!` | `sort` | Sorts three lines |
| `!` in Visual mode | `column -t` | Makes columns of the selected lines |

Each of them opens the `:` line with the right lines in it, and you only add the program.

## The name of the file

A `%` that stands alone is the whole name of the file: `:!python %`.

| Write | For `/home/me/a.tar.gz` |
|:--|:--|
| `%` | `/home/me/a.tar.gz` |
| `%:h` | `/home/me`, its folder |
| `%:t` | `a.tar.gz` |
| `%:r` | `/home/me/a.tar` |

`\%` is an ordinary percent sign.

## Files

| Type | What it does |
|:--|:--|
| `:r notes.txt` | Puts a file below this line |
| `:2,4w part.txt` | Saves only the lines 2 to 4, in another file |

Programs that want to talk to you, such as `:!vim`, don't work here. [`:terminal vim`](terminal.md) does.

## On Windows

`sh` runs your line if it is in your `PATH`. Git for Windows can put it there. Otherwise `cmd` does, which knows `dir`, `sort` and `|` too.

To go through what a compiler finds, one by one, use [`:make`](places.md).

See also: [Changing many lines at once](many-lines.md), [Opening and saving files](files.md)
