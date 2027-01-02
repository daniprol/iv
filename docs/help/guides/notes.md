<!-- search: gitnote, gitnotes, :gitnote, :gitnotes, note, notes, comment, review comment, review notes, annotate lines, feedback, tell the agent, prompt, ask claude, send to claude, send selection, send to terminal, claude, claude code, codex, gemini, opencode, copilot, aider, agent, agents, ai, llm, todo -->
# Notes for a coding agent

Write notes on lines while you read, and give all of them to your coding agent at once.

```text
─ src/cart.ts ─────────────────────────────────────────
  11  const items = load()
  12  let total = tax(items)
      ┃ This needs a test for an empty cart.
  13  print(total)
```

| Keys | Command | What it does |
|:--|:--|:--|
| `Space g n` | `:gitnote` | Writes a note about this line, or changes the one that is there |
| `V`, then `Space g n` | | Writes a note about the selected lines |
| `Space g a` | `:gitnotes send` | Gives your notes to your agent |
| `Space g N` | `:gitnotes` | Lists all notes. `Enter` goes to one, and `Ctrl-X` deletes it |
| | `:gitnote!` | Deletes the note of this line |
| | `:gitnotes clear` | Deletes all notes |

It works in every file, and best in a [review of all changes](review.md): `Space g d` opens it.

A note stays at its lines, also when something above them changes. It isn't in the file, and Git doesn't see it. iv keeps the notes of a repository until you delete them, so you can go on tomorrow.

## Give them to your agent

Run the agent in [a terminal inside iv](terminal.md), for example with `:split` and then `:terminal claude`. `Space g a` goes there and types all notes, each with its file, its line and the code. Read them, add a sentence if you like, and press `Enter`. Claude Code shows a long text only as `[Pasted text]`, but it gets all of it.

With [several worktrees](worktrees.md), each agent gets the notes about the files in the folder where you have started it. Those about the file that you are in go first, and `:gitnotes send` again gives the next agent its own.

If several agents run in the same folder, or iv isn't sure which program is one, it asks you. Without a program that can take them, the notes go to the clipboard, and you paste them wherever your agent is. `:gitnotes copy` always does that.

Your agent reads your files from the disk. iv tells you if one with a note isn't saved yet.

## What happens to them

What an agent has is pale and says `(sent)`, and `Space g a` leaves it out the next time. When the agent changes the lines of such a note, it goes away. So what is left is what you still have to look at. `:gitnotes send all` sends everything again.

## Agents that ask

An agent can also fetch the notes itself. `iv ctl notes` prints them, and with `--json` it is an object for scripts. [Driving iv from another program](ctl.md#for-coding-agents) says how to tell your agent about it.

## What they can't do

- A line that is gone can't have a note, such as a red one in a review. Write it on the line below.
- Notes about files outside a repository are gone when you close iv.
- If you have the same repository open in two iv, the one that writes last wins.

See also: [Reviewing changes before a commit](review.md), [Worktrees: several agents at once](worktrees.md), [Programs in a window](terminal.md), [Driving iv from another program](ctl.md)
