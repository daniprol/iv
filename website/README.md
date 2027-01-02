# The website

The page on <https://daniprol.github.io/iv/>. It's plain HTML and CSS, and only the button "Try iv here" needs something built: `tools/build_web.sh && cp -r target/web website/try`. To see it, open `index.html` in a browser. `.github/workflows/website.yml` puts it online after each change on `main`.

- **The pictures of iv are text.** They are what iv wrote to a terminal, in the colours of the theme that somebody chooses below the first one.
- **Choices need no JavaScript.** They are radio buttons, and `style.css` shows the picture of the one that is chosen.
- **`themes.css` comes from `iv/themes`.** After a new theme, add its name to the menu in `index.html` and run `website/make_themes.py`.
- **Only show what the newest release can do.** When something from "not in iv yet" gets published, take it out of the last section.
- **"Try iv here" starts the iv of `main`,** not the one of the newest release. [web/](../web/README.md) is what it starts, and `try_button.js` the button. Phones don't get it, because they have no Escape key.
- **The numbers come from [docs/speed.md](../docs/speed.md).** Change both together.
- **Two programs look for mistakes,** before and after publishing: `check_links.py` finds files that are missing, and `try_page.mjs` uses the page in three browsers and opens every link.
- **`pictures/` comes from [art/](../art/README.md),** except `window.webp`, a picture of `iv --window`.

The fonts are Jersey 10 for headings, Hanken Grotesk for text, and JetBrains Mono for everything that iv shows. [Their licence](fonts/LICENSE.txt).
