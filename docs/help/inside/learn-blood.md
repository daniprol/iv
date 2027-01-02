<!-- search: blood, learn, language, programming, rust, python, javascript, contribute, contributing, source, source code, code, build, compile, develop, development, hack, how iv works, architecture, command in blood, tutorial, ownership, mut -->
# Learn Blood with iv

Add a command to iv in half an hour, and learn Blood on the way. You need to know some Python or JavaScript, and no Blood.

Blood is the language that iv is written in. It makes one fast program, as C and Rust do, and the compiler finds many mistakes before the program runs. iv's code is written so that you can read it while you learn.

## 1. Build iv

You need Git, and macOS on Apple silicon or Linux, with Clang 16 or newer. This gets the code, Blood in the version that iv needs, and then builds iv and opens a file:

```sh
git clone https://github.com/daniprol/iv
cd iv
tools/install_blood.sh
export PATH="$HOME/.blood/bin:$PATH"
blood run app.main -- notes.txt
```

The first time takes a minute or two. Leave iv with `:q`.

## 2. Read a function

This one counts the words of a text:

```blood
priv fn count_words(text: str) -> u64 {
    let count: u64 = 0
    for line in text.lines() {
        count += line.split_whitespace().len()
    }
    count
}
```

In Python, it would be:

```python
def _count_words(text: str) -> int:
    count = 0
    for line in text.splitlines():
        count += len(line.split())
    return count
```

What looks different:

- **`fn`** is `def` or `function`, and braces say where it ends. Indentation is only for people.
- **`priv`** means that only this package can use it. `pub` is for everybody.
- **Types are checked** before the program runs. `str` is a text. `u64` is a whole number that is never below zero. `-> u64` is what the function answers.
- **`let`** makes a variable. Blood often knows the type, so you can leave it out.
- **The last line has no `return`.** The value at the end of a function is its answer. `return` is there for leaving earlier.

## 3. Write a command

Make a folder `iv/word_count`, and in it the file `word_count.blood`:

```blood
/// Counts the words of a text, with the command `:words`.
namespace iv

priv fn word_count_commands() -> Vec<Command> {
    [
        Command {
            name: "words", short: "words", run: words_command
            description: "Says how many words the text has."
        }
    ]
}

priv fn words_command(mut editor: Editor, arguments: Arguments) {
    let text = editor.buffers[editor.current()].text
    let count = count_words(text.to_str())
    editor.message = "$count words"
}

priv fn count_words(text: str) -> u64 {
    let count: u64 = 0
    for line in text.lines() {
        count += line.split_whitespace().len()
    }
    count
}
```

- **`namespace iv`** says where the file belongs. Files in one namespace see each other, so there is nothing to import.
- **`Vec<Command>`** is a list of commands, as `list[Command]` in Python. `Command { .. }` makes one. It is a **struct**: a class that has only fields here.
- **`mut editor`** says that the function changes the editor. Without `mut`, it may only look at it. So you see in the first line of each function what it can change.
- **`editor.buffers`** are the open texts, and `editor.current()` is the number of the one in this window.
- **`"$count words"`** puts the value into the text, as `f"{count} words"` does.

iv doesn't know your list yet. Open `iv/commands.blood`, find `command_groups`, and add a line below `Changing the text`:

```blood
        CommandGroup { title: "Counting", commands: word_count_commands() }
```

Build it and try it: type some text, and then `:words`. Press `F1` and look for `count words`. Your command is in the help already, because iv makes that page from the list.

## 4. Test it

A test stands next to the code, in `iv/word_count/word_count_tests.blood`:

```blood
/// Tests for `:words`.
namespace iv

test "words have spaces or line ends between them" {
    assert count_words("") == 0
    assert count_words("one two\n  three") == 3
}

test "the command shows the number" {
    let editor = Editor.new("one two\nthree")
    editor.run("words")
    assert editor.message == "3 words"
}
```

The second test runs a whole editor, without a screen and without a file. This works because the package `iv` can't touch anything outside itself: in `iv/package.blood` stands `caps: []`, and the compiler makes sure of it. Files and the screen belong to other packages.

```sh
blood test -k words
```

`-k words` runs the tests with `words` in their names. The first run takes longer than the next ones.

## 5. Make a mistake on purpose

Take the word `mut` away from `words_command`, and ask the compiler:

```sh
blood check
```

```text
iv/word_count/word_count.blood:16:5: this parameter is a read borrow, so it cannot be written through:
declare it `mut` in the signature (`mut x: T`) and pass `mut x` at every call site, or mutate an owned `x.clone()`
```

The message is longer than here, and it begins with the place. Most of them end with what to do. A **read borrow** is a value that somebody lends you for looking at it. Put `mut` back.

`blood check` takes a few seconds, and building takes longer. So check often, and repair the first problem first: others are often caused by it.

## 6. Go further

Now `:words red` should say how often `red` is there. What stands after the name of a command is in `arguments.text`. Replace `words_command`, and add a second function:

```blood
priv fn words_command(mut editor: Editor, arguments: Arguments) {
    let text = editor.buffers[editor.current()].text
    let wanted = arguments.text
    if wanted.is_empty() {
        editor.message = "${count_words(text.to_str())} words"
    } else {
        editor.message = "${count_word(text.to_str(), wanted)} times $wanted"
    }
}

priv fn count_word(text: str, wanted: str) -> u64 {
    let count: u64 = 0
    for word in text.split_whitespace() {
        if word == wanted { count += 1 }
    }
    count
}
```

Add a test for it at the end of the other file:

```blood
test "with a word, only that one counts" {
    let editor = Editor.new("red blue red")
    editor.run("words red")
    assert editor.message == "2 times red"
}
```

More to try, each a bit harder: count `Red` and `red.` too, say `1 word` and not `1 words`, count letters as well.

## What you will meet in iv's code

| You see | It means | In Python |
|---|---|---|
| `Option<str>` | A text, or nothing. You have to look which one before you use it | `str \| None` |
| `if path is .Some(name) { .. }` | If there is one, call it `name` | `if (name := path) is not None:` |
| `path ?? "no name"` | The value, or this one if there is nothing | `path if path is not None else "no name"` |
| `match mode { .Insert => .., .Normal => .. }` | One case for each possibility. The compiler says if you forgot one | `match mode:` |
| `fails { IoError }` | This can go wrong in that way | Exceptions, which you don't see in Python |
| `read(path)?` | If it goes wrong, stop here and hand on the failure | What exceptions do by themselves |
| `try { .. } catch { .. }` | Deal with what goes wrong | `try:` and `except` |
| `.clone()` | A copy of your own | `copy.deepcopy(x)` |
| `move text` | Gives the value away. You can't use it afterwards | Nothing: Python cleans up while the program runs |
| `{ line => line.len() }` | A small function without a name | `lambda line: len(line)` |
| `needs { std.sys.Fs }` | This function uses files | Nothing |

Two things surprise almost everybody:

- **Each value has one owner.** That is why there is `.clone()` and `move`. In return, Blood needs no garbage collector, and iv never stops to clean up.
- **`3 - 5` stops the program** if the numbers are `u64`, because there is no such number. Compare first.

## How iv is put together

```text
a key ──► vim: what does it mean? ──► iv: change the editor ──► view: which rows are visible ──► the screen
                                       │              ▲
                                       ▼              │
                                     workers: files, programs, language servers
```

One loop does all of this, again and again. It never waits: slow work goes to the workers, and their answer comes back later, like a key. `app/run.blood` is that loop, and a good first file to read.

Each folder is a package, and its `package.blood` says in one sentence what it is for. The [README](../../../README.md#find-your-way) has a list of them.

## Where to go from here

- **Look something up:** `blood guide` in a terminal explains the language, and `blood map --sig 'std.text.*'` lists what there is for texts.
- **Read how we write:** [How we write Blood](../../blood-style.md) has our rules, and a long table of what surprised us.
- **Read why iv is like this:** [the architecture](../../rfc.md).
- **Build a plugin instead:** [Writing a plugin in Blood](../guides/blood-plugins.md) adds the same things without changing iv's own folders.
- **Share what you made:** `tools/check.sh` runs all tests. Then open a pull request.

See also: [Writing a Lua plugin](../guides/lua-plugin.md), [Writing a plugin in Blood](../guides/blood-plugins.md)
