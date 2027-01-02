# Reviewing what an agent writes

An agent changes nine files. You want to read all of it in one go, take most, repair two lines, and throw one change away. This page says how that could work in iv. **Nothing of
it is built.** It stands on [several files in one text](many-files.md) and on [iv ctl](iv-ctl.md).

## The short version

- The review comes first, and the protocol second. People run agents in a terminal today, and the review is useful for all of those, with no protocol at all.
- Agents don't wait for the review. They write, run the tests, and go on. You read the result when you like.
- The review is a joint text: the changed lines of all files, one after the other, which you can also edit.
- After that, iv learns the Agent Client Protocol, so that you can talk to an agent in iv, and it sees what you haven't saved.

## What people see

`:review` opens all changes since a certain point as one text:

```text
─ src/cart.ts ──────────────────────────── 2 changes ──
  11  const items = load()
    - let total = 0
  12+ let total = tax(items)
  13  print(total)
─ src/mail.ts ──────────────────────────── 1 change ───
   7+ const text = `You owe ${total}`
```

- Lines with a number are the text of the file, and everything in them works as in any text. Repair a name with `ciw`, and the file has it.
- Lines with a `-` are only shown, like the names of the files. The cursor doesn't go there, and `yy` doesn't copy them.
- `]c` and `[c` go from change to change, as they do with Git signs.
- `:keep` is done with a change, and it leaves the text. `:takeback` brings the old lines back into the file. Both take a selection or `%`, and `u` undoes both.
- `:w` saves all files, `Enter` goes to the file, and `Ctrl-O` comes back.

`y` and `n`, as in the list of `iv ctl diff`, can't do this here. In a text that one can edit, `y` copies. So these are commands, and the guide suggests keys, as the one about Git does.

## Since when?

A review needs a "before". There are three, and the same code can show all of them:

| Before | Who needs it |
|:--|:--|
| The last commit, or the index of Git | `:review` in any project. Works for every agent, and for your own work |
| When you last said "I have seen this" | You let an agent work for an hour, and look every ten minutes. `:keep` moves this point, for one change or for all |
| When this question to the agent began | The Agent Client Protocol, where iv knows when a turn begins and ends |

**Git is the first one to build.** iv has the differences already (`git_signs`), and a project without Git is rare. The second needs a copy of each file in the folder for state, as
recovery has. The third is the second one, with a point that iv sets by itself.

## Who changed what?

While an agent works, you type too. Then "before" and "now" differ in lines of both.

- A change that you make in iv, outside the changes of the agent, goes into both texts. So it is no change that waits for a review.
- One that you make inside a change of the agent belongs to that change. `:takeback` then takes back both, and `u` is there if that was wrong.
- Everything that comes from the disk counts as the agent's, while an agent works. iv can't know better: a formatter and `git pull` look the same.

With Git as "before" there is no such question. Everything since the commit is shown.

## The Agent Client Protocol

The editor starts the agent as a program and talks to it in JSON-RPC over standard input and output, one message per line. That is the format of our package `rpc`. Many agents
speak it: Gemini CLI, Copilot CLI, OpenCode and others by themselves, Claude Code and Codex through a small program in between that runs with Node
([their list](https://github.com/agentclientprotocol/agent-client-protocol/blob/main/docs/get-started/agents.mdx), January 2027).

What iv would do with its messages:

| The agent says | iv |
|:--|:--|
| `session/update` with a text | Writes it into the conversation, which is a text in a window, like a terminal |
| `session/update` with a tool call | One line in the conversation. Its places can go into the [list of places](help/guides/places.md) |
| A tool call with a `diff` | The change belongs to this turn. iv reads the file again, or has written it itself |
| `fs/read_text_file` | Answers with the text of the buffer, also if it isn't saved. That is the best reason for this protocol |
| `fs/write_text_file` | Makes an ordinary edit in the buffer, and saves it. Undo works, and nobody's typing gets lost |
| `session/request_permission` | Shows the question, with the choices of the agent. If there is a `diff`, the same list as `iv ctl diff` shows it |
| `terminal/create` | Runs the program in a window of iv, where you can watch it |

Two things that the protocol can't do, and which decide the design:

- **The answer to a permission is yes or no for the whole change.** Nobody can take two of three parts. So picking parts has to happen after the agent has written, in the review.
- **An agent doesn't have to ask us before it writes.** Many write files by themselves. So iv has to notice changes on the disk anyway, and the review can't depend on messages.

Both say the same: **what is in the files is the truth, and the review compares.** It doesn't collect proposals.

If a file has changes that aren't saved, a write of the agent goes into the buffer, and the buffer stays unsaved. The agent hears that it worked, because its next read gives it
that text. But programs that it runs see the old file. So iv says so in the conversation.

## What an agent may do

An agent runs as you, and can do what you can. iv isn't a cage for it. But what iv does *for* an agent has limits:

- It reads and writes only in the folder of the project. Elsewhere it asks.
- It always asks before it writes what runs by itself: hooks of Git, `.iv.lua`, iv's own settings, and settings of agents. A file that changes takes away the trust of `:trust`, as today.
- What an agent calls itself, and the title of a tool call, are words of the agent. iv shows the real path and the whole command next to them.
- iv never answers a permission by itself. "Always" is a choice that the agent offers and keeps.
- No agent is set up at first, and iv installs none. `iv.opt.agents` says which program to start.

## In which order

1. **`:review` with Git.** Rows that are only shown, for the old lines, and excerpts that are changes instead of places. No protocol. This already is useful with any agent in
   `:terminal`.
2. **"I have seen this",** with copies of iv's own. `iv ctl review` can open it, so that an agent ends its work with "please look".
3. **The Agent Client Protocol:** start an agent, a conversation in a window, reading and writing buffers, permissions.
4. Maybe the list of `iv ctl diff` becomes such a text too. A list is fine for one file, and a program that waits needs an end, which a review doesn't have.

After step 1 we should use it for some weeks. If everybody is happy with agents in `:terminal`, step 3 is worth less than it looks now.

## What the code needs

- `iv/excerpts/` opens **places** and some lines around each. A review needs **changes**: a range of lines, and the old lines that were there. This is the main work, together with what happens when a
  change grows or goes away while somebody types.
- `view/excerpts.blood` draws rows that aren't in the text, for the names of files. Old lines are more of those.
- `plugins/git_signs` knows how to get the last commit's text of a file. It would have to give that to the core, or the review becomes a plugin, if the plugin API is enough.
- `workers/agents/` would start agents, as `workers/servers/` starts language servers. Nothing in the editor waits for them.

## Open questions

- Files that are new, deleted or renamed: a new file is one large change. A deleted one needs a row that says so, and `:takeback` has to make it again.
- A change of 5,000 lines, such as a lock file. Folded at first, with the number of its lines?
- Images and other files that aren't text: only their names.
