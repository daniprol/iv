<!-- search: formatter, prettier, black, BufWritePre, vim.api, vim.notify, notify, notification, nvim_buf_get_lines, nvim_buf_set_text, nvim_create_user_command, nvim_create_autocmd, plugin, script, extend, extension, coroutine, async, job, system, operator, operatorfunc, getchar, extmark, addon, api, nvim, write, own -->
# Writing a Lua plugin

Teach iv something new, in a file of Lua.

```lua
-- ~/.config/iv/lua/sort.lua
iv.keymap.set("v", "<leader>s", function()
  local buffer, range = iv.api.buffer(), iv.motion()[1]
  local first, last = buffer:line_at(range[1]), buffer:line_at(range[2] - 1)
  local lines = buffer:lines(first, last)
  table.sort(lines)
  buffer:replace(buffer:line_start(first), buffer:line_end(last), table.concat(lines, "\n"))
end, { desc = "Sort the selected lines" })
```

Write `require("sort")` in your `init.lua`, and `<Space>s` sorts what you have selected. One `u` undoes it.

Four plugins to read and to use: [comment](../../lua/plugins/comment.lua), [surround](../../lua/plugins/surround.lua), [autopairs](../../lua/plugins/autopairs.lua) and [commits](../../lua/plugins/commits.lua).

## The text

`iv.api.buffer()` is the text in the active window, and `iv.api.window()` is the window.

```lua
local buffer, window = iv.api.buffer(), iv.api.window()
buffer:replace(0, 0, "first line\n")
print(buffer:line(1), buffer:line_count(), buffer:path())
window:set_cursor(buffer:line_start(2))
```

- **A position** is the number of bytes before it. So the start of the text is 0, and `buffer:text(from, to)` is what stands between two positions.
- **Lines** count from 1, as on the screen.
- **To change several places,** use `buffer:change({ { from, to, text }, .. })`. All positions are those before the change, so you don't have to count what has moved.
- **A position that should move along** when something before it changes is a mark: `buffer:set_mark("a", position)`.

## Waiting

Some functions take time. Your script waits for them, and iv doesn't: you can go on typing. There are no callbacks.

```lua
iv.command("branch", function()
  local result, problem = iv.run({ "git", "branch", "--show-current" })
  print(result and result.output or problem)
end, { desc = "Shows the branch of git." })
```

| Function | Waits for |
|:--|:--|
| `iv.run({ program, argument, .. })` | The end of a program. Its result has `code`, `output` and `error_output` |
| `iv.fs.read(path)`, `iv.fs.write(path, text)` | A file |
| `iv.key()` | The next key |
| `iv.picker.choose(title, items)` | What somebody chooses from a [list](own-picker.md) |
| `iv.motion()` | A motion such as `w` or `ip`, as `d` does |

For a program that writes much or runs long, `iv.run({ .. }, { on_lines = function(lines) .. end })` gives you its lines while it runs.

When something goes wrong, `iv.run` and `iv.fs` answer `nil` and the reason.

The text may have changed while you waited. Ask for positions after that, and not before.

## Changing a text before it is saved

`:w` waits for functions of the event `before_save`, also if they wait themselves. So a program can format the text:

```lua
iv.on("before_save", function(event)
  if not event.path:match("%.py$") then return end
  local buffer, window = event.buffer, iv.api.window()
  local result = iv.run({ "black", "--quiet", "-" }, { input = buffer:text() })
  if not result or result.code ~= 0 then return end
  local line = buffer:line_at(window:cursor())
  buffer:replace(0, buffer:length(), result.output)
  window:set_cursor(buffer:line_start(math.min(line, buffer:line_count())))
end)
```

The last lines bring the cursor back, because all of the text is new. After five seconds, iv saves the text as it is then. So a program that hangs can't keep you from saving.

## Telling that something has ended

`iv.notify` shows a text in the last line. If you look at another program at that moment, your system shows it too:

```lua
iv.command("tests", function()
  local result = iv.run({ "make", "test" })
  local text = result and result.code == 0 and "The tests pass." or "A test fails."
  iv.notify(text, { title = "make test", on_click = function() iv.cmd("e test.log") end })
end, { desc = "Runs the tests." })
```

`on_click` runs when somebody clicks on the notification. In a terminal there are no clicks, and a terminal that can't show notifications rings its bell.

## A key that takes a motion

`iv.motion()` answers a table with the start and the end for each cursor. In visual mode it answers at once what is selected, so one function does for both:

```lua
local function shout()
  local changes = {}
  for _, range in ipairs(iv.motion() or {}) do
    changes[#changes + 1] = { range[1], range[2], iv.api.buffer():text(range[1], range[2]):upper() }
  end
  iv.api.buffer():change(changes)
end
iv.keymap.set({ "n", "v" }, "<leader>u", shout, { desc = "Upper case" })
```

After Escape it answers `nil`.

## Giving it to others

`iv new-plugin shout` in a terminal makes a folder with a small plugin that works. Put the folder in a repository of Git, and everybody can [add it](plugins.md) with one line. It has this shape:

```text
shout/
  init.lua              runs when iv loads the plugin
  lua/shout/words.lua   a module, for require("shout.words")
  README.md             what it does and how to use it
  docs/                 more pages in Markdown, if one isn't enough
```

`init.lua` gets the options of the user, which are always a table:

```lua
local options = ...
iv.command("shout", function() print(options.text or "HEY") end, { desc = "Shouts." })
```

While you write it, add your own folder: `iv.pack.add("~/code/shout")`. It starts again each time you save one of its files. After a mistake, the old one goes on until you repair it.

Name your modules after the plugin, because all plugins share one list of names. If your plugin needs another one, it can call `iv.pack.add` itself.

## Its pages in the help

People find your `README.md` and the pages in `docs` with `F1`, next to those of iv. Each result says which plugin it comes from, and `:plugins` has a link to the first page. You don't have to do anything for that.

So write them as you would for GitHub, and a few things make them easier to find:

- **The first sentence** below each heading shows in the list of results. Let it say what the part is for.
- **Headings** are what people look for, such as `Change the colour`.
- **Other words** that people may type can stand in the first line of the file, where nobody sees them: `<!-- search: loud, capitals, shouting -->`

Pictures show only their description. iv reads the pages again each time when you open the help.

## What you can count on

- **One function is one step of undo.**
- **An endless loop ends.** iv stops a script that runs for too long, and says where it was.
- **A mistake** stops only the function where it is. iv shows the file and the line, and `:messages` shows it again.
- It is Lua 5.1. `iv.run` and `iv.fs` take the place of `os` and `io`, because those would make you wait.

See also: [Adding plugins](plugins.md), [Your settings](settings.md)
