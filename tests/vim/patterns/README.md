# The same matches as Neovim

Each case is a pattern and a text. Real Neovim finds all matches with their groups, and iv has to find the same.

- `cases/*.txt`: the cases, for people to write.
- `expected/*.jsonl`: the same cases with Neovim's answers. `judge.sh` writes them, and the test reads only these.
- `judge.lua`: asks Neovim. It calls the C function behind `/`, because no function of Vim says where the groups are.
- `make_random_cases.py`: writes `cases/random.txt`. Where Neovim's two engines find different things, the judge leaves
  the case out.

## Add a case

Write the pattern in a line of its own in one of the files in `cases`. The lines before it say what it's for:

```
text: foo bar\nfoo
\<foo$
around: cursor=8 a=3 v=2-7
\%V.\%>'a
```

- `text:` can have `\n`, `\t`, `\r` and `\e`. It counts for all patterns up to the next `text:`.
- `set:` has options: `set: ignorecase smartcase`.
- `around:` has the cursor, marks, the selection (`v=`, or `V=` for whole lines) and the last replacement
  (`replacement=ab`). All places are positions in the text.

Then run `tests/vim/patterns/judge.sh NAME`, with the name of the file without `.txt`, and look at what is new in
`expected`. The same test checks every text again with a newline at the end, as files have one.

## Different on purpose

None of these are in the cases.

**Characters.** For iv, what looks like one character is one.

- `ca.` finds nothing in `ca̅b`, because `a̅` is not an `a`. `👨` finds nothing in `👨‍👩‍👧`. Neovim finds both.
- Words outside ASCII are the ones that `w` knows in iv. So `\<→` finds an arrow.
- `[[=e=]]` has all letters that are an `e` with accents in Unicode. Neovim has a list of its own.
- `\cß` also finds `ẞ`.

**Groups.**

- A group in a part that failed, or in `\@!`, is empty. Neovim sometimes keeps what it had: for `\(\(foo\)\@<=bar\)` in
  `foobar`, it says that `\1` starts in the line before.
- `\1` also works for text with a newline: `\(a\n\)\1b` finds two lines with an `a` before a `b`. Neovim finds
  nothing.
- `\1` needs its group before it. Neovim allows it if a `\@<=` comes later.

**Repeats.**

- `\(o\|oo\)\@>b` finds `ob` in `oob`, and `\(a*\)\@=\1b` finds `aab`. Neovim finds nothing and
  only `b`.
- If a round of `*` can match nothing, as in `\%(\<b\{-}\)*b`, iv stops after that round. Neovim sometimes finds more.

**Collections.** `[[.a.]-c]` is a range, as from `a` to `c`. In `[a-[:digit:]]` and `[\n-a]`, the `-` is a character.

**Limits.** These are problems with a message: more than 50 brackets inside each other, a group that repeats so often that
the pattern has more than 20 000 steps, and `\%d` with a number that no character has. `~` is one too as long as there is no
last replacement, or if it was empty. And a search that takes too long ends without a match: see `Pattern.next`.

**Not there.** `\z(` and `\z1` are only for syntax files. `\%#=1` chooses an engine in Neovim, and does nothing in iv.
