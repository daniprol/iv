# Git in iv

Many people switch between an editor, lazygit, a terminal and the GitHub app all day, and more so since agents write much of the code. iv should make that unnecessary for everything
that `git` does on your computer. This page says what we build, how it should feel, and in which order.

It is based on a proposal of January 2027, and keeps all its features. [What we changed](#what-we-changed-in-the-proposal) is at the end, with the reasons.

## What it should feel like

1. **One key to start, and no list to learn.** `Space g` and a short pause show everything that Git can do here, in words. Whoever knows the next key never sees the list.
2. **You see what a key does before you press it.** Each Git page has one line with the five or six keys that matter there. `?` shows all.
3. **You never leave the editor to edit.** A diff is your text, with all keys of Vim, language servers and undo.
4. **Nothing is lost by accident.** What can't be taken back asks first, and everything else can be taken back.
5. **Git stays Git.** iv runs the `git` program that you have. So your hooks, your signing key, your settings and your passwords work, and what iv does looks the same in a terminal.
6. **Words of Git, and no others.** Staged, commit, branch, rebase. Somebody who learns Git here knows it everywhere.

## Texts and pages

There are two kinds of places, and they have different keys. This is the most important rule of the design.

| | Texts | Pages |
|:--|:--|:--|
| Examples | A file, `:gitreview`, a file with conflicts, a commit message | The status, a list of branches, a commit, the steps of a rebase |
| Can you type there? | Yes | No |
| Git's keys | `Space g`, then a letter | The letter alone |
| Why | `s`, `x`, `c` and `t` already mean something in a text | Nothing can be typed there, so the letters are free |

**The letter is the same in both.** `s` stages on the status page, and `Space g s` stages in a text. So people learn one set of letters.

### The letters

| Letter | Does | |
|:--|:--|:--|
| `g` | The status page | `Space g g` |
| `e` | The status page beside the code, and back | `:gitstatus side` |
| `s`, `u` | Stages, and takes out of the commit again | The change, the selected lines, or the file |
| `x` | Throws a change away | Asks if it can't be undone with `u` |
| `v` | Shows what a change has replaced | |
| `d` | Reviews all changes as one text | `:gitreview` |
| `D` | Compares with a branch or commit that you pick | `:gitcompare` |
| `t` | One column, or side by side | |
| `c` | Commit menu: commit, amend, another message, fix up an older one | `:gitmenu commit` |
| `U` | Undoes the last step that could lose work | `:gitundo` |
| `A` | Stops a merge or a rebase | `:gitabort` |
| `p`, `F` | Push menu; fetch and pull menu | |
| `b`, `z` | Branches; stash | |
| `r`, `w` | Rebase; worktrees | |
| `l` | History of the project, the file or the selected lines | |
| `B` | Who wrote this line | |
| `n`, `N` | A note on this line, for an agent; all notes | `:gitnote`, `:gitnotes` |
| `a` | Gives the notes to an agent | `:gitnotes send` |
| `1`, `2`, `3`, `0` | Solves a conflict with the first side, the second one, both, or none | `:gittake 1`, `2`, `both`, `none` |
| `m` | The merge window, and closes it again | `:gitmergewindow` |
| `C` | Goes on with a merge or rebase | `:gitcontinue` |
| `?` | All keys that work here | |

`]c` and `[c` go from change to change, `]x` and `[x` from conflict to conflict, in texts and in pages.

Each letter runs a command that has a name, such as `:gitstage`. So `:` completes them, the help finds them, and people can choose other keys. A keymap of the user always wins. `Space` is the
leader key from the start, so whoever has another leader gets these keys there.

### Hints

Three steps, from always there to asked for:

1. **One pale line at the bottom of a Git page,** such as `s stage  u unstage  c commit  p push  ? all keys`. It's part of the page and covers nothing. In a text there is no such line,
   because a text belongs to you. The review says its keys once, in the message line.
2. **`?` in a page, or a pause after `Space g`,** shows all keys with a few words each. That is the popup that iv has for all keys.
3. **Hints can be clicked,** in the window and in terminals with a mouse.

Menus such as `c` are the same popup. They can have switches, which stay on while you choose: `-n` for `--no-verify`.

## The parts

### Status page

The home of Git: what is changed, staged, in conflict, and where your branch stands. **One page in two sizes, and not two features:**

- **At the left,** next to the tree of files, as a second tab of the same place. To glance at while you work. It shows files only.
- **In the whole window,** with `Space g g`. The same sections, and below them recent commits, stashes, branches and worktrees.

Sections fold with `Tab`, and so do files, which shows their changes right there. Both sizes come from one list of lines, so there is one code for both.

### Review

`:gitreview` shows all changes as one text that you can edit. It exists already: [agent-edits.md](agent-edits.md). New:

- **Selected lines.** Staging and restoring take exactly the lines that you have selected. Agents like to replace thirty lines where two are good.
- **Side by side.** The old text at the left can only be read, the right one is yours, and both scroll together. Used when the window is wide enough for both, and `t` changes it. Vim's `:diffsplit`
  uses the same code.
- **What is staged.** `:gitreview staged` shows the next commit. This one can only be read, and `u` takes changes out again.
- **Since a branch.** `:gitreview main` shows what this branch has changed, committed or not.

### Comparing

`D` opens the picker with branches, tags, stashes and commits. The latest come first, and the search takes names, messages, people and the short name of a commit.

- **`Enter` compares your files with it,** and you can edit them.
- **`Tab` marks a first one,** and `Enter` on a second one compares the two. That can only be read, because there is no file behind either side.

**We compare with the place where the branches parted,** as GitHub does for a pull request. Otherwise every line that a colleague has added to `main` since then would look as if you had deleted it.
If the commit is one of your own past, both are the same.

### Commit messages

`c c` opens the message as a text in a window of its own, with what will be committed below it.

- `:wq` commits. `:q` without saving doesn't.
- `:gitcommit amend` changes the last commit.
- **If a hook says no,** iv shows what it said, and your message is there the next time.

Git makes the text, and reads it. So templates, hooks that write a ticket number, and `commit.verbose` work. `plugins/git_tools/committing.blood` says how.

### Conflicts

A file with conflict markers gets a row above each conflict:

```text
Conflict 1 of 3  Space g  1 main  2 feat/auth: Add tokens  3 both  0 none  m side by side
**G1, G2, G5 and G8b are done.** G3, G4, G6 and G8a can be built at the same time. G7 stands on G3. The phases are those of the proposal.

| | Piece | Phase | Owns | Done when |
|:--|:--|:--|:--|:--|
| G1 | **The daily loop.** Commit and amend, staging and restoring selected lines, unstaging a file, the keys under `Space g` | 1 | `plugins/git_tools/` | Somebody changes a file, stages two of five lines, commits with a hook that says no at first, and never leaves iv |
| G2 | **Pages and the status.** `iv/pages/`, the status in both sizes, menus, hints, `:gitundo` | 3, 4 | `iv/pages/`, `view/pages.blood`, `plugins/git_tools/status/` | A repository with 2,000 changed files opens in 100 ms after Git has answered, and somebody who knows no Git keys makes a commit with what the screen says |
| G3 | **Comparing and history.** The picker for branches and commits, `:gitreview main` and `staged`, commits as a review, history of a file and of lines | 3 | `plugins/git_tools/comparing/`, `iv/excerpts/` | A branch shows the same lines as its pull request on GitHub |
| G4 | **Side by side.** `:diffsplit` and friends, and the review in two columns | 2 | `iv/differences/`, `view/` | Both sides stay in step while somebody types, scrolls and folds, also with long lines |
| G5 | **Conflicts.** Colours, choices, silence of language servers, the three windows | 2 | `iv/conflicts/` | A rebase with five conflicts is done without a wrong side |
| G6 | **Push, pull, branches, stash** | 4 | `plugins/git_tools/status/` | A rejected push and a missing password say what to do next |
| G7 | **Rebase, and lines of the history** | 4 | `plugins/git_tools/rebase/`, `plugins/git_tools/history/` | Reordering, joining and renaming five commits, with a conflict in between |
| G8a | **Worktrees,** each with the number of changes that wait for you | 4 | `plugins/git_tools/worktrees/` | Two agents work in two worktrees, and you look at both without closing iv |
| G8b | **Notes for an agent,** to a terminal, to the clipboard and through `iv ctl notes` | 4 | `plugins/git_tools/notes/` | An agent gets three notes in one go, and each still names the right line after edits above it |

Each piece has a page in the help, or a part of one, and tests in `tests/whole/` with a real repository.

## What we changed in the proposal

| The proposal | Here | Why |
|:--|:--|:--|
| Single letters in diffs that can be edited | `Space g` and the same letter | `x` deletes a character, and `ct)` and `c3w` are commands of Vim |
| Undo with the reflog | A hidden commit before each risky step | The reflog has never seen lines that weren't committed |
| Compares the files with the tip of a branch | With the place where the branches parted | Work of others would look deleted |
| "Current" and "Incoming" | The names of the branches | They change sides in a rebase |
| Every diff can be edited | Only where one side is your files | There is nothing to write an edit to |
| A sidebar and a dashboard | One status page in two sizes | One thing to learn, and one code |
| A package `iv_git` in the core with its own engine | A plugin in Blood that is always there | Signs and the review work like that already, and others can build on the same functions |
| Patience and Myers, written by us | Blood's package `diff` | It is there, tested and fast |
| Nothing | Notes for agents | Reviewing is only half of it. The agent has to hear what you found |

## Not now

GitHub and GitLab: pull requests, comments and issues. Their servers and logins change often, so they belong in plugins. With pages, reviews and notes, such a plugin has what it needs.
