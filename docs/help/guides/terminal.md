<!-- search: terminal, shell, powershell, bash, zsh, fish, program, run, build, tui, htop, lazygit, escape, leave terminal, ctrl-\, tmux, output, scrollback, exit code -->
# Programs in a window

`:terminal` runs your shell in the window, and every other program that works in a terminal too. So a build, a log or a tool such as `htop` can stay next to your text.

| Type | And this runs |
|:--|:--|
| `:terminal` | Your shell |
| `:terminal make test` | One command |
| `:split`, then `:terminal` | Your shell and your text, one above the other |

On Windows, your shell is PowerShell. For another one, set the variable `SHELL` to its whole path, such as `C:\Program Files\Git\bin\bash.exe`.

It starts in the folder of your project. `:te` is the short name.

In it, `iv ctl open notes.txt` shows a file in the iv around it, and [does more](ctl.md) for scripts and coding agents. If a coding agent runs in it, `Space g a` gives it [your notes about the code](notes.md).

## Going back and forth

While the status line says `TERMINAL`, every key is for the program, `Escape` too. Two keys bring you back:

| Keys | Do |
|:--|:--|
| `Ctrl-\` `Ctrl-N` | Goes back to iv |
| `Ctrl-\` `Ctrl-O` | Goes back for one command only, such as `:w` |
| `i` or `a` | Goes to the program again |

These are the keys of Neovim. To leave with two Escapes instead, put this into your [settings](settings.md):

```lua
iv.keymap.set("t", "<Esc><Esc>", "<C-\\><C-n>")
```

## Reading and copying

Back in iv, everything that the program has written is a text. Move in it, search with `/`, and copy with `y`. Nobody can change it, and only the program adds to it. The last 10,000 lines
stay.

`p` types what you have copied into the program.

As long as the cursor is in the line of the program, the window follows what comes next. Go further up, and it stays where you are. `G` and `i` go back to the end.

Clicks and the wheel go to programs that want them. Hold `Shift` to select text there anyway.

## When it ends

Leave the shell with `exit` or `Ctrl-D`, and its window goes with it, or shows your text again. After a single command, the window stays, so that you can read it. The last line says how it has ended, such
as `[ended with code 2]`.

`:q` only closes the window, and the program goes on. So a long build can run while you do something else. iv tells you when it ends, and `:pick buffers` shows it again at any time. `:bd` and `:qa` refuse while a program runs. `:bd!` and `:qa!` end it.
