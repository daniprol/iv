<!-- search: ctl, remote, nvim --server, nvr, neovim-remote, --remote, agent, agents, claude, claude code, codex, copilot, ai, llm, assistant, socket, ipc, rpc, diff, review, propose, patch, diagnostics, json, IV_SOCKET, AGENTS.md, running iv, other terminal, proposal -->
# Driving iv from another program

`iv ctl` lets a script, a coding agent or another terminal work with the iv that you already have open.

```sh
iv ctl open src/main.py:12
```

| Write | What it does |
|:--|:--|
| `iv ctl open FILE:LINE ..` | Shows files. `:LINE` can be left out, and a `:COLUMN` can follow |
| `iv ctl diff FILE NEW` | Asks you whether `FILE` may become as `NEW`, and waits for your answer |
| `iv ctl diagnostics FILE ..` | Prints the errors and warnings of [language servers](language-servers.md) |
| `iv ctl notes` | Prints the [notes](notes.md) that you have written on lines |

Programs can't press keys or run commands in your iv, and they never move your cursor while you type. For work without you, there is [`iv --headless`](headless.md).

## Which iv?

In [a terminal inside iv](terminal.md), it is that iv. Elsewhere it is the one that works in the folder of the file, and if there are several, the one that you have used last.

If you are typing at that moment, a file that a program opens appears in the window beside yours. Otherwise it takes your window, and `Ctrl-O` goes back.

## When a program wants to change a file

A list of the changes opens along the bottom, and your cursor stays where it is. Type `:proposal` to go there. The window above shows the place of each change.

| Key | What it does |
|:--|:--|
| `y` | Takes this change |
| `n` | Refuses it |
| `Y`, `N` | Takes or refuses all that are left |
| `q` | Closes the list. `:proposal` opens it again |

Your file stays as it is until you take something. When all is decided, iv saves the file, unless you had changes of your own in it that weren't saved. `u` takes back what you have taken.

## For coding agents

Put this into the file that your agent reads, such as `AGENTS.md` or `CLAUDE.md`:

```markdown
I use the editor iv, and it is open while you work.
- To show me a place, run `iv ctl open FILE:LINE`.
- To check a file after you have changed it, run `iv ctl diagnostics FILE`. It says who has looked at it, or that nobody could.
- If I want to decide about a change first, don't write the file. Pipe its whole new text into
  `iv ctl diff --from YOUR_NAME FILE`. It waits for me, saves what I have taken, and prints how much that was.
  That can take long. If you stop it before that, the question goes away, so run it with the longest time limit that you have.
  If I have taken only a part, read the file again.
- If I say that I have written notes, run `iv ctl notes`. It prints them, with file, line and code.
```

Some agents run programs in a sandbox, and that may not let them reach iv. Then `iv ctl` says that no iv is running or answers, and you have to allow it there.

An agent may also write files by itself. iv then loads them again, and `u` goes back to the text before. [`:gitreview`](review.md) shows all that it has changed since you last staged something.

## In scripts

`iv ctl diff FILE` without a second file reads the new text from the standard input:

```sh
sort names.txt | iv ctl diff --from sort names.txt
```

`iv ctl diagnostics` writes one line for each problem, as compilers do. Without a file, it reports everything that the language servers know. With `--json` it is an object:

```json
{
  "problems": [
    {
      "path": "/home/ada/garden/main.py", "line": 3, "column": 5, "end_line": 3, "end_column": 10,
      "severity": "error", "message": "\"total\" is not defined", "source": "Pyright"
    }
  ],
  "checked_by": ["pyright"],
  "not_ready": []
}
```

Lines and columns count from 1, and columns count bytes. `iv ctl notes --json` is `{"notes": [..]}`, each with `path`, `line`, `end_line`, `code` and `text`.

`iv ctl diagnostics` waits up to 10 seconds for servers that are still starting. `not_ready` says what is missing after that, and `checked_by` who has looked. Without `--json`, both go to the error output.

| Exit code | What it means |
|:--|:--|
| 0 | It has worked. For `diff`: you have taken at least one change, or there was none |
| 1 | It hasn't, such as when no iv is running. The error output says why |
| 2 | Wrong arguments |
| 3 | Only for `diff`: you have refused everything |

## Who can connect

Only programs that run as you, on this computer. iv doesn't listen on the network. It isn't there on Windows yet.

## If you know Neovim

| Neovim | iv |
|:--|:--|
| `nvim --server ADDRESS --remote FILE` | `iv ctl open FILE` |
| `$NVIM` in a terminal | `$IV_SOCKET` |
| `nvim --server ADDRESS --remote-send KEYS`, `--remote-expr` | Not there, on purpose. Use [`iv --headless`](headless.md) |

See also: [Editing files from a script](headless.md), [Programs in a window](terminal.md), [Language servers](language-servers.md)
