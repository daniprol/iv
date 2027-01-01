# How fast iv is

NUMBERS

## What we measure

- **Start:** from the moment when the program starts until the text of the file is on the screen. The file has 20 lines. Each editor has settings with
  line numbers and one key of our own. Each has run before, so its files are in memory. The first start after turning on the computer takes
  longer.
- **Start until a letter can be typed:** we press `i` and a letter at once, and wait until the letter is on the screen.
- **Key to letter:** the time from a key until its letter is on the screen, for 1,000 keys at the start of the file.
- **Memory:** the most that the program had at any time. Programs that it starts don't count.

iv, Neovim and Helix run in a terminal that we wrote for this. It has no window, answers questions like a real one, and notes when the text
arrives.

## What to keep in mind

- **iv does less today.** Neovim and Helix start with colours for many languages, and much else that iv doesn't have yet. We measure again when iv
  has it.
- **Zed has a window,** and we wait until the pixels are on the screen. For the others, the work of the terminal is missing. Zed also runs without a
  graphics card here, and draws 60 pictures a second, so a key waits about 8 ms for the next one. On your computer it will be faster. Compare Zed with iv's own window, once we
  measure that.
- **It's a shared computer.** Small differences mean nothing, large ones do.

## Measure it yourself

`bench/editors.py` measures iv, Neovim and Helix, and `bench/zed.py` measures Zed. `.github/workflows/editors.yml` shows how to get them all, and runs
on GitHub's computers when somebody starts it.

iv's own limits are in [rfc.md](rfc.md#speed). Each pull request is compared with `main`, and one that makes iv slower doesn't get merged.
