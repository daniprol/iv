<!-- search: tutorial, tutor, vimtutor, beginner, first steps, learn vim, lesson, practice, how to use, exit vim, quit vim, new to vim, never used vim, modal, modes, getting started, course -->
# Your first ten minutes

Learn to write, move and change text with the keyboard, by doing it once. You need no Vim for this, only iv and a terminal.

Each part takes about a minute. Press the keys as you read. If something looks wrong, press `Esc` and then `u`, which takes back your last change.

## 1. Write something

In your terminal, start iv with the name of a new file:

```sh
iv garden.txt
```

At the bottom left you see `NORMAL`. That is the **mode**: it says what your keys do. In Normal mode, letters are commands and don't type themselves.

Press `i`. Now it says `INSERT`, and you can type. Write these four lines, with Enter at the end of the first three:

```text
Water the roses
Plant three red tulips
Buy a new blue hose
Call the red cross
```

Press `Esc`. You are back in Normal mode. This is the whole trick of Vim: you type in Insert mode, and do everything else in Normal mode, where every letter is a tool.

## 2. Move

The arrow keys work. These are faster, because your hands stay where they are:

| Key | Goes |
|---|---|
| `h` `j` `k` `l` | Left, down, up, right |
| `w` `b` | To the next word, and back by one |
| `0` `$` | To the start and the end of the line |
| `gg` `G` | To the first line and the last one |

Press `gg`, then `w` a few times, then `G`. A number before a key repeats it: `3w` goes three words on. `gg` and `G` stay in the same column, so `gg` and then `0` brings you to the very first letter.

## 3. Save

Type `:w` and press Enter. The line at the bottom shows what you type after the colon, and then says that the file is saved.

`:q` and Enter would quit. Stay a little longer.

## 4. Delete, and take it back

Press `gg` and `0` to go to the first letter.

| Press | And this happens |
|---|---|
| `x` | The letter under the cursor is gone |
| `u` | It is back |
| `dd` | The whole line is gone |
| `p` | It is back, but below the line where you are |
| `u` `u` | Both changes are undone. `Ctrl-R` would do them again |

What you delete isn't lost: `p` puts it somewhere else. So `dd` and `p` together move a line.

## 5. Say what to change

`d` alone does nothing. It waits for you to say how far, with any key that moves. That is why there is so little to learn:

| Press | It means |
|---|---|
| `dw` | Delete a word |
| `d$` | Delete to the end of the line |
| `cw` | Change a word: delete it, and type another one |
| `ciw` | Change the word that you are in, also from its middle |
| `yy` | Copy a line, for `p` |

Try it. Press `gg` and `0`, then `w` twice, and you are on `roses`. Press `cw`, type `lilies`, and press `Esc`. The first line says `Water the lilies`.

## 6. Do it again

`.` repeats your last change. Make a list of your text: press `gg`, then `I`, which starts to type at the start of the line. Type `- ` with a space after it, and press `Esc`.

Now press `j` and `.`, then `j` and `.`, and once more `j` and `.`. All four lines have a dash.

## 7. Find something

Press `/`, type `red`, and press Enter. iv goes to the next `red`, and `n` goes to the one after that.

Press `cgn`, type `white`, and press `Esc`. That changes one `red`. Press `.`, and the other one changes too.

To find a whole file instead, press `Ctrl-P` and type some letters of its name. `Esc` closes the list.

## 8. Select first, if you like to see it

Press `gg`, then `V` to select the line, and `j` to select one more. Now `d` would delete them, `y` would copy them, and `>` would move them to the right. Try `d`, and then `u` to get them back.

`v` selects letters instead of lines. `Esc` selects nothing again. The mouse works too.

## 9. Make iv yours

Type `:settings` and Enter. A new file opens, `init.lua`. Press `i`, type these lines, and press `Esc`:

```lua
iv.opt.number = true
iv.opt.theme = "blood"
```

Type `:w` and Enter, and then `:reload` and Enter. Now every line has a number, and iv has the colours of its own theme. `:theme` shows all the others.

Type `:e garden.txt` and Enter to go back to your list.

## 10. Leave

Type `:wq` and Enter. That saves and quits. If you ever want to leave without saving, `:q!` does it.

## What now

- **Press `F1` in iv** and type what you look for, in your own words, such as `how do I copy a line`. Everything is there, also without a network.
- **Press a key such as `g`, `z` or `Ctrl-W` and wait.** A box shows what can come next.
- **Use iv for something small every day.** After a week, you don't think of the keys any more.

See also: [Your settings](../guides/settings.md), [Finding files and text](../guides/picker.md), [Keys that change the text](../reference/keys/changing.md), [Words, sentences, brackets](../reference/keys/text-objects.md)
