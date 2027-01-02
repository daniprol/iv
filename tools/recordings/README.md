# The animations of the README

`art/readme/code.gif` and `art/readme/git.gif` are recordings of the real iv. After a change to how iv looks, build iv and make them again:

```sh
~/.blood/bin/blood build app.main --release -o target/iv
tools/recordings/make.sh
```

- `code.py` and `git.py` are what somebody types, with the words above it. They stop if iv doesn't show what they wait for.
- `project.py` makes the small project that they work in.
- `recording.py` runs iv in a terminal of our own and notes when it writes what.
- `draw.js` draws that with xterm.js, and ffmpeg makes the GIF.
