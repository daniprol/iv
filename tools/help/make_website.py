#!/usr/bin/env python3
"""Makes the docs for the website with mdBook: the pages of docs/help, and the reference that iv writes itself.

    tools/install_mdbook.sh
    tools/help/make_website.py             puts them into website/docs
    python3 -m http.server -d website      shows them at http://127.0.0.1:8000/docs/

Afterwards it looks at every link, and fails if one leads nowhere.
"""
import html
import html.parser
import os
import pathlib
import posixpath
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
PAGES = ROOT / "docs" / "help"
BOOK = ROOT / "target" / "book"
SOURCE = BOOK / "src"
OUTPUT = ROOT / "website" / "docs"
ON_GITHUB = "https://github.com/daniprol/iv/blob/main/"
ABOUT_VERSIONS = """
> [!NOTE]
> This website describes the newest iv, as it is on `main`. Something here may be missing in the version that you have installed. The help in iv
> always fits your version: press `F1`.
"""


def main() -> None:
    shutil.rmtree(BOOK, ignore_errors=True)
    shutil.copytree(ROOT / "tools" / "help" / "book", BOOK)
    for name in ("icon.svg", "icon.png"):
        shutil.copy(ROOT / "art" / name, BOOK / "theme" / name.replace("icon", "favicon"))
    for page in PAGES.rglob("*.md"):
        write(page.relative_to(PAGES).as_posix(), for_mdbook(page.relative_to(PAGES).as_posix(), page.read_text()))
    shutil.copy(ROOT / "art" / "logo.svg", SOURCE / "logo.svg")
    run("blood", "run", "reference.main", "--", str(SOURCE))
    write("SUMMARY.md", contents())
    (SOURCE / "reference" / "SUMMARY.md").unlink()
    shutil.rmtree(OUTPUT, ignore_errors=True)
    run(str(ROOT / "target" / "mdbook"), "build", str(BOOK), "--dest-dir", str(OUTPUT))
    for page in OUTPUT.rglob("*.html"):
        page.write_text(finished(page.relative_to(OUTPUT).as_posix(), page.read_text()))
    look_at_links()


def run(*command: str) -> None:
    result = subprocess.run(command, cwd=ROOT)
    if result.returncode != 0:
        sys.exit(f"{command[0]} didn't work.")


def write(path: str, text: str) -> None:
    (SOURCE / path).parent.mkdir(parents=True, exist_ok=True)
    (SOURCE / path).write_text(text)


# ---- Before mdBook ----


def for_mdbook(path: str, source: str) -> str:
    """A page as mdBook needs it: what isn't in docs/help is on GitHub, and the words for the search are text that nobody sees."""
    source = source.replace("../../../art/logo.svg", "../logo.svg")

    def whole_link(found: re.Match) -> str:
        target = found[1]
        if "://" in target or target.startswith("#"):
            return found[0]
        whole = posixpath.normpath(posixpath.join("docs/help", posixpath.dirname(path), target))
        return found[0] if whole.startswith("docs/help/") else f"]({ON_GITHUB}{whole})"

    source = re.sub(r"\]\(([^)\s]+)\)", whole_link, source)
    words = re.match(r"<!-- search: (.*?) -->\n", source, re.DOTALL)
    if words:
        # At the end of the first part, so that the results show the text of the page before these words.
        source = source[words.end():]
        first_part = source.find("\n## ")
        place = len(source) if first_part < 0 else first_part
        source = f'{source[:place]}\n<p hidden>{html.escape(words[1])}</p>\n{source[place:]}'
    return source + (ABOUT_VERSIONS if path == "start/welcome.md" else "")


def contents() -> str:
    """SUMMARY.md of docs/help, and below it the reference."""
    guides = (PAGES / "SUMMARY.md").read_text().replace("\n## ", "\n# ")
    reference = (SOURCE / "reference" / "SUMMARY.md").read_text()
    lines = reference.splitlines()
    for i, line in enumerate(lines[:-1]):
        # A group such as "Options" leads to its first page, which mdBook would show twice. So here it is only a name.
        if not line.startswith(" ") and lines[i + 1].startswith(" "):
            lines[i] = re.sub(r"\(.*\)", "()", line)
    return guides + "\n" + "\n".join(lines) + "\n"


# ---- After mdBook ----


def finished(path: str, page: str) -> str:
    """The title leads to the front page, and pages that iv makes have no link for changing them."""
    to_docs = "../" * path.count("/")
    page = page.replace(
        '<h1 class="menu-title">iv</h1>',
        f'<a class="menu-title" href="{to_docs}../" title="The front page"><img src="{to_docs}../pictures/icon.svg" alt="">iv</a>',
    )
    # A short name never breaks at the end of a line, and a long one may.
    page = re.sub(r"<code>([^<]{1,24})</code>", r'<code class="short">\1</code>', page)
    if path == "index.html":
        page = re.sub(r"<main>.*</main>", first_page_links, page, flags=re.DOTALL)
    if path.startswith("reference/"):
        page = re.sub(r'<a href="[^"]*" title="Suggest an edit".*?</a>', "", page, flags=re.DOTALL)
    return page


def first_page_links(main: re.Match) -> str:
    """index.html is a copy of the first page, start/welcome.html, so its links have to start there."""
    return re.sub(
        r'(href|src)="(?![a-z]+:|#)([^"]+)"', lambda link: f'{link[1]}="{posixpath.normpath("start/" + link[2])}"', main[0]
    )


class Links(html.parser.HTMLParser):
    """Where a page leads, and the places on it that a link can name."""

    def __init__(self, page: str) -> None:
        super().__init__()
        self.links: list[str] = []
        self.places: set[str] = set()
        self.feed(page)

    def handle_starttag(self, tag: str, attributes: list[tuple[str, str | None]]) -> None:
        for name, value in attributes:
            if name in ("href", "src") and value:
                self.links.append(value)
            if name == "id" and value:
                self.places.add(value)


def look_at_links() -> None:
    pages = {page: Links(page.read_text()) for page in OUTPUT.rglob("*.html")}
    broken = []
    for page, found in pages.items():
        # For a page that isn't there, GitHub shows 404.html at any address, so its links start at the top.
        for link in found.links:
            if link.startswith(ON_GITHUB):
                if not (ROOT / link.removeprefix(ON_GITHUB).split("#")[0]).exists():
                    broken.append(f"{page.relative_to(OUTPUT)}: {link}")
                continue
            if "://" in link or link.startswith(("data:", "mailto:", "/iv/")):
                continue
            file, _, place = link.partition("#")
            target = pathlib.Path(os.path.normpath(page.parent / file)) if file else page
            if target.is_dir():
                target /= "index.html"
            if not target.exists() or (place and target in pages and place not in pages[target].places):
                broken.append(f"{page.relative_to(OUTPUT)}: {link}")
    if broken:
        sys.exit("These links lead nowhere:\n" + "\n".join(sorted(set(broken))))
    print(f"{len(pages)} pages, and all links work.")


if __name__ == "__main__":
    main()
