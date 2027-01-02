<!-- search: :, command line, command-line, colon, tab completion, complete command, history, q:, q/, command window, cmdwin, previous command, repeat command, :set, set option, setlocal, number, nowrap, wildmenu, edit command -->
# Typing commands

Press `:` in Normal mode, type a command such as `w` or `split`, and press `Enter`.

You don't need the whole name: `:sp` is `:split`. [All commands](../reference/commands.md) are in this help with their short names. `:w | split` runs two, one after the other.

## Let iv complete it

Press `Tab` to see what fits. iv knows the names of commands, files, themes, options, languages and pages of this help.

| Keys | Do |
|:--|:--|
| `Tab`, or `Ctrl-N` and `Down` | Opens the list, and goes to the next one |
| `Shift-Tab`, or `Ctrl-P` and `Up` | Goes to the one before |
| `/` | Goes into the chosen folder |
| `Ctrl-Y` | Takes the chosen one, and closes the list |
| `Ctrl-E` | Goes back to what you have typed |

After that, type on, or press `Enter` to run the command.

- **If only one fits,** `Tab` takes it, and there is no list.
- **Hidden files** are in the list if you type the dot: `:e .g` and `Tab`.
- **After `:!`**, `Tab` completes files too, with a `\` before each blank.

## Go back to an old command

`Up` and `Down` go through the lines that start like what you have typed. `Ctrl-P` and `Ctrl-N` go through all of them. `@:` runs the last command again.

To change an old command with all keys of Vim, open the window with everything that you have typed:

| Press | What it does |
|:--|:--|
| `q:` | Shows your commands |
| `q/` or `q?` | Shows your searches |
| `Ctrl-F` while you type a command | Shows them too, with this one at the end |
| `Enter` in that window | Runs the line of the cursor |
| `Ctrl-C` in that window | Takes the line back to the bottom of the screen |
| `:q` | Closes the window |

iv forgets these lines when it ends.

`:history` does the same as `q:`, and `:history search` the same as `q/`.

## Commands that you know from Vim

Some commands of Vim have another form in iv. Type the one that you know, and iv says what to use: `:nnoremap`, for example, or `:tabnew`. [What is not in iv](not-in-iv.md) has the larger things.

`:lua` runs a line of Lua, and `:lua =2^10` shows the result. `:silent` and a command runs it without its message.

## Change an option for now

`:set` changes one of the [options](../reference/options/look.md) until iv ends. To keep it, write it in [your settings](settings.md).

| Type | What it does |
|:--|:--|
| `:set number` | Turns an option on |
| `:set nonumber` | Turns it off |
| `:set number!` | Turns it on or off, whatever it is not now |
| `:set ts=4` | Gives it a value. `ts` is the short name of `tabstop` |
| `:set ts?` | Shows its value |
| `:set ts&` | Goes back to what it is without your settings |
| `:set` | Shows all options that you have changed |

`:set sw=2` counts more than [how the file is indented already](indentation.md). `:setlocal sw=2` does the same for this text only. All other options are the same for all files.

See also: [Changing many lines at once](many-lines.md), [Searching](search.md), [Your settings](settings.md)
