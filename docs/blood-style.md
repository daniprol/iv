# How we write Blood

For people and agents. iv should be a place to learn Blood, so the reader comes first: somebody who knows Python or JavaScript, and neither
Blood nor Rust.

Blood has its own [style guide](https://github.com/anomalyco/blood/blob/v0.0.30/docs/guide/style.md) and
[rules for names](https://github.com/anomalyco/blood/blob/v0.0.30/docs/guide/naming.md), and we follow them. `blood lint` checks many of them. This page has
what we add, and what we ran into. Run `blood guide` in a terminal for the language itself.

## The reader comes first

- **One file, one subject.** Its first lines say what it's for, in words that a newcomer knows. Most files stay under 300 lines.
- **From top to bottom:** the type, then how to make one, then what others use, then the helpers.
- **Small functions with a name for what they do.** If you want to write a comment above three lines, they may want to be a function.
- **The plain way first.** A loop that everyone can read beats a clever line. Something faster or cleverer needs a benchmark, and a comment
  with the number.
- **No layers for later.** Write a generic type, a trait or a service when there is a second use for it, and not before.
- **Comments say why,** or what you can't see: a rule, a unit, a surprise. They don't repeat the code. Explain a Blood feature at the first place in a file where
  it does something that a newcomer wouldn't expect.

```blood
/// The position where line `line` starts. The first line is 0.
pub fn Text.line_start(text: Text, line: u64) -> u64 {
    if line == 0 { return 0 }
    let left = line
    let position: u64 = 0
    for piece in text.pieces {
        if left <= piece.newlines { return position + after_newline(piece.text, left) }
        left -= piece.newlines
        position += piece.text.len()
    }
    position
}
```

## Names

- **Whole words:** `position`, not `pos`. `buffer`, not `buf`. `index` or `i`, both fine.
- **One word for one thing,** everywhere, also in Lua and in the docs:

| We say | For | Not |
|:--|:--|:--|
| position | bytes from the start of the text | offset, pos, point |
| line, column | counted from 0 in code | row (that's a row on the screen) |
| row | one line of the screen | |
| change, edit | one replaced range; changes that happen together | transaction, delta, patch |
| selection, cursor | anchor and head; a selection with both in one place | range, caret |
| mark | a position that moves with the text | anchor, extmark |
| buffer, window | an open text; a view of one | document, pane |
| request, reply | what the editor asks of the workers; what comes back | message, event |
| command | something with a name that keys, `:` and Lua can run | action |
| event | something that happened, which plugins can react to | hook |

- **What others call is a method,** `editor.open(path)`. Helpers are plain functions, `move_other_windows(mut editor, ..)`, because Blood hides
  a `priv fn Editor.move_other_windows` even from the other files of its package. In a file that is the only user, both are fine.
- **The package is the first word of a name.** `edit.Text`, not `edit.EditText`.
- **A package must not have the name of a variable** that you would like to use. A parameter `editor` hides a package `editor`.
- Functions that change something are verbs (`insert`, `release`), questions read like questions (`is_empty`, `contains`), and values are nouns
  (`line_start`).

## Types

- **Make wrong states impossible.** An enum with three cases is better than two `bool`s of which one combination makes no sense.
- **`Option`, not a magic number.** No `0`, `-1` or `""` for "nothing".
- **Name every case in a `match`** on our own enums, without `_ =>`. Then the compiler shows all the places when somebody adds a case.
- **Ordinary values.** Avoid `linear` types and `Shared` in state that lives long. They have to be released by hand, and so does everything that
  contains them. They are fine inside one function or one worker.
- **Mark everything `pub` or `priv`.** Without either, Blood makes it public for now.

## Errors

- What can go wrong in normal life is in the signature: `fails { edit.Error }`. Handle it where you know what to do, and use `?` elsewhere.
- **Nothing goes wrong in silence.** Name the failure that you expect in a `catch`. If you ignore one on purpose, say why.
- A message for users says what happened and what they can do: `Can't save notes.txt: the disk is full.`
- Indexing and arithmetic stop the whole program if they go wrong. Check numbers from users, files, Lua and servers before you use them, and mind
  subtraction: `a - b` with `b > a` is such a stop, since our numbers have no sign.

## Packages and effects

- `edit`, `vim`, `iv`, `view` and `script` have `caps: []`. If you need a file or the clock there, add a `Request`.
- **Every manifest has `caps`.** If it's missing, everything is allowed.
- Functions get what they need as parameters. `needs` is for real services, and for `iv.Plugins`.
- C code only in `parser` and `desktop`. No `std.Unsafe` anywhere.

## Tests

- In `text_tests.blood`, next to `text.blood`. The title is a sentence that is true: `test "undo brings the deleted text back"`.
- One test, one fact. Prefer a table of small cases to one long story.
- No sleeping, no real network, no real home folder. Blood has a file system in memory (`std.sys.MemFs`) and a clock that you turn yourself.
- Found a bug? First a test that fails, then the fix.

## What surprised us

All of these are from Blood 0.0.30.

| You want to | You see | Do this |
|:--|:--|:--|
| Lend something to a closure and change it there, `thing.edit { mut e => .. }` | Sometimes `check` is fine and `build` says `UseUninit` | Pass it as a `mut` parameter to a function. And run `blood build`, not only `blood check` |
| Have a value inside another one for the time of a call | You can't store a borrowed value | `std.mem.swap` it in, and swap it back after. `script` lends the editor to Lua like that |
| Give `tui.run` a state that contains stored functions, such as the Lua machine | `type_argument … a closure` | Keep the machine out of the state |
| Empty a list that you have as `mut` | `linear_copy` | `for x in move std.mem.take(mut list)` |
| Send on a channel without waiting | `send` waits if it's full | `try_send`. Both answer a `Result`, so `??` and `catch` don't work on it; use `match` or `let _ =` |
| Return from inside a `fork` | `jump_out_of_defer` | Move the loop into a function of its own |
| Change a text while a task reads it | `live_view` | Workers have their own text |
| Use traits for plugins | No `dyn`, and no `needs` on trait methods | A `service`, and a `layer` for each plugin |
| Keep state in a layer | A `let` in a layer needs a type | `let uses: std.sync.Mutex<u64> = std.sync.Mutex.new(0u64)` |
| Run tasks in the background | `Tasks.Live` is unknown | `std.tasks.PoolTasks`, until we move to a newer Blood |
| Read bytes of a `str` | No `.as_bytes()` | Pass it to a parameter of type `[u8]`, or use `text.byte(i)` |
| Call a `priv fn Editor.help` from another file of the same package | `no method .help` | A plain function: `priv fn help(mut editor: Editor)` |
| Give a part of a text to a function that stores a clone of it, `Key.new(text[a..b])` | `view_escapes` | Let it take `move name: str`, and write `.clone()` at the call |
| Keep the answer of a stored function: `.Some(read(options))` | `moved_read_param`: Blood thinks that it borrows | `.Some(read(options).clone())` |
| Move a value in and out with `std.mem.swap` while it holds stored functions | `type_argument … a closure` | Keep the functions out of it. That's why `iv.commands()` is a function and not a field of `Editor` |
| Take a value out with `std.mem.take` while it holds stored functions | `linear_copy`, or no `Default` | `std.mem.replace(mut thing, Thing {})`, or keep what makes the function instead of it, such as the keys of a command |
| Name a package like a variable that many files have, such as `pattern` | `pattern.next(..)` is about the package | Another name: `patterns` |
| Use a `linear struct` of ours in a `fork` | `worker_violation` | Give the `fork` the channels themselves |
| Compare with constants in a `match` | `unsupported_pattern`, if the constant comes from another one | A list and a loop, or `if` |
| Take a pair apart in a closure, `{ (a, b) => .. }` | `syntax_error` | `{ pair => pair.0 }` |
| Take fields out of a struct with `let edit.Buffer { id, .. } = buffer` | `privacy_violation`, if any other field is `priv` | `buffer.id` |
| Use `.map` on an `Option` | `convention_mismatch` | `{ move value => .. }`, since it gives the value away |
| Start a block string with its text on the line of the `"""` | The first character got lost | Start the text on the next line, and test what comes out |
| Ask with `std.sys.Fs.stat` whether a file can be run | Nothing fails, but it tells about a link and not about its file | `stat(std.sys.Fs.resolve(path)?)` |
| Search in an `if`: `if list.find { x => .. } is .Some(y)` | `syntax_error` | Parentheses: `list.find({ x => .. })` |
| Save a file that may not exist yet | `std.sys.Fs.write` makes it readable only for its owner | `write_durable` for a new file, `write` for an old one |
| Put several items in a list and then `.push` or `.contains` | `no method .push on [T; 2]`: `[a, b]` alone is an array with a fixed size | `let parts: Vec<Part> = [a, b]` |
| Give a part of a text to a function that came as a parameter, `measure(line[a..b])` | `view_escapes` | `.clone()` it into a variable first |
| Keep a closure in a variable | `unsupported closure` if it uses something from around it | Pass it straight to the call, or write a function |
| Write `.Some(x)` in one branch of an `if` and `.None` in the other | `no expected type` | Give the variable a type: `let end: Option<f64> = if ..` |
| Start a `fork` for each thing that comes in | `linear_not_consumed` | Keep the tasks in a `Vec.new_linear<std.tasks.Task<..>>()`, and join them at the end. `workers/workers.blood` does |
| Move a value into a `fork` | `view_escapes`: a `fork` only borrows | Put it in a channel, and let the fork take it out |
| Call a closure that you have as a parameter, after a `fork` in a loop used it | `check` is fine and `build` says `UseUninit` | Use it only inside forks |
| Let one program use the package of another one | `service_wiring`: only a program root may provide `std.sys.Host` | What both need is a package of its own, such as `main_loop` |
| Change a field and lend the same value to a closure, `f(mut screen.scroll, { .. screen.window .. })` | `call_aliases` | Copy the field out, and put it back after |
| Hear of a new size of a `ui.Window` | There is no event: `poll_window` has used the size already | Compare `scene.vp()` before and after. `window/wait.blood` does |
| Call a method `copy` | `not_built_yet: ownership` | Say what it does: `send_copied` |
| Add to a `str` with `text += more` | `invalid_operator`: `str` has no `+` | `text.push(more)`, or `"$text$more"` |
| Cut a `str` inside a character, `text[0..n]` | The program stops there | Look for the boundary first, or work with `[u8]` |
| Take one item out of a list with `list.remove(i)` | It fails with `NotFound`, so the caller has to deal with that | `find` it, and then `retain` the others |
| Go through what a function answers, `for key in vim.keys(..)`, and keep the items | `moved_read_param` | `for key in move vim.keys(..)` |
| Read a variable such as HOME in a `fork` | `worker_violation`: the C function behind it isn't safe there | Read it before the `fork`, as `workers.folders()` does |
| Change something inside an `Option` | There is no `is .Some(mut x)` | A struct with its own "nothing", such as `Picker.is_open`. Or `.clone()` it, change it, and put it back |
| Start a child of a `ui` view left of its parent, with negative padding | Nothing happens: `ui` takes 0 instead | A `col` with `align: .End, justify: .End` that ends where the child ends. `window/image.blood` does |
| Ask `pixel_size()` of a `ui` window how many pixels it has | 0, because that is only for windows that nobody sees | `window_display()`, which has the `scale` |
| Align the children of a `ui` `stack` | `align` does nothing there, only in a `row` and a `col` | A `col` around the child |
| Call a C function that only one system has after `if std.os.windows() { return }` | The linker on other systems misses it | Ask `std.os.target()` in the very `if` or `match` around the call. Then Blood leaves it out elsewhere |
| Use `std.path` for a path on Windows | It only knows `/`, on every system | `iv/paths.blood` |
| Start a `.cmd` file on Windows | Blood refuses, since `cmd.exe` reads arguments in its own way | `command_for` in `workers/programs.blood` |
| Write to a program on Windows with `write_some` | It waits until the program reads | `write_some` in `workers/programs.blood`, which gives up when it should |
| Wait for files and for a channel at the same time | `select` only knows channels | `std.sync.IoSlot` waits for both. `workers/terminals/terminals.blood` does |
| Call a function with names, `draw(width: 3)` | `extra_struct_field` | A struct with defaults as the last parameter: `draw(Size { width: 3 })` |
| Use a `fails` result in a `catch` with one last arm for the rest | `name: Type =>` is a `syntax_error` | A name alone: `other => ..` |
| Give `ui.PaintText` a rectangle that is higher than the text | The text is in its middle only if there isn't room for two lines. Otherwise it is at the top | A rectangle as high as `font_metrics(..).line_h()`. `window/prose.blood` does |
| Give something that `paint_rect` draws a shadow | `ui.PaintRect` has none | A `stack_at` of the same size behind it, with `shadow_blur` in its style. `window/draw.blood` does |
| Answer `.None`, `.Lines` or a stored function from an `if` or `match` | Blood doesn't know the type | Say it: `let place: Option<u64> = if ..` |
| Match a range, `'a'..'z'` | There are no such patterns | Compare in an `if`, or list the cases |
| Show a value when an `assert` fails | `assert` takes no message | `assert (if is_right { "" } else { details }) == ""`, because both sides of `==` are shown |
| Write a constant list with the wrong length, `[str; 3]` for four | `check` says so at once, but `test` may never end | Run `blood check` first |
| Link the folder of a package into the workspace | `a package path is a real directory` | Copy it, as `iv build` does |
| Keep a closure that uses a variable around it, `let short = { path => .. base .. }` | `unsupported closure` | Write it where you call it, or a `priv fn` with one more parameter |
| Put a range into a struct or a signature, `std.Range<u64>` | The type is refused | A small struct of your own, such as `NewLines { first, end }` |
| End a program that has left a copy of itself behind, such as `xclip`, with `IoChild.abort` | That ends the copy too, since both are in one process group | `IoChild.detach` once it has succeeded |
| Go through a range with `.all { .. }` | Ranges don't have it | A `for` loop |
| Write `if words.any { .. } { .. }` | Blood takes the second block for the one of `any` | Parentheses: `if words.any({ word => .. }) { .. }` |
| Write two `push_linear(fork { .. })` into one loop | `check` is happy, `test` and `build` say `unsupported ownership` | One `fork` that looks itself what to do. `workers/workers.blood` does |
| Move a `linear` value into a `fork` | `worker_violation`, because a `fork` only borrows | Send it through a `Channel`, which hands it over. `app/remote.blood` does |
| Give new values to two variables at once, `(first, last) = lines_of(..)` | `invalid_place`: only `let` takes a pair apart | A small struct, or two assignments |
| Put channels into a `linear struct` of ours and use them in a `fork` | Blood wants the whole struct to be `Shareable` | A variable for each channel |
| Look up a name that a `match` arm with a guard finds out, `.Some(x) if changes(mut state) =>` | Guards have to be pure | An `if` inside the arm |
| Write a function inside a function, `let words = fn(name: str) -> str { .. }` | `unsupported word in this position` | A `priv fn` next to it |
| Cut a text into letters with `split("")` | It stays in one piece | Go through its bytes, or write the spaces yourself |
| Call a `priv fn Page.draw` from another file of the same package | It is private to its file, as if it belonged to the type | A function without the dot: `priv fn draw_page(page)` |
| Take a value with stored functions, such as the Lua machine, out of an `Option` | `type_argument … a closure`, for `take` and for `std.mem.replace` | A list with one item and `try_pop`. `script/again.blood` does |

Found another one? Add a line at the end of the table.
