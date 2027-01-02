# How fast iv is

Measured on 2 January 2027 on one of GitHub's computers, with 4 cores of an AMD EPYC 7763 and Ubuntu 24.04. Each number is the middle one of many runs.

| | iv 0.0.5 | Neovim 0.13.0 | Helix 25.07.1 | Zed 1.33.0, in a window |
|:--|--:|--:|--:|--:|
| Start, small file | **4.4 ms** | 22.0 ms | 19.7 ms | 306.1 ms |
| Start, file of 100 MB | **4.9 ms** | 189.6 ms | 121.9 ms | 640.2 ms |
| Start until a letter can be typed, file of 100 MB | **92.7 ms** | 190.7 ms | 122.9 ms | not measured |
| Key to letter, file of 1 MB | 0.4 ms | **0.3 ms** | 0.4 ms | 15.7 ms |
| Key to letter, the slowest of 100 | 0.4 ms | 0.4 ms | 0.5 ms | 26.7 ms |
| Memory, small file | **13.7 MB** | 16.7 MB | 18.2 MB | 308.7 MB |

iv starts more than four times as fast as Neovim and Helix. A good part of its time is what the system needs to start any program. While typing, iv
and Neovim are equally fast, and nobody can feel the difference to Helix.

GitHub has computers of different speeds, so only compare numbers from the same table. We measured eight times, and iv opened the small file in 2.6 to
4.5 ms. The table is from a slower kind than the one for 0.0.4, where all three needed less time. On the fastest kind, an Intel Xeon 6975P-C, iv 0.0.5
took 2.6 ms at best, as 0.0.4 did.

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

- **iv does less today.** Neovim and Helix have much that iv doesn't have yet. We measure again as it grows.
- **Zed has a window,** and we wait until the pixels are on the screen. For the others, the work of the terminal is missing. Zed also runs without a
  graphics card here, so on your computer it will be faster. It draws 60 pictures a second, and a key waits about 8 ms for the next one. The fair
  comparison is with iv's own window, which we haven't measured like this yet.
- **It's a shared computer.** Small differences mean nothing, large ones do.

## Measure it yourself

`bench/editors.py` measures iv, Neovim and Helix, and `bench/zed.py` measures Zed. `.github/workflows/editors.yml` shows how to get them all, and runs
on GitHub's computers when somebody starts it.

`bench/busy.py` measures iv while it has much to do, such as problems of thousands of files and a program that writes without end.

iv's own limits are in [rfc.md](rfc.md#speed). Each pull request is compared with `main`, and one that makes iv slower doesn't get merged.
