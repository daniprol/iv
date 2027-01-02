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
| `x` | Throws a change away. On a page, also deletes the branch or the stash at the cursor | Asks if it can't be undone with `u` |
| `v` | Shows what a change has replaced | |
| `d` | Reviews all changes as one text | `:gitreview` |
| `D` | Compares with a branch or commit that you pick | `:gitcompare`, `:gitreview main` |
| `t` | One column, or side by side | |
| `c` | Commit menu: commit, amend, another message, fix up an older one, take one over (`p`), take one back (`v`) | `:gitmenu commit` |
| `U` | Undoes the last step that could lose work | `:gitundo` |
| `A` | Stops a merge or a rebase | `:gitabort` |
| `p`, `F` | Push menu; pull and fetch menu | `:gitmenu push`, `:gitmenu pull` |
| `b`, `z` | Branches; stashes | `:gitmenu branch`, `:gitmenu stash` |
| `r` | Rebase menu | `:gitmenu rebase`, `:gitrebase` |
| `w` | Worktrees, and what there is to review in each | `:gitworktrees` |
| `T` | On the page with the worktrees: the terminal there | |
| `l` | On a page, the history of the project. In a text, that of the file or the selected lines | `:gitlog!`, `:gitlog`, and `:gitshow` for one commit |
| `y` | On a page with commits, copies the name of one | |
| `B` | Who wrote this line | |
| `n`, `N` | A note on this line, for an agent; all notes | `:gitnote`, `:gitnotes` |
| `a` | Gives the notes to an agent | `:gitnotes send` |
| `1`, `2`, `3`, `0` | Solves a conflict with the first side, the second one, both, or none | `:gittake 1`, `2`, `both`, `none` |
| `m` | The merge window, and closes it again | `:gitmergewindow` |
| `C` | Goes on with a merge or rebase | `:gitcontinue` |
| `?` | All keys that work here | |

`]c` and `[c` go from change to change, `]x` and `[x` from conflict to conflict, in texts and in pages.

**Some reviews can only be read,** such as `:gitreview staged` or a commit. They are still texts: `w`, `b`, `l`, `n`, `/` and `y` work as in every file, because people read, search and copy there. So
Git's keys start with `Space g` there too. Only letters that would change a text in Vim are free, and `u` takes a change out of the next commit. If a commit was opened from a page, `q` goes back to that page.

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
<<<<<<< HEAD
```

- **The choices have the names of the branches,** and never only "ours" and "theirs". Those change sides during a rebase. Git's markers often say `HEAD`, so iv asks Git which branch that is, and in a
  rebase it adds the message of the commit that Git is at.
- `Space g 1` takes the first side, and so on, also for all selected conflicts. The row can be clicked. If it is too narrow, the names get shorter and the keys stay.
- Each side has a colour, the markers are pale, and language servers say nothing about the lines in between.
- `m` opens three windows: one side, the result, the other side. Only the result can be edited.
- **The row always says what comes next.** After the last conflict it offers to stage the file, then `]x` to the next file, and then `C` to go on with the merge or rebase. A rebase that stops again shows
  its next conflict right away.
- **If one side has deleted the file,** the row offers to keep or to delete it. An image is taken as a whole.
- **`C` refuses** while a file has conflicts or isn't saved. If the next step asks for a message, iv opens it.

`iv/conflicts/` finds conflicts and changes the text, and knows nothing of Git. `plugins/git_tools/` knows the names, the files that are left, and how to go on. The rows are `Editor.set_own_rows`, for any plugin.

### Push, pull, branches, stash

Four menus: `p`, `F`, `b` and `z`. The most common thing in each is the same letter again, so `p p` pushes, `b b` goes to another branch, and `z z` puts changes away. With the cursor on a
branch, a stash or a commit of the page, the menu is for that one.

- **Each no comes with a way out.** If a server or Git refuses something, the menu "What now?" says why in plain words, and has a key for everything that helps: pull and push again, put changes into a stash,
  run it in a terminal. In a text, somebody may be typing, so there it waits behind `Space g p`. `servers/troubles.blood` has all of them.
- **A forced push names the commit that it replaces.** `--force-with-lease` alone compares with the last fetch, and a fetch in the background makes that useless. So iv shows the commits that would be gone,
  and gives Git the name of the last one. If another one is there by then, Git refuses.
- **A new branch never follows the one where it began.** Otherwise a push could go to `main`. Its first push gives it a place with its own name.
- **A pull is a fetch, and then a step of its own** with what has come. So `:gitundo` can take it back, and nothing in your files changes while Git waits for a server.
- **Only what nobody can undo asks first:** replacing and deleting on a server. Branches and stashes here come back with `U`.
- **Git can't ask for a password in the background.** If it has to, iv offers to run the command in [a terminal](help/guides/terminal.md) in a window.
- **iv asks Git for English** in these jobs, with `LANGUAGE=en`, because it reads what Git says. Sentences that we don't know are shown as they are.

### Rebase

`r i` on a commit shows the steps from there as a page: `p` pick, `r` other message, `s` into the one above, `f` the same without its message, `e` stop there, `d` drop, and `Ctrl-J` and `Ctrl-K` move a
step. `Enter` starts. Git does the work, and gets the list from iv.

- **The oldest commit is at the top,** as in Git's own list, because `squash` means "into the one above". The history has the newest at the top, as everywhere.
- **One commit needs no list.** `r r`, `r d` and `r e` start at once. The page comes first only if there is something to know before, such as that the commits are pushed already.
- **The page says what will be different:** which commits others may have, that merges go away, and that what isn't committed waits and comes back.
- **Messages open one after the other,** in the same window as for a commit. `:q` without saving stops there, and `C` opens it again.
- **The status page says where the rebase stands:** the step, the commit at which it has stopped, and the next one. `C` goes on, `r s` leaves that commit out, `r i` changes the steps that are left, and `A`
  stops it all.
- **`U` undoes all of it in one step,** however often it has stopped, and also when it is done.
- **Other branches move along** if Git is set to do so (`rebase.updateRefs`). iv keeps those lines of Git's list at their commits.

`plugins/git_tools/rebase/script.blood` has what runs in the shell. Git asks for a list and for messages by starting an editor. Ours is a function in that script: it writes the list, or a message that
somebody has saved. If there is no message yet, it says where Git wants it and fails, so Git stops, and iv opens that file. `going_on.blood` reads how it ended.

### History

`l` on a page lists the commits of the project, with lines for the branches, and `l` again shows all branches. In a text, it lists those that changed the file, and with selected lines, those that changed
these lines. `Enter` shows the commit as a review that can only be read.

- **Your branch and the main one at first,** because all branches of a big project are a wall of lines.
- **The lines are plain characters,** `●`, `│`, `╮`, so they look the same in every terminal. A new line starts in the first free column, and there are at most 16.
- **The first 200 commits are drawn at once,** and the rest when Git has sent it. 30,000 commits need 0.2 seconds for the first screen.

### Worktrees, for several agents

An agent that works in a folder of its own doesn't get in your way. `w` lists these folders, each with its branch and **how many changes wait for you to look at them**. `Enter` opens one: iv then
works in that folder, with its own language servers, and shows the same file there. `n` makes one, with a new branch. `T` goes to its terminal. `x` removes one, but not while it has something that
isn't committed.

- **What waits** is what isn't staged, because staging means "I have seen this", and the commits that the main branch doesn't have. On the main branch itself, commits wait for a push and not for a review.
- **`d` reviews it from where you are,** so your own work stays as it is. If everything is committed, it shows the commits: with `:gitreview` alone, there would be nothing to see. `d` doesn't remove, because
  it reviews everywhere else.
- **The folder is next to the first one,** `harbor-feat-refunds`. Inside the repository, searching and the tree would find every file twice.
- **A branch is deleted only at the commit that we have seen in the main branch** (`git update-ref -d` with that commit). An agent may have made another one in the last second.
- **Notes go to the agent whose folder has the file.** iv knows in which folder each terminal was started.

### Notes for an agent

You read a review and see three things that an agent should do better. `n` on a line, or on selected lines, writes a note there. It stays at its line, as a row below it that isn't in the text.
`a`, or `:gitnotes send`, gives all of them to the agent at once, as text with file, line and the code:

- to the terminal in iv where an agent runs, if there is one. iv pastes the text, and you press `Enter`. If iv can't tell which program is the agent, it asks.
- or to the clipboard, if no program in iv takes pastes.
- `iv ctl notes` prints them, for agents that ask.

A note that an agent has is pale, and goes away when its lines change. What is left is what you still have to look at.

Nothing of this is in the files, and Git doesn't see it. The notes are in `iv-notes.json` next to the index, such as `.git/iv-notes.json`, so that they are still there tomorrow and each worktree has its own.

### Undo

- **A change that you throw away in a text** is an ordinary edit. `u` brings it back.
- **Before anything else that can lose work,** such as throwing away a whole file, a reset, a rebase or deleting a branch, iv saves everything in a commit that no branch has: what is in
  the files, what is staged, where the branches stood and which servers they belong to, the stashes, and how far a merge or a rebase was. `:gitundo` goes back to it. When files are thrown away, only those are saved, also new ones.
- **No ref leads to these commits.** A list in `.git/iv/undo` has their names. With a ref, `git log --all` would show them, and `git push --mirror` would send them to everybody, and what people
  throw away can be a password. When Git tidies up, it may delete such commits once they are two weeks old, because nothing else points to them.
- **Everything runs in one go,** as one script in the shell that comes with Git: save, do it, and write down what is different now. `plugins/git_tools/undoing.blood` has `change_all` for any command of Git.
- **If something has changed since then,** such as a commit by an agent, `:gitundo` doesn't overwrite it. It says what is different and stops.
- **A push can't be taken back,** and the question before a forced one says so.

Git's own list of past positions, the reflog, isn't enough for this. It knows where branches were, and nothing about lines that were never committed.

## How it is built

**Git is a plugin that comes with iv, and is always on.** It is written in Blood, in `plugins/git_tools/`, and it has no more rights than the plugins of other people. It grew out of the Git signs.
Nobody has to install or combine anything. But GitHub, GitLab or Jujutsu can be added by others with the same functions, and with the same look.

| Where | What |
|:--|:--|
| `plugins/git_tools/` | Everything that knows Git: what to ask it, how to read its answers, what a key does |
| `iv/excerpts/` | Texts from several files, with old lines in between. Knows nothing of Git |
| `iv/pages/` | A page made of lines with sections, and menus of keys, for any plugin |
| `workers/changes/` | Compares texts, with Blood's package `diff` |
| `view/` | Draws it |

What iv has to offer to plugins for this, each built by the first part that needs it:

- **Variables for programs,** such as `GIT_EDITOR`.
- **An event when a text leaves the last window that showed it.** A commit message needs it.
- **Pages:** lines with colours and sections, letters as keys, a line of hints, and menus with switches.
- **Rows above a line** that aren't in the text, for conflicts and notes. The review has them already.

### Rules for the code

- **iv never waits for Git.** Each question is a job. There is only one of each kind at a time, and if something changes meanwhile, iv asks again after it.
- **Ask without writing:** `--no-optional-locks` for everything that only reads. Agents use the same repository.
- **If the index is locked,** another program is staging. Try again three times within a second, and then say so. `run_step` in `running.blood` does that for everything that changes a repository.
- **Names of files end with a zero byte** (`-z`), and go to Git with `--literal-pathspecs`. Names come from others, and can look like options.
- **Settings of a repository must not start programs** just because somebody looks at it. `core.fsmonitor=false` in `git.blood` is for that. Hooks run only for what somebody has asked for.
- **Show what Git says** if it fails, word for word.

## The pieces

**All pieces are done.** The phases are those of the proposal.

| | Piece | Phase | Owns | Done when |
|:--|:--|:--|:--|:--|
| G1 | **The daily loop.** Commit and amend, staging and restoring selected lines, unstaging a file, the keys under `Space g` | 1 | `plugins/git_tools/` | Somebody changes a file, stages two of five lines, commits with a hook that says no at first, and never leaves iv |
| G2 | **Pages and the status.** `iv/pages/`, the status in both sizes, menus, hints, `:gitundo` | 3, 4 | `iv/pages/`, `view/pages.blood`, `plugins/git_tools/status/` | A repository with 2,000 changed files opens in 100 ms after Git has answered, and somebody who knows no Git keys makes a commit with what the screen says |
| G3 | **Comparing and history.** The picker for branches and commits, `:gitreview main` and `staged`, commits as a review, history of a file and of lines | 3 | `plugins/git_tools/comparing/`, `iv/excerpts/` | A branch shows the same lines as its pull request on GitHub |
| G4 | **Side by side.** `:diffsplit` and friends, and the review in two columns. | 2 | `iv/differences/`, `view/` | Both sides stay in step while somebody types, scrolls and folds, also with long lines |
| G5 | **Conflicts.** Colours, choices, silence of language servers, the three windows | 2 | `iv/conflicts/` | A rebase with five conflicts is done without a wrong side |
| G6 | **Push, pull, branches, stash** | 4 | `plugins/git_tools/servers/`, `plugins/git_tools/branches/` | A rejected push and a missing password say what to do next |
| G7 | **Rebase, and lines of the history** | 4 | `plugins/git_tools/rebase/`, `plugins/git_tools/history/` | Reordering, joining and renaming five commits, with a conflict in between |
| G8a | **Worktrees,** each with the number of changes that wait for you | 4 | `plugins/git_tools/worktrees/` | Two agents work in two worktrees, and you look at both without closing iv |
| G8b | **Notes for an agent,** to a terminal, to the clipboard and through `iv ctl notes` | 4 | `plugins/git_tools/notes/` | An agent gets three notes in one go, and each still names the right line after edits above it |

Each piece has a page in the help, or a part of one, and tests in `tests/whole/` with a real repository.

### How a comparison works

`plugins/git_tools/review.blood` knows five of them: with the index, the index itself, since a commit, between two, and one commit. All take the same steps, and some are left out:

```text
find the top of the repository -> find the commits -> list the files -> list new files -> read the versions -> show
```

`start_review` opens one, with a `Comparison`. That is all that another piece needs to show a commit: `.Commit { point }`.

- **Each file of a commit is a text in iv's memory,** that can only be read and has no path. `iv/excerpts/versions.blood` keeps them, and closes them with the review. So language servers and signs don't see them.
- **New and deleted lines can often stand in several places.** `workers/changes/sliding.blood` chooses one as Git does. We compared 483 files from six pull requests of iv with GitHub: one showed
  other lines. There, a part was written anew, and both ways to read it are right.
- **Selected lines have a history only in the last commit.** Git can't look up lines of a text that isn't saved. So iv compares the text with the last commit first, and asks for the lines as they were there.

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
