<!-- search: upgrade, version, self-update, remove, delete, curl, download, homebrew, brew, apt, package, path, command not found, linux, mac, macos, setup, binary -->
# Installing, updating, uninstalling

One line in a terminal installs iv. It asks before it changes anything.

```sh
curl -fsSL https://github.com/daniprol/iv/releases/latest/download/install.sh | sh
```

| Later you type | iv |
|:--|:--|
| `iv update` | Gets the newest version, after asking. The line above does the same |
| `iv uninstall` | Deletes the program, after asking. Your settings stay |
| `iv new-plugin NAME` | Makes a small [plugin](lua-plugin.md) to start from, in Lua. With `--blood`, in Blood |
| `iv build` | Makes an iv that has the [plugins in Blood](blood-plugins.md) from your settings |

Those that ask take `--yes`, for scripts that can't answer. To edit a file that is called like one of these, write `iv ./update`.

## What you need

- A Mac with Apple silicon and macOS 15 or later, or Linux on x86-64 or arm64, old or new.
- You don't need Blood, or the rights of an administrator.

You also get [iv in a window](window.md):

- **On a Mac,** as an app in the folder `Applications` of your home folder.
- **On Linux,** if the computer has a desktop such as GNOME or KDE. iv is then among your apps, and under "Open with" in the file manager. A server only gets iv for the terminal. If the installer guesses wrong, add `--window` or `--no-window`. Updates keep your choice.

## Where things are

| Place | What it is | `iv uninstall` |
|:--|:--|:--|
| `~/.local/bin/iv` | The program | deletes it |
| `~/.local/bin/iv-window`, `~/Applications/iv.app` | iv in a window, on a Mac | deletes them |
| `~/.local/bin/iv-window`, `~/.local/share/applications/iv.desktop`, `~/.local/share/icons/hicolor/scalable/apps/iv.svg` | iv in a window, on Linux | deletes them |
| `~/.local/share/iv/installed-files` | The list of files that the installer has brought | deletes it |
| `~/.local/share/iv/build` | What `iv build` needs, about 150 MB | deletes it |
| `~/.local/share/iv/plugins` | Your plugins | leaves it |
| `~/.config/iv` | Your settings | leaves it |
| `~/.local/state/iv` | Texts that you hadn't saved when iv crashed, and the steps of undo | leaves it |

If your shell doesn't look in `~/.local/bin`, the installer offers to add a line to the settings of zsh, bash or fish. This line stays too, because other programs may use the same folder.

## Installing without questions, or somewhere else

Options go after `sh -s --`:

```sh
curl -fsSL https://github.com/daniprol/iv/releases/latest/download/install.sh | sh -s -- --yes --folder ~/programs
```

`iv update` remembers the folder.

## If something goes wrong

- **"You only get iv for the terminal"** on Linux. The window needs glibc 2.34 or later, so Ubuntu 22.04, Debian 12, Fedora 35 or anything newer, and a few libraries that every desktop has. The installer shows what is missing.
- **A new version doesn't start on your computer.** The installer tries it before it replaces the old one, so you still have that.
- **There is another iv in the same folder,** for example one that you have built yourself. The installer leaves it alone and stops. Move it away, or choose another folder.
- **`iv update` says that iv didn't come from the installer.** Then something else has installed it, such as a package manager. Use that to update it.
