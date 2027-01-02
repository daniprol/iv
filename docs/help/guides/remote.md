<!-- search: ssh, remote, server, another computer, other machine, host, scp, sftp, netrw, oil-ssh, vscode remote, sshfs, connection, offline, slow, latency, here:, port -->
# Files on another computer

With SSH, iv works on the files of another computer as if they were on yours.

```sh
iv ssh://ada@web/srv/app/main.py
```

`ada@web` is what you would type after `ssh`, so names from your `~/.ssh/config` work too. iv uses your `ssh`, with your keys. If it asks for a password, it does so before iv opens.

| Write | What opens |
|:--|:--|
| `iv ssh://web/srv/app` | The folder `/srv/app`, to choose a file |
| `iv ssh://web/~/app/main.py` | A file in your home folder there |
| `iv ssh://web` | Your home folder there |
| `iv ssh://web:2222/srv/app` | The same with another port |
| `iv +12 ssh://web/srv/app/main.py` | A file, at line 12 |

Your keys, settings, plugins and theme are the ones you have here. The picker, `:!make`, `:terminal`, language servers and Git signs work on the other computer. The status line says which one that is: `web:src/main.py`.

## The first time

iv has to be on the other computer too, in the same version. If it isn't, iv asks whether it may put it there. It only adds one file, `~/.cache/iv/VERSION/iv`, and needs no rights of an administrator.

The other computer needs Linux or macOS.

## When the line is slow or breaks

Typing never waits for the other computer, because your text is on this one. Opening a file, saving and searching take as long as the line needs.

If the connection breaks, the status line says `[no connection]`, and you can go on typing. iv connects again by itself if ssh needs no password for that. Until then, saving fails and says so. iv doesn't save later without you, because somebody else may have changed the file by then. Press `:w` again when the connection is back.

A lost text comes back as [after a crash](files.md#if-iv-or-the-computer-crashes): open the same address again, and use `:recover`.

## Files of this computer

Put `here:` in front of a name:

- `:w here:~/main.py` saves a copy on this computer, also without a connection.
- `:e here:~/notes.txt` opens a file of this computer.

## Good to know

- One iv works on one computer. For another one, open another iv.
- This works in the terminal, and not yet in [a window of its own](window.md).
- Programs in `:terminal` end when the connection does. Start `tmux` there for what has to go on.
- `.iv.lua` of a project runs on your computer after `:trust`. Only trust projects of people you know.
