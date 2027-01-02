# How iv looks

For everybody who adds something that people see. The code is in `view/` (what is where), `term/styles.blood` and `window/drawing.blood`
(colours). This page says what it should look like, also for parts that don't exist yet.

## The idea

**The text is the brightest thing on the screen.** Everything around it is quieter, and gets louder only when somebody needs it.

1. **At home in every terminal.** Without a theme, surfaces are shades of the terminal's own background, and letters have its own 16 colours.
2. **Only symbols that every font has:** lines `│ ─ ╭ ╮ ╰ ╯`, blocks `┃ ┇ ▔ ▁ ▐`, and `● … ·`. In the tree of files also `▶ ▼ + − → ! *`. Problems have `✗ ▲ ●`. No icons of a Nerd Font, unless somebody sets the option `nerdfont`, and no emoji. A word says
   more than an icon: `function`, not `ƒ`.
3. **A colour never stands alone.** Next to it there is a word, a symbol, or a line under the text. People who can't tell red from green read the same.
4. **Nothing jumps.** Make room before something arrives, and keep the width of numbers that change.
5. **Say it in words, and say what to do next.** `There is no theme nrod.` and not `E185`.
6. **One way to do a thing.** Use the box, the list and the row that are there before you draw a new one.

## Surfaces

| Surface | With a theme | Without | In 16 colours, or if the background is unknown |
|:--|:--|:--|:--|
| Line of the cursor | `cursor_line` | 5 % towards white, or black if the background is light | only its number stands out |
| Inside of a box | `box_background()` | 4 % | nothing, so a box always has a frame |
| Status line | `bar`, `active_bar` | 9 %, active 17 % | underlined |
| Mode | `mode`, `mode_text` | the terminal's blue, reversed | the same |
| Selection, selected row | `selection` | 32 % towards blue | reversed |
| What a search has found | `match_colours()`: `foreground` on 30 % towards `matched` | 32 % towards yellow | yellow and underlined |
| The match at the cursor | on `matched` | black on yellow | the same |
| What was just copied | `copied_background()`: 30 % towards `matched`. Letters keep their colours | 32 % towards yellow | reversed |
| A column with `colorcolumn` | `marked_column()`: 9 % towards the letters. In the window a thin line, `marked_line()`, 16 % | 9 % | the line `│`, where nothing else stands |
| Signs for blanks (the letters) | 32 % from what is behind them to the letters | 30 % | the colour of comments |
| Frames | `frame` | 30 % | the colour of line numbers |

Selected text keeps the colours of its letters. Only the active window shows a mode, a line of the cursor and a bright line number, so one look is
enough to know where you are.

In the theme Pulse, solid red says "you are here": cursor, active status line, mode. Don't use it for anything else, and not for errors.

## Bold, italics and lines

**The theme says what should look how, and iv shows the best that the terminal or the font can do.** Nothing is made up: letters that should be italic stay upright in a font without italic ones. iv
never leans them over, and never makes them thicker.

| Look | What has it | Where it can't be shown |
|:--|:--|:--|
| Italic | what `Theme.italic` names, which is comments in most themes, and without a theme. Words in italics and quotes in Markdown | upright. So is everything with `iv.opt.italic = false` |
| Bold | what `Theme.bold` names, which is nothing in the themes of iv. Headings, letters that a search has found, the mode, the name of the file, titles of boxes | as usual |
| Wavy line | errors and warnings, each in its own colour | a straight line, and the letters have the colour too. In the colour of the letters it would look like a link |
| Dotted line | advice | the same |
| Straight line | links | |
| Line through the letters | deprecated code | |

- `iv.emphasis_of` and `Theme.emphasis_of` decide for all frontends. Each one draws it in its own way.
- `.Comment` is for comments in code only, because it is italic. What iv itself says quietly has `.Quiet`: paths, kinds, notes.
- The look of a letter doesn't depend on what is behind it: it stays in the line of the cursor, in a selection, and under the cursor.
- **Terminals** don't tell everybody what they can. So there is a list of those with wavy lines, and iv asks the others, as Neovim does. `term/underlines.blood` says more.
- **In the window,** a wave is a smooth curve in the size of the letters. `window/underlines.blood` has the numbers. Italic letters are a font of their own, and `window/font_styles.blood` finds it by its name.

## Left of the text

The first column of the line numbers belongs to signs, such as those of Git. Line numbers have their place even before the first sign
comes, so the text never jumps.

Git has the signs. **Problems from a language server colour the line number** instead, so that both can be seen in the same line.

## Boxes

A box has a frame with round corners, one empty column left and right inside, and its title in bold in the upper line. It covers as little as possible
of what people are reading. Close to the cursor it goes below it, or above it if there isn't enough room. In a window too small for it, it takes
what is there, and cuts texts with `…`. Every box goes away with Escape.

Boxes at a place in the text, such as completions, never cover the status line. In the window they are a little lower than their rows (`is_low`), since the rows of
their frame are empty there.

In the window, a box also has a soft shadow. The row that stands out has round corners and doesn't touch the frame.

Two boxes that belong together share the line between them: `shares` in `BoxPicture`. In a list of files, folders are `.Quiet`, so that the names stand out.
An empty list says why it is empty: `Nothing matches.`

## Before iv changes files

Call `editor.change_files`. It asks first, in a box called `file changes`:

- The title says how much happens: `Delete 1 file, rename 3 files?` One line for each file follows.
- What people may regret comes first. Deleting is `.Removed`, a new name `.Changed`, and everything new `.Added`.
- Only `y` says yes, and only when somebody presses it while the box is there. Enter, macros, clicks and pastes don't.
- `n` goes back and changes nothing.

One step that loses nothing, such as another name for one file, happens without the box. Somebody has just typed it, and `u` takes it back.

## Programs in a window

- A program has the whole window: no line numbers, no signs, and nothing wraps. Each character stands in its cell, also in the desktop window.
- Its 16 colours are those of the theme, from `Theme.terminal_colour`. Without a theme, they are those of the terminal around iv.
- While keys are for the program, the status line says `TERMINAL` and shows no position, and the cursor has the shape that the program wants.
- What iv says below the output is dim and in brackets: `[ended with code 2]`.

## The tree of files

```
 shop                 main │
 ▼ src                     │   an open folder: its lines speak for themselves
 │ ▶ lib                 ● │   a closed one speaks for everything in it
 │ * main.ts           ✗ ● │   not saved, has an error, and differs from the last commit
 │   server.ts         ▲   │
   README.md             + │
```

- **Names stay in line.** Signs between the arrow and the name, as in other trees, push names around when something changes. So each kind of sign has a column of its own at the right edge: first what is wrong, then what Git says.
- **One sign for each kind, the worst one.** Four signs next to a folder say less than one. The last line has the rest in words: `src  has changes, 2 errors, 1 warning`.
- **The signs for changes are those of GitHub,** since most people know them already: `●` changed, `+` new, `−` deleted, `→` renamed. A letter such as `M` or `U` has to be learned.
- **Names of changed files have the colour of their sign,** and folders always have `.Type`. What Git ignores, or what somebody has cut, is `.Quiet`. The file that you were in is bold, also in the colour of its sign: `Span.is_strong`.
- **The lines that show how deep a file is** are as pale as signs for blanks. In the window they are one thin line from the first file to the last, without gaps between the rows.
- **A name is typed where it will stand,** with the cursor in the line. What Enter and Escape do is in the last line, and also why a name doesn't work, before somebody presses Enter.
- **Names are cut, and signs never are.** The tree doesn't scroll to the side, or nobody could see how deep a file is.
- Icons for kinds of files are an option, because no program can find out which font a terminal has. Without one they would be empty boxes, and the extension says the same.

## The start screen

```
     Open a folder  Space p
     Find a file    Ctrl-P
     Start typing   i
     Find help      F1

     Projects      [garden     ~      ]
                    shop       ~/work
     Files          notes.txt  ~
```

- **One grid for all of it:** what people can do and the words `Projects` and `Files` on the left, keys and names on the right. The kind stands only in front of the first of its kind.
- **Every row does something,** with Enter or a click, and `j`, `k` and the arrows go through them. Opening comes first, since that is why people start an editor.
- **The chosen row is what somebody most likely wants:** the folder where iv was started, or the last project. iv never opens it by itself, because a wrong guess costs more than one key.
- **Only the words of the chosen row stand out.** A bar over the whole window would pull the eye away from them.
- It has no cursor of its own, because the logo has one. The first key that changes the text makes everything go away.
- The keys are the real ones of these settings. Without one, the command stands there.
- The list stays away in a window with fewer than 17 rows.

### Next to the tree

```
 shop             main │
 ▶ docs                │   shop  ~/code
 ▶ src                 │
   README.md           │   Go on with
                       │   main.ts     src
                       │   README.md
                       │
                       │   Ctrl-P         finds a file here
```

- The chosen file works like a row of the start screen, once the keys are for this window.
- After `iv .` or opening a project, the keys are for the tree, and the empty window beside it says which project this is, and which of its files were open. The logo stays away, because somebody is at work already.
- Without room for 44 columns, the window stays empty.
- On a screen with fewer than 60 columns, the tree takes all of it, and closes when a file opens. Two halves that nobody can read help nobody.

## The row of open files

```
  orders.ts  money.ts  main.ts  index.ts *server.ts
```

It is off until somebody sets the option `bufferline`, because the text needs the row more, and the status line has the name already.

- **The file in front stands on the background of the text,** in bold, so it looks like its tab. The others stand on a quiet status line.
- **Nothing jumps.** The `*` of a file that isn't saved takes the place of a blank. When there is no room for all, the row moves only as far as it has to.
- **A name is as short as it can be.** Only two files with the same name show their folders, and only as many as it takes to tell them apart.
- No button to close: the middle button does that, and `:bd`. No signs for errors either, since the tree and the status line have them.
- It stands beside the tree, and not above it.

## Two texts side by side

`iv/differences/` keeps windows in step, for `:diffsplit`, the review in two columns and whoever needs it next: `Editor.keep_in_step`.

- **What belongs together is at the same height.** If a line wraps, the one next to it gets empty rows. So do names of files, which stand in both columns.
- **The whole row has a colour,** up to the edge: 10 % of `.Added` at the right, and of `.Removed` at the left. Words that are different have 25 %. Nothing else marks them, so the code keeps the colours of its letters.
- **`+` and `-`** stand where signs do, for everybody who doesn't see red and green, and for themes without colours.
- **Where a text has no line,** the row has a pale shade of `.Comment` and nothing in it. No dashes, and no words.
- **The cursor** is in one of them, and only that window has a line of the cursor.

## Pages and prose

In the window, a page of the help, a card and documentation have proportional letters: `Span.face` says which ones, and `Span.places` where they stand. In the terminal the same pages have the same words.

- A line of prose is at most 66 columns wide, about 75 letters. Tables and examples may use the whole page.
- **The title of a page** has large letters in the window. In a terminal it has a line in the empty row below it, which isn't in the text, so nobody copies it: `view/titles.blood`.
  Headings of the third level and deeper are bold, without a colour.
- **Tables** keep the sides that `:--:` and `--:` ask for.
- **Tasks** are `[x]` and `[ ]` without a dot in front. In the window, real boxes stand in their place.
- An example has a box behind it with round corners, in the colour of other boxes. In a card, it has none.
- Bold is for what somebody looks for: headings, the head of a table, the open page in the contents. Words in italics are italic, or bold if the font for prose has no such letters.

## Messages

- A message is one sentence in the last line. It goes away with the next one.
- What went wrong has the tone `.Problem`: call `editor.show_problem`. Everything else is plain.
- At the right of the last line, in `.Quiet`: keys that wait for more, such as `2d`, or how many lines are selected.
- If it doesn't fit in one line, it opens in a box above the status line, and the last line stays empty.
- Something that happened as asked needs no message, except when people can't see it, such as `:w`.

## Signs for blanks

With `list`, tabs and blanks have signs. They are quieter than comments, since the text comes first. They never move the text, so each takes exactly one column. What iv has written itself, such as the help
or the tree of files, has none, and a screen reader says nothing about them.

## Colours that the text names

The `#` of `#ff8800`, or the `rgb` of `rgb(255 136 0)`, stands on a tile in that colour: `swatch` in `Span`. The letters on it are black or white, whichever can be read.
A square next to the code would push the rest of the line to the right, and nothing jumps. A terminal with only 16 colours shows no tiles, since they would be wrong.

## Completion

The list is in `iv/language/completion_box.blood`.

```
  const answer = resp▏
               ╭─────────────────────────────╮╭──────────────────────────────╮
               │ response            variable ││ (response: ServerResponse)   │
               │ responseType        property ▐│                              │
               │ ResponseInit            type ││ What goes back to the        │
               ╰─────────────────────────────╯│ browser.                     │
                                              ╰──────────────────────────────╯
```

- The names start in the same column as the word that somebody types. If there is no room on the right, the box moves to the left.
- Three parts: the name, with the typed letters in `.Matched`; what belongs to it, such as the module that it comes from, in `.Quiet`; at the right edge, its
  kind as a word in `.Quiet`. What is deprecated is `.Quiet` altogether. The middle part is cut first.
- At most 8 rows, and at most 60 columns. If there are more, a `▐` in the right line of the frame shows which part of the list this is.
- The explanation of the selected row stands on the right, if there are 40 columns for it. It comes after a short pause, so that it doesn't flicker while
  somebody goes through the list. Otherwise it stays away.
- It stands below the line, or above it if there isn't room for 8 rows. That doesn't depend on how many there are now, so it never changes sides in a word.
  Where the parameters of a call stand already, it goes on the other side of them.
- The list only opens when there is something in it, and doesn't get narrower until the word changes. Never "Loading" in a box: that would cover text to say nothing.
- The first row is not selected on its own. Enter starts a new line until somebody has chosen a row, so iv never types something that nobody asked for.

## The menu of the right button

Its code is in `iv/menu.blood`.

- It opens below the click and starts in the same column, so what it is about stays visible. What was selected stays selected.
- At most 8 items, each with its key at the right edge, in `.Quiet`. The key is what people should take with them. An item without a key needs a key first.
- Only what works here: nothing is gray. Without a language server, there is no `Go to definition`.
- No lines between groups and no menus inside of menus. Something longer is a list in the picker.
- Nothing opens because the mouse passes over it.

## Problems in the code

```
  11 function check(p: Promise<Cart>) {
  12   if (p.paid = 1) return   ✗ Property 'paid' does not exist on
  13   db.save(c)                 type 'Promise<Cart>'.
  14   send(c)                  ▲ Expected { after 'if' condition.
  15 }
  16 const port: number = "3000"  ✗ A text doesn't fit a number. +1
```

- **The line number** has the colour of the worst problem that starts in the line.
- **Under the text** there is a wavy line for errors and warnings, and a dotted one for advice. Letters keep their colours. [Bold, italics and lines](#bold-italics-and-lines) says
  what happens where a terminal can't do that. A problem over many lines
  only has it in its first one, or it would paint half of the screen. One between two characters has the second of them, and one at the end of a line
  a space after it, for example where a `;` is missing.
- **Code that nobody uses** is pale, in all its lines. It only has a line under it if it is an error.
- **Code that is deprecated** is struck through, also without a line under it unless it is an error.
- **Next to the code** are messages, two columns away from it. They only use room where no code is, and never move a line. `view/messages.blood` draws them.
  - **Each other line** has its worst error, and no warnings, or a file would turn into a wall: one row, at most 70 columns, in `.Quiet` with a red sign. `+2` says that
    there are more. If the line above says the same, the sign is enough.
  - **The line of the cursor** has all its messages below each other, the worst one first. The one at the cursor has the colour of its kind, and others are pale. Three
    messages and 8 rows are the most, and then `+4 more`. They stand on a surface like that of a box, right of the longest line next to them. If a long line below leaves no room, they end at the line of the cursor instead of starting there.
  - **They open when the cursor has rested** for 0.2 seconds, or the whole screen would flicker while somebody holds `j`. Until then the line looks as it did before.
  - **Without room,** there is as much as fits, or only the sign. Then the last line of the screen has the message, unless it has something else to say.
  - **While somebody types,** the line of the cursor has none.
  - In the window they have proportional letters, as all prose, so nobody takes them for code.
  - The option `inlineproblems` chooses: `off`, `cursor`, `errors`, `all`.
- **The whole messages** are in a box (`Ctrl-W d`), each with its sign and the name of the tool that says so, such as `gopls`, in `.Quiet`. The one at the cursor comes first, and behind it stands what `gra` would repair: `ts   gra: Add 'await'`.
- **The status line** counts: `2 errors  1 warning`, left of the position. In a narrow window `2E 1W`, and then nothing.
- Without line numbers, signs take over: `E` and `W`. They stand in front of the signs of Git, and there is room for them as soon as the server starts.

| Kind | Sign | Tone | Without a theme |
|:--|:--|:--|:--|
| Error | `✗` | `.Problem` | red |
| Warning | `▲` | `.Warning` | yellow |
| Hint, information | `●` | `.Hint` | the colour of comments, also with a theme |

Problems wait until somebody stops typing. A red line under a word that isn't finished is noise.

## What a name means, and parameters

- **Hover** is a box at the cursor without a title, since the text says what it is. First the code with its colours, a blank line, then the explanation. At most
  60 columns and 15 rows, with the rows that are left at the lower line: `─ 12 more ─`.
- **Parameters** while typing a call are one row in a box above the line, so the list of completions has its place below. The parameter that comes next is a `.Heading`, the others
  are plain.
- **Inlay hints**, such as the type of a variable, stand in `.Quiet` within the line, without a background. They move the text, so they are off until somebody wants them,
  with `iv.opt.inlayhints = true`. A hint belongs to the character before it: they wrap together, and a click on it goes there.
- **References, symbols and code actions** are lists in the picker, with a preview.
- **Renaming** asks in the last line: `New name: response`. All the places change at once, and a message says how many: `Renamed 12 places in 3 files.`
- **A server that is busy** says so at the right of the last line in `.Quiet`: `rust-analyzer 45%`. No spinner, because each picture costs battery. If a server
  stops, that is a message, once.

## Before you say it is done

Look at it, and don't only read the code. In the terminal and in the desktop window:

- with a dark and with a light background, with the theme Pulse, and with 16 colours (`TERM=xterm`)
- with 80 columns, with 30, and with three windows next to each other
- with nothing in it, with one thing, and with far too much
- with a path, a name and a message that are too long, and with letters such as `é` and `日本`

## For people who listen

Somebody with a screen reader hears what has changed after each key. `window/spoken.blood` finds that out by itself for the text, the modes, messages, the picker and boxes. So use these, and a new feature can be heard too.

- In a list, set which line is selected. Otherwise, the whole box is read out.
- What only a colour or a place shows has to be in words somewhere.
