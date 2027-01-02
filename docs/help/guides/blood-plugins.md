<!-- search: plugin, extension, native plugin, blood, layer, service, on_key, on_event, event, autocmd, hook, compile, iv build, iv new-plugin, template, fast plugin, api, rust -->
# Writing a plugin in Blood

A plugin in Blood can do everything that iv does itself, and as fast. Use it for work on every key or on large texts, and Lua for everything else.

You don't need to know Blood to start. This makes a small plugin that works, in the folder `words`:

```sh
iv new-plugin words --blood
```

It prints the three steps to try it: add the folder to your [settings](plugins.md), type `iv build`, and start iv.

## Building iv with your plugins

A program in Blood can't load code while it runs. So `iv build` makes a new iv that has your plugins inside:

1. It looks in your settings for plugins in Blood, and gets those that are missing.
2. It shows what each of them may touch, such as files or programs, and asks whether to go on.
3. It gets the source of your version of iv, and builds it together with the plugins. That takes a few minutes.
4. The new iv takes the place of the old one. If something goes wrong before that, you keep the old one.

It needs Git and Clang, and on Windows also the build tools of Visual Studio for C++. If Blood is missing, it offers to install it.

If you have [iv in a window](window.md), it gets the plugins too. macOS and Windows need nothing more for that. Linux needs Clang 19 or newer and some packages for developers, and `iv build` says how to install them. Without them, only iv in the terminal gets your plugins, and the window stays as it was.

Type `iv build` again after you have changed a plugin, and after `iv update`. iv tells you when a plugin is missing.

If you have built iv yourself, the new one stays in `~/.local/share/iv/build/target`.

## What is in a plugin

This one types `wow` when you press `!`, and counts how often. It has two files. The first is `package.blood`:

```blood
/// Types a word for you.
Package { name: "words", caps: [], deps: [Dep { name: "iv" }, Dep { name: "vim" }] }
```

`caps: []` means that the plugin can't touch files, programs or the network, and Blood checks that. The second file is `plugin.blood`:

```blood
namespace words

pub layer Plugin: iv.Plugins needs { iv.Plugins } {
    let uses: std.sync.Mutex<u64> = std.sync.Mutex.new(0u64)

    fn on_key(mut editor: iv.Editor, key: vim.Key) -> bool {
        if key.name != "!" || editor.vim.mode != .Normal { return iv.Plugins.on_key(mut editor, key) }
        editor.insert("wow")
        uses.with { mut count => count += 1 }
        true
    }

    fn on_event(mut editor: iv.Editor, event: iv.Event) -> () {
        match event {
            .Started => editor.add_command("words", "Shows how often words has typed something.")
            .Command { name, .. } if name == "words" => editor.message = "${uses.with { count => count }} times"
            _ => {}
        }
        iv.Plugins.on_event(mut editor, event)
    }
}
```

A plugin is a layer around the next plugin. It does its part, and then calls the same function of `iv.Plugins`, so that the others hear of it too. What it remembers is in a `Mutex`.

The layer has to be called `Plugin`, and the package needs `caps`. If there is an `init.lua` in the folder too, iv runs it as that of a [Lua plugin](lua-plugin.md). It is a good place for keymaps.

Others can add your plugin with one line, if the folder is a repository of Git.

## What you can use

| You want to | Use |
|:--|:--|
| Hear of something | The cases of `iv.Event`: a file was opened, edited, saved, hidden or closed, and more |
| Change a text before it's saved | `.Saving`. What you change when you hear of it is saved too |
| Add a command | `editor.add_command(name, description)`. Running it is an event, `.Command`. `add_command_for_lines` is for one that works on lines, as in `:3,5gitstage` |
| Read an option from the settings | `editor.plugin_option("words", "noun")`. It can be a text, a whole number or a switch |
| Suggest a key | `editor.keymaps.set_default(keymap)`. Keymaps of the user win |
| Read a text | `editor.buffers[editor.current()].text` |
| Change a text | `editor.change(buffer, edit)`. Undo and all cursors work by themselves |
| Show a message | `editor.message = "Done."` |
| Say what went wrong | `editor.show_problem("There is no such file.")` |
| Show a box | `editor.show_box(box)`, with colours in `highlights` |
| Show signs next to lines | `editor.set_signs(buffer, name, signs)`. They move along with the text |
| Show rows that aren't in the text | `editor.set_own_rows(buffer, name, rows)`. Each is above or below a line, moves along with it, and can run a command when somebody clicks |
| Compare with an older text | `editor.compare(buffer, name, old)`. `.Compared` tells the differences, after every edit |
| Run a program, read a file | `editor.start_job(work)`. The result comes as `.JobEnded`. A program can get `variables` |
| Type into a program in a terminal of iv | `editor.programs_that_take_pastes()` lists them, and `editor.paste_in_program(buffer, text)` goes there and pastes. `editor.running_programs()` lists all, each with the folder where it was started |
| Let somebody choose from a list | `editor.open_own_picker(title, source)`. [Building your own picker](own-picker.md#the-same-in-blood) shows one |
| Show a page with sections and keys | `editor.show_own_page(page, place)`. [Building your own page](own-page.md) shows one |
| Open a menu of keys | `editor.open_key_menu(menu)` |
| Do something a little later | `editor.start_timer(milliseconds)`. `.TimerEnded` comes with the same number |
| Finish something before iv ends | `editor.hold_open(name)`, and `editor.let_go(name, has_worked)` when you are done |
| Know when a file changes | `editor.watch(path)`. It comes as `.FileChanged` |

`name` is the name of your plugin, so that plugins don't get in each other's way.

Nothing in this list waits. iv goes on, and tells you later what came out. That is why iv never stops while you type, whatever a plugin does in the background.

## Read a real one

The [Git signs](git.md) are a plugin of this kind, in `plugins/git_tools`. They use nothing that your plugin can't use. Start with `plugin.blood`. Its tests show how to test a plugin without a screen and without the programs that it runs.

New to Blood? Start with [Learn Blood with iv](../inside/learn-blood.md).

See also: [Adding plugins](plugins.md), [Git signs](git.md), [Building your own picker](own-picker.md), [Building your own page](own-page.md)
