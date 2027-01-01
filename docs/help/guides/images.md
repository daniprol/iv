<!-- search: image, picture, photo, png, jpg, jpeg, gif, webp, tiff, bmp, qoi, icon, zoom, pan, transparent, exif, binary -->
# Images

Open an image like any other file, and iv shows it. First you see all of it. Then you can zoom in and move around.

| Keys | Do |
|:--|:--|
| `+`, `-` | Zoom in and out |
| `0` | Shows all of the image |
| `1` to `9` | 100 % to 900 % |
| `h` `j` `k` `l` or the arrows | Move a little |
| `Ctrl-D`, `Ctrl-U` | Move down and up by half a window |
| `Ctrl-F`, `Ctrl-B` or `Space` | Move by a whole window |
| `gg`, `G` | Go to the top and to the bottom |

With the mouse or a trackpad, scroll to move, or drag the image. `Ctrl` or `Cmd` and the wheel zoom in on the place under the mouse.

At 100 %, each pixel of the image has exactly one on your screen. When you zoom in further, pixels become squares with sharp edges, so you can count them in an icon. Squares in two
greys show where the image is transparent.

Commands and splits work as always: `:vsplit b.png` shows two images side by side, each with its own zoom. When another program writes the image again, iv shows the new one in
the same place.

## In the terminal

In [kitty](https://sw.kovidgoyal.net/kitty) and [Ghostty](https://ghostty.org), iv shows images too, with the same keys and the same mouse. This also works over SSH, but not in
tmux.

Other terminals can't show them, or not well enough. There, iv tells you the format and the size of the image. To see it, type `:desktop photo.jpg`, which opens it in
[a window](window.md).

## What iv can show

PNG, JPEG, WebP, GIF (its first picture), TIFF, BMP and QOI, with up to 67 million pixels. iv looks at the contents of the file, so the name doesn't matter. SVG files open as
text.

iv never changes an image. `:w` has nothing to save, and `:w copy.png` refuses.
