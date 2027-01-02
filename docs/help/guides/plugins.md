<!-- search: install, package manager, lazy, lazy.nvim, :Lazy, packer, PackerSync, vim-plug, vim.pack, mason, add plugin, get, download, github, lock file, lockfile, event, ft, cmd, startup, extensions, addons, dependencies -->
# Adding plugins

Name a plugin in your settings, and iv gets it and keeps it at the same version.

```lua
iv.pack.add("ada/surround")
```

Type `:settings`, add such a line, and then `:w` and `:reload`. iv gets the plugin with the program `git`, and runs your settings again when it's there. Until then you can go on working.

There are not many plugins for iv yet, because those of Neovim don't work here. [Writing one](lua-plugin.md) is not hard: `iv new-plugin words` in a terminal makes one to start from.

## Where a plugin comes from

| You write | It is |
|---|---|
| `"ada/surround"` | A repository on GitHub |
| `"https://codeberg.org/ada/surround"`, `"git@example.com:ada/surround.git"` | Any other repository of Git |
| `"~/code/surround"` | A folder of yours. iv uses it as it is, so this is good for writing a plugin |

A plugin can do everything that you can, also read your files. Only add those that you trust.

## Loading a plugin when you need it

A plugin takes time when iv starts. With `keys`, `commands` or `filetypes`, iv loads it when you use one of these for the first time:

```lua
iv.pack.add("ada/surround", { keys = { "ys", "cs", "ds", "S" } })
iv.pack.add("ada/table", { commands = { "table" }, filetypes = { "markdown" } })
```

- **Keys** count in Normal and Visual mode. iv loads the plugin, and then the key does what the plugin says. What you type meanwhile isn't lost.
- **Commands** are the names that you type after the colon.
- **File types** are those that `:filetype` shows, such as `go` or `python`.
- `require` loads a plugin too, if one of its modules is asked for.

Fifty plugins that wait make iv start one millisecond later, or less.

## Plugins written in Blood

Some plugins are written in Blood, because they have to be fast. You add them in the same way. iv then says that it needs one more step: leave iv, and type this in the terminal.

```sh
iv build
```

It makes an iv that has the plugin inside, and takes a minute or two. [More about that](blood-plugins.md#building-iv-with-your-plugins).

## Seeing and updating your plugins

| Command | What it does |
|---|---|
| `:plugins` | Shows your plugins, whether they are loaded, and what went wrong with them. `Enter` on a name opens its page |
| `:pluginupdate` | Looks for newer versions. `:plugins` then shows what is new in each |
| `:pluginupdate!` | Takes the newer versions |
| `:pluginclean` | Finds plugins that aren't in your settings any more |
| `:pluginclean!` | Deletes those that `:pluginclean` has found |

`F1` also searches what your plugins say about themselves.

With a name, such as `:pluginupdate! surround`, an update is only for that plugin. iv never updates a plugin on its own.

To go back, take an older `plugins.lock` and restart iv. If your settings are in Git, `git checkout plugins.lock` does that.

To remove a plugin, delete its line in your settings, and then `:reload`. What is left of it takes some space on your disk until `:pluginclean!`.

## Options for a plugin

What stands in `options` goes to the plugin. Its own page says what it understands.

```lua
iv.pack.add("ada/surround", { options = { spaces = false } })
```

Your own keymaps win over those of a plugin, if they come after it in your settings.

## The same versions everywhere

iv writes down the commit of each plugin in `~/.config/iv/plugins.lock`. Keep this file together with your settings. On another computer, iv gets exactly the same plugins. If you go back to an older lock file, iv goes back to the older plugins at the next start.

Without a version, you get the newest commit that there is when you add the plugin. You can also choose a branch, a tag or a whole commit:

```lua
iv.pack.add("ada/surround", { version = "v1.2" })
```

The plugins themselves are in `~/.local/share/iv/plugins`. Don't change files there: iv would stop updating that plugin, so that your changes aren't lost. Copy the folder and add your copy.

See also: [Writing a Lua plugin](lua-plugin.md), [Your settings](settings.md)
