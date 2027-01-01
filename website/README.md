# The website

The page on <https://daniprol.github.io/iv/>. It's plain HTML and CSS, without anything to build. To see it, open `index.html` in a browser. `.github/workflows/website.yml` puts it online after each change on `main`.

- **The pictures of iv are text.** They are what iv wrote to a terminal, in the colours of the theme that somebody chooses below the first one.
- **`themes.css` comes from `iv/themes`.** After a new theme, add its name to the menu in `index.html` and run `website/make_themes.py`.
- **Only show what the newest release can do.** When something from "not in iv yet" gets published, take it out of the last section.
- **The numbers come from [docs/speed.md](../docs/speed.md).** Change both together.
- **`check_links.py`** finds links that lead nowhere.
- `scene.webp`, `bat.webp` and `icon.svg` come from [art/](../art/README.md).

The fonts are Jersey 10 for headings, Hanken Grotesk for text, and JetBrains Mono for everything that iv shows. [Their licence](fonts/LICENSE.txt).
