# Programs that drive iv

`iv ctl` lets a program talk to an iv that is already running: a script, a coding agent, or you in another terminal.

| Command | What it does |
|:--|:--|
| `iv ctl open src/main.rs:12` | Shows a file, at a line |
| `iv ctl diff src/main.rs new.rs` | Shows how a new version differs, waits until somebody has decided, and says what they have taken |
| `iv ctl diagnostics --json src/main.rs` | Says what language servers find wrong |
| `iv ctl notes` | Prints the notes that somebody has written on lines, for a coding agent |

This page is for people who work on iv. The one for users is [iv ctl](help/guides/ctl.md).

## What others do

- **Neovim** listens on a socket. Who can reach it can run anything in the editor, also Lua and shell commands. `nvim --server ADDRESS --remote FILE` opens a file,
  but takes the window where somebody types. It can't wait until a file is closed.
- **VS Code** has `code FILE` and `code --diff`, and sets a variable in its terminals so that the command finds its window.
- **Claude Code** looks for editors in a folder with one file for each, and asks them to show a diff. The answer comes when the person has accepted or refused it. The
  editor listens on a port of the network, so it needs a secret key.
- **The Agent Client Protocol** turns it around: the editor starts the agent, and talks to it over standard input and output.

We take the variable for terminals and the question that waits. We don't take the port, and we don't take "run anything".

## Finding the right iv

Each iv listens on a Unix socket: a file that two programs can talk through. It is in `$XDG_RUNTIME_DIR/iv`, or else in `iv/running` in the folder for state, and its name is the
number of the process and the time when it started.

`iv ctl` chooses like this:

1. In a terminal inside iv, the variable `IV_SOCKET` says which one it is. If that one is gone, the search goes on.
2. Otherwise it asks all that run: where do you work? One that works in a folder around the file is right, and the closest folder wins. For `diagnostics` without a file,
   the folder where `iv ctl` runs counts.
3. If several are left, or none fits, it takes the one that somebody has used last.

An iv that doesn't answer within half a second doesn't count, such as one that somebody has stopped with `Ctrl-Z`.

An iv that crashed leaves its socket behind. Nobody answers there, so the next iv that starts deletes it.

## Who may connect

**Only the same user, and only on this computer.** The folder belongs to the user and nobody else can open it. The socket has the same permissions. And both sides ask the
system who is at the other end, and hang up if it's somebody else. Nothing listens on the network.

`ssh` can carry a socket to another computer (`ssh -R`). That is a decision of the person who types it.

## What a program may do without asking

Programs of the same user can change all files and settings of that user anyway, so this isn't a wall against attacks. It is about surprises: **nobody should lose a text,
or type into the wrong one, because of a program.**

| | |
|:--|:--|
| Show a file | Yes |
| Read what language servers say | Yes, for files that are open. Another one is opened for that, without a window |
| Read the notes on lines | Yes, they are for agents. iv shows them as sent after that, and says so |
| Change a text, or a file | Only what the person takes, change by change |
| Run a command, keys or Lua | No. There is no such message. `iv --headless` does that, with an editor of its own |
| Trust a project | No. `.iv.lua` and language servers that run code still wait for `:trust` |

## What the person sees

**A program never takes the keyboard.** Somebody who types in one text must not go on in another one.

- **`open`** uses the window with the cursor only if nobody is busy there: Normal mode, nothing half typed, and no key for two seconds. Otherwise the file appears in the window beside it, and
  the cursor stays. A terminal always counts as busy.
- **`diff`** opens a list of the changes along the bottom, and the cursor stays where it is. `:proposal` goes there. If another program is in front, a notification of the system says that somebody waits.
- The list has the old and the new lines of each change, with `-` and `+`. While the cursor is in it, the window above shows the place. `y` takes a change and `n` refuses it, as in `git add -p` and in iv's other questions. `Y` and `N` are for all that are left.
  The text doesn't change before that.
- What somebody takes is an ordinary edit, so `u` brings the old text back. At the end iv saves the file, unless it had other changes that weren't saved. Then that is the person's decision, and the answer says so.
- The person may go on typing in the file meanwhile. iv compares again after each edit.
- If the program goes away, its list goes too.

**When a program changes the file itself,** without asking iv, that is as before: a text without changes of its own gets the new version, with the cursor at the same place, and `u` goes back to the old one. If the text
has changes that aren't saved, iv keeps them and says what has happened.

## The format

JSON-RPC 2.0, in UTF-8, with one message per line. The Agent Client Protocol does the same. The package `rpc` reads and writes it.

```
-> {"jsonrpc":"2.0","id":1,"method":"hello","params":{}}
<- {"jsonrpc":"2.0","id":1,"result":{"protocol":1,"folder":"/home/ada/garden","idle_seconds":4}}
-> {"jsonrpc":"2.0","id":2,"method":"open","params":{"files":[{"path":"/home/ada/garden/main.rs","line":12}]}}
<- {"jsonrpc":"2.0","id":2,"result":{}}
```

| Method | Parameters | Result |
|:--|:--|:--|
| `hello` | none | `protocol`, `folder`, `idle_seconds` since the last key |
| `open` | `files`: each with `path`, and maybe `line` and `column` | nothing |
| `diff` | `path`, `text`, and maybe `program`: who asks | `taken` and `refused`: how many changes. `is_saved` |
| `diagnostics` | `paths`, empty for all | `problems`, `checked_by`: the names of servers that have looked, and `not_ready`: sentences that say what is missing, such as a server that wasn't ready in time |
| `notes` | none | `notes`: each with `path`, `line`, `end_line`, `code` and `text`. A plugin has them, so iv asks its plugins and answers with an empty list if none does |

Paths start at the root. Lines and columns count from 1, as in the messages of compilers, and a column counts bytes. An iv that doesn't know a method answers with the error -32601, so an older one can say what it lacks. New
fields may come at any time, and who doesn't know them leaves them out.

## How it is built

```
iv ctl ── socket ── workers/connections ── Reply.ProgramAsks ──> iv/control
                                        <── Request.AnswerProgram ──
```

- `workers/connections` has one thread for the socket and all connections. It starts after the first picture, so it costs the start nothing. It knows the format, and the editor doesn't.
- `iv/control` is the part of the editor: where a file appears, the list of changes, and who still waits for an answer.
- `app/ctl` is the command: its arguments, finding the right iv, and what it prints.

The line to iv's workers on another computer, for `iv ssh://`, is something else: two iv of the same version talk there, in binary, and nobody else. An `iv ctl` on the other computer reaches the iv
on this one through a socket that `ssh` carries.

## Not now

- `--wait`, for `EDITOR` in a terminal inside iv. It needs a way to say "I'm done with this file".
- Windows. Blood has no such sockets there, so iv starts as usual and nobody can connect.
- An agent that iv starts itself: [Reviewing what an agent writes](agent-edits.md).
