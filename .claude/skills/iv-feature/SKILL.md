---
name: iv-feature
description: Add a command, option, keymap, event, Lua function, worker or whole feature to iv, with everything that belongs to it.
---

# Adding something to iv

Use the skill `iv-code` for the code itself. This is the list of parts, so that none is forgotten.

## A command

1. A function that gets `mut editor: iv.Editor` and changes it. No screen, no files.
2. One entry in the list of commands of its folder: name, description for the help, arguments, function. The first sentence of a description is enough on its own.
3. A key, if it deserves one, in the default keymaps. Look first whether Neovim uses that key.
4. A test that runs the command by its name.

Lua, the command line and keymaps find commands by name, so there is nothing to do for them.

## An option

1. A field with a default value, and one entry in the list of options: name, description, what is allowed.
2. The name from Neovim, if Neovim has the same option.
3. A test that sets it from Lua, also with a wrong value.

## Something slow

1. A variant of `iv.Request` and one of `iv.Reply`, each with a comment.
2. The work in `workers/`, which can be stopped and has a time limit if it talks to anything outside.
3. What the editor does with the reply. The user may have typed in the meantime, or closed the buffer: compare the revision, and test both.
4. What the user sees if it fails.

## A function for Lua

1. An ordinary Blood function in `script/api/`, with ordinary types. Only `script/lua/` knows luna.
2. If it takes time, it pauses the script. It never blocks. `script/lua/waiting_functions.blood` shows how.
3. `add` in `script/lua/` registers it with its name, arguments and description, and a Lua script in `script/tests/` tests it. A test fails
   if one of these is missing.

## An event for plugins

1. A case in `iv.Event`, with a comment, and `editor.events.push(..)` where it happens.
2. The same event for `iv.on` in Lua: `event_for_scripts` in `iv/scripts.blood`.
3. Who needs it? Name two plugins, or wait.

## A whole feature

1. A folder of its own in `iv/`, with one struct for its state. One field in `Editor`, one line in `iv/commands.blood`.
2. Could it be a plugin? If it can, build it as one. That shows whether our API is good enough.
3. A page in `docs/help/`, written for users. The format is in `docs/help-design.md`, under "Writing a page".
