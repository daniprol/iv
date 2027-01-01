<!-- search: missing, unsupported, not implemented, todo, roadmap, differences -->
# Not in iv, or not yet

What people from Vim and Neovim look for, and what to use instead. The plan for what is coming is in [plan.md](../../plan.md).

## Not yet

| Name | What to do until then |
|---|---|
| Tab pages | Use [windows](windows.md), or [find an open file](picker.md) with `:pick buffers`. |
| Terminal in iv | Press `Ctrl-Z` to go to your shell, and type `fg` to come back. |
| Replacing with :s | Search with `/`, change the match with `cgn`, and press `.` for each one after it. See [Searching](search.md). |
| Sessions | `:pick recent` goes back to a [project or a file](projects.md) that you had open. |
| Spell checking | Nothing yet. |
| Plugins of Neovim | They need the functions of `vim`, which iv doesn't have. See how to [add one for iv](plugins.md), and how to [write one](lua-plugin.md). |
| File tree at the side | `:folder` shows one [folder](folders.md) at a time, and `:pick files` finds files in all of them. |

## Never

| Name | Why, and what to use |
|---|---|
| Vimscript | One language is enough. Settings and plugins are written in Lua: see [Your settings](settings.md). |
| Modelines | A file that you open should not change your editor. Use the settings of a project, `.iv.lua`, which iv only reads if you trust them. |
| Swap files | iv saves what you have typed in its own folder and never next to your file. After a crash, `:recover` brings it back. |
| Plugins in Python or Ruby | Each would need its own program. Use Lua, or [Blood](blood-plugins.md) if it has to be very fast. |
| Vi compatible mode | iv behaves like Neovim from the start. |
