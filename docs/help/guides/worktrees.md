<!-- search: git worktree, worktree, :gitworktree, gitworktrees, git worktree add, git worktree remove, git worktree list, parallel agents, several agents, coding agents, agent, claude, claude code, codex, second folder, two branches at once, review queue, waiting for review, lazygit worktrees, git-worktree.nvim, switch worktree -->
# Worktrees: several agents at once

A worktree is a second folder for the same repository, with a branch of its own. A coding agent can work there while you go on here. `Space g w` shows all of them, and what there is to review in each.

```text
 harbor  3 worktrees

   main  harbor  you are here                                  nothing to review      2 hours ago
 ▶ feat/refunds  ../harbor-feat-refunds  ✳ Claude Code         3 files to review   10 minutes ago
 ▶ fix/login  ../harbor-fix-login                              2 commits to review  4 minutes ago

 Enter open    d review    n new    x remove    T terminal    Tab show changes    ? all keys
```

## Let an agent work in its own folder

1. `n` asks for the name of a branch, such as `feat/refunds`. iv makes the folder `harbor-feat-refunds` next to yours. A new branch starts at your last commit.
2. `T` opens a terminal in that folder. Start your agent there.
3. Go on with your own work. `Space g w` shows when there is something to look at.
4. `d` reviews it, as [one text with all changes](review.md). Write [notes](notes.md) on what should be better, and `Space g a` gives them to the agent that works in that folder.
5. When its branch is merged, `x` removes the folder, and the branch too if you like.

## Keys

| Key | What it does |
|:--|:--|
| `Enter` | Works in this worktree from now on. On a file, opens it, and on a commit, shows it |
| `d` | Reviews its changes. If it has only commits, reviews those. You stay in the folder where you are |
| `D` | Compares its files with [a branch or commit](history.md) |
| `n` | Makes a new one |
| `x` | Removes one, after a question |
| `T` | Goes to the program that runs there in a terminal of iv, or opens a terminal |
| `Tab` | Shows its files and commits |
| `w` or `q` | Closes the page |

`Space g g` on a line shows the [status](git-status.md) of that worktree, to stage and commit there. The page looks again every few seconds while it is open.

## What counts

- **Files** that are different from what is staged. Staging means that you have seen them, so they don't count any more.
- **Commits** that `main` doesn't have. iv takes `origin/main` if there is one, and `master` works too.

## Going to another worktree

After `Enter`, iv works in that folder: the [picker](picker.md), the [tree of files](file-tree.md), searching and new terminals. If you were in a file, you see the same file there, at the same line. What you had open stays open, with its whole path, so you can see that it is from somewhere else. Each worktree has its own [language servers](language-servers.md).

You don't have to go there to review something. `Space g d` in a file of another worktree reviews that one.

## Nothing is lost

`x` only removes a worktree when all of its files are committed or ignored, nothing runs there, and no agent has locked it. It offers to delete the branch only if `main` has all of its commits. What Git ignores, such as `node_modules` or `.env`, is deleted with the folder. A new worktree doesn't have these files either.

## Commands

| Command | What it does |
|:--|:--|
| `:gitworktrees` | Shows the page. Typed again, it closes |
| `:gitworktree feat/refunds` | Makes a worktree for this branch. If there is no such branch, it is new |
| `:gitworktree feat/refunds ~/work/refunds` | The same, in this folder |
| `:gitworktree! feat/refunds` | Removes the worktree of this branch. The branch stays |

See also: [Reviewing changes before a commit](review.md), [Notes for a coding agent](notes.md), [What has changed: the status of Git](git-status.md), [Programs in a window](terminal.md), [Projects and recent files](projects.md)
