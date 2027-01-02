# Files on another computer

How `iv ssh://ada@web/srv/app/main.py` works, and why. The [help page](help/guides/remote.md) says how to use it. The code is in
`workers/remote/`, and the comment at the top of `remote.blood` says where to start.

## The idea

**The editor stays here. Only the workers go to the other computer.**

```
this computer                                            the other computer
┌────────────────────────────────────────┐               ┌──────────────────────────────┐
│ the editor: text, undo, keys, screen   │               │ iv --serve                   │
│      │ iv.Request      ▲ iv.Reply      │      ssh      │   the workers: files, search,│
│      ▼                 │               │ ────────────> │   programs, language servers,│
│ the workers: colours, recovery files,  │ <──────────── │   terminals, images          │
│   settings and plugins, clipboard      │               │                              │
└────────────────────────────────────────┘               └──────────────────────────────┘
```

iv already has this border. The main loop never waits: it asks the package `workers` for everything that is slow, with an `iv.Request`, and
later gets an `iv.Reply`. Both are plain data. So we pack them into bytes, and the workers can be anywhere.

### Why not the whole iv over there?

The first plan (version 0.4 of the [RFC](rfc.md)) was to run iv on the other computer, and to send edits and pictures of buffers. We changed that:

| | The whole iv there | Only the workers there |
|:--|:--|:--|
| A key on a line with 200 ms | Waits for the line, or the client guesses what the key will do | Never waits |
| Connection breaks | The text is there, and you can't see it | The text is here, and you go on typing |
| Settings, plugins, theme, clipboard | Those of the other computer, or copied there | Yours |
| New code | A second editor for the client, which has to agree with the first | Two ends of a pipe, and a list of who does what |
| Two people or windows in one text | Natural | Needs a place that puts the edits in order |

To guess what a key does, the client would need the text, the modes, undo and your keymaps. That is an editor, so we can use the real one. The last
row is what we give up. See [what comes later](#later).

## Who does what

`workers/remote/sides.blood` has the whole list. Blood refuses to compile if a new `Request` is missing there.

- **The other computer:** reading and saving files, the picker and its previews, `:!` and other programs, `:terminal`, language servers, Git
  signs, the file tree, the lists of recent files and projects, and which projects somebody trusts for language servers.
- **This computer:** everything that only needs the text, such as colours, folds and comparing. Settings, plugins and the theme. The clipboard. Recovery files
  and undo files, so what you type and undo is only kept here.
- **Every path belongs to the other computer,** unless it starts with `here:`. `:w here:~/notes.txt` saves a copy on this one. In your
  settings, paths are on this computer, because that is where your settings are.

One iv works on one computer. So nobody has to ask which of three computers `make` runs on.

## What goes over the line

`iv --serve` reads messages on its standard input and writes them on its standard output. Each is a length of four bytes, and a value that Blood's
`@derive(bind.Pack)` has packed: `ToRemote` or `FromRemote` in `messages.blood`. ssh encrypts and compresses them.

**Both sides have to be the same version of iv.** So there is no format to keep stable, no list of what the other side can do, and a new
`Request` works over SSH as soon as it has a side. The price is that each version has to be put there once.

`iv ctl`, for agents and scripts, is another protocol: JSON, for everybody, and stable. It goes to the editor, and this one goes to the
workers, so neither needs the other. Its socket is on this computer, and so are the files that a program here names: `iv ctl open notes.txt` opens
`here:/home/ada/notes.txt`. In answers, files of the other computer have its name in front, `ssh://web/srv/app/main.py`. A program can't ask for those yet, and programs on the other
computer can't reach this iv.

## Connecting

We start the program `ssh` that you have, with your keys, your `~/.ssh/config` and your jump hosts. iv never sees a password: ssh asks for it in the
terminal, before iv opens its screen. Names that start with `-` are refused, since ssh would take them for options.

On the other side runs one line of `sh`. It looks for an iv of our version in `~/.cache/iv/VERSION/iv`, in the `PATH` and in `~/.local/bin`, and
starts it with `--serve`.

**If there is none, iv asks.** Only after a `y` does anything change there, and then only the file `~/.cache/iv/VERSION/iv`. If both computers have the
same system, we send the program that is running here. Otherwise this computer downloads the right one from our releases, compares its checksum, and sends it.
So the other computer needs neither the internet nor `curl`.

## A slow line

- **Keys never wait.** The text, undo and the colours are here. With half a second in each direction, a letter is on the screen as fast as in a file on this computer.
- **What asks the other computer takes one way there and back:** opening, saving, the list in the picker, names from a language server.
- **Edits only travel if a language server there follows the text.** Otherwise the text goes there when you save it, as a whole.
- **`:wq` waits until the file is saved.** If the connection breaks before that, iv stays open, with your text.

## When the connection breaks

ssh asks every five seconds whether the other side is still there, so we know after 15 to 20 seconds at the latest. Then:

1. Everything that waits for an answer gets one: the picker says that it can't search, and a save says that it has failed.
2. The status line says `[no connection]`. You go on typing. Colours, undo and everything else that is here still work.
3. iv connects again after 1, 2, 5, 10 and then every 30 seconds. ssh can't ask for a password then, so that needs a key or an agent. If the other computer
   says no, iv stops trying, because some computers shut out who fails too often.
4. Back again, iv asks for a hash of each open file. So it knows whether the last save has worked, and whether somebody else has changed the file in the meantime.

**A save never waits for the connection.** Saving an hour later, without a word, could overwrite what somebody else has done. So it fails at once, and you
decide.

**No text gets lost.** The recovery files are on this computer, under a name such as `ssh://web/srv/app/main.py`. After a crash, or `:qa!` without a
connection, the next `iv ssh://..` offers the text. Programs in a `:terminal` and language servers over there end with the connection. Use
`tmux` in the terminal for what has to go on.

`iv --serve` ends when ssh does, or if it hears nothing for ten minutes. An iv that is still there says something every minute.

## Whom you trust

The other computer gets what you open and edit there, and nothing else: not your settings, nor your files. Replies that have nothing to do with it,
such as news about your plugins or a new path on this computer for a file, are ignored (`may_come_from_there`).

Still, only work on computers that you trust. What you see comes from there. Like everywhere, `.iv.lua` of a project runs only after `:trust`,
but then it runs here, with your rights. iv remembers this for the folder together with its computer.

## Limits

- Only in the terminal. `iv --window` and `iv --headless` say that they can't do it yet.
- The other computer needs Linux or macOS, and `sh`. This one needs the program `ssh`. Nobody has tried it from Windows.
- `file:12` doesn't go to a line. `iv +12 ssh://web/srv/app/main.py` does.
- Each save sends the whole text, compressed.
- iv looks for news from ssh every 2 milliseconds while something is going on, and every 20 to 100 if not, because Blood can't wait for a program and a channel
  at the same time.
- Programs of old versions stay in `~/.cache/iv`. Delete them whenever you like.
- Who builds iv needs the same commit on both sides. The number of the version doesn't change between two releases.

## Later

- **The window.** It needs a place for the questions of ssh.
- **The browser.** iv in WebAssembly has no workers of its own for files. The same messages can go through a WebSocket.
- **Several clients on one text.** Then the edits need one order, so one side has to decide. That is a part of the editor, and comes on top of this, when somebody needs it.
- **Only the edits when saving.** Both sides know the last text.

## How it is tested

`tests/whole/remote.py` runs iv in a terminal against "another computer", which is a folder with its own home (`tools/other_computer.py`). The line
between them can be slow, break, or go silent (`tools/slow_line.py`). Most tests have a small `ssh` that only starts the shell, so they run
everywhere. One uses the real `ssh` and `sshd`, if they are installed.
