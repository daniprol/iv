# How fast a window opens

Measured on 1 January 2027 with Blood 0.0.30, before there was anything to draw. The question was whether a window of Blood's package `ui` can open
fast enough, and what takes the time.

**The short answer:** 100 to 200 ms from the start of the program until the first picture is handed to the system. Nearly all of that is the system and the
graphics library getting ready. iv itself adds about 6 ms, settings and file included.

## The numbers

Milliseconds from the start of the program until the first picture was handed over. The median of 20 runs, and the first run of all, when nothing was in
memory yet.

| Where | Median | First run |
|:--|--:|--:|
| macOS 15, CI machine, three rounds | 98 to 125 | 600 to 720 |
| macOS 26, CI machine, three rounds | 180 to 307 | 790 to 1,080 |
| Linux, Wayland, no graphics card | 180 | 170 to 300 |
| Linux, X11, no graphics card | 199 | 560 |

The workflow "window" measures it again whenever the window changes, next to an empty window, so that only what iv adds counts. The time in which the system opens the window is left out, because it changes by 10 ms from one start to the next. To do it yourself, which takes half a minute:

```sh
blood build app_window.main --release -o target/iv-window
blood build window_bench.main --release -o target/window_bench
python3 bench/window.py target/iv-window target/window_bench
```

On Linux, `tools/build_linux_window.sh target/iv-window target/window_bench` builds both.

## What iv adds, and how long a key takes

Linux, X11, no graphics card, 4 processors. The file for keys and scrolling has 1 MB, and the window 200 columns and 60 rows.

| What | ms | Limit |
|:--|--:|--:|
| Opening: what iv adds to an empty window, with settings and a small file | 3.4 | 10 |
| A key: the work of iv until the picture is handed over, 99 of 100 | 1.5 | 4 |
| A step of scrolling, the same | 1.8 | 4 |
| A step in the help, with proportional letters, the same | 2.3 | 4 |
| Opening a page of the help, the same | 4.6 | 16 |
| Work in 3 seconds without a key | 0 | 20 |

Until the picture is really done, a key takes 17 ms here, because the processor has to do the work of a graphics card. So this says nothing about a real computer.

## How far to trust them

- **No real computer yet.** The macOS numbers come from virtual machines with three cores, and the same machine type gave 180 ms in one round and 307 in the next. On
  Linux there was no graphics card, so the processor did its work. A real computer should be faster. That is a guess until somebody runs the program there.
- **"Handed over" isn't "visible".** The system shows a picture when the screen is next ready, up to 17 ms later on a screen with 60 pictures per second. An animation of
  the system when a window opens comes on top.

## What takes the time

**macOS 15,** one typical run of 80 ms:

| Step | ms |
|:--|--:|
| The system starts the program and sets up its application (`sharedApplication`) | 27 |
| The menu, and the end of that setup (`finishLaunching`) | 20 |
| The graphics card, and the window itself | 30 |
| Font, drawing, first picture | 5 |

Blood already ships finished shaders for macOS and prepares only what the first picture needs. What is left belongs to Apple's libraries, and every program with a window
pays for it.

**Linux,** one run of 180 ms on Wayland:

| Step | ms |
|:--|--:|
| The graphics library looks for drivers (`wgpuCreateInstance`) | 56 |
| It prepares seven ways of drawing, one after the other (`wgpuDeviceCreateRenderPipeline`) | 54 |
| The first picture | 24 |
| The device and the shaders | 18 |
| The rest: the window, font, drawing | 28 |

Here there is something to gain. The library also starts the drivers for OpenGL, which `ui` never uses. `tools/build_linux_window.sh` turns that off, which
saves 9 ms of 165 here. Text and boxes need two of the seven ways of drawing; the others could wait until something uses them, as on macOS. That is a change to Blood's `ui`.

## What we do with it

- **The limit** in [rfc.md](rfc.md#speed) is for what iv adds to an empty window, because only that is ours: 10 ms.
- **No window that waits in the background,** for now. It would save these 100 ms, and cost memory, and a program that runs all the time. If a real Mac needs
  more than 150 ms, we look at it again.
- **Drawing is fast enough.** After a key, iv needs 0.25 ms to make the picture of a page of code, and 1.9 ms for a page of Japanese. Painting it took 10 ms without a
  graphics card.
