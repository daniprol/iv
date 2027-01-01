#!/usr/bin/env python3
"""Puts the pages of docs/help into the program.

Blood can't put a file into a program yet. So this writes each page as a Blood file with one text in it. The files
are in the repository, so that a fresh clone builds. Tests in tests/help check the pages themselves, such as their links.

    tools/help/make_pages.py            writes iv/help/pages again
    tools/help/make_pages.py --check    only says whether it is up to date
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
PAGES = ROOT / "docs" / "help"
OUTPUT = ROOT / "iv" / "help" / "pages"


def raw_text(source: str) -> str:
    """A text of Blood that needs no backslashes: between as many `#` as it takes."""
    hashes = "#"
    while '"' + hashes in source:
        hashes += "#"
    return f'r{hashes}"{source}"{hashes}'


def make_files() -> dict[str, str]:
    files = {}
    names = []
    for page in sorted(PAGES.rglob("*.md")):
        path = page.relative_to(PAGES).as_posix()
        name = path.removesuffix(".md").replace("/", "_").replace("-", "_")
        names.append((path, name.upper()))
        files[name.lower() + ".blood"] = (
            f"/// Made from docs/help/{path} by tools/help/make_pages.py. Change that file, not this one.\n"
            f"namespace iv\n\npriv const {name.upper()}: str = {raw_text(page.read_text())}\n"
        )
    lines = [f'    HelpSource {{ path: "{path}", source: {name} }}\n' for path, name in names]
    files["all.blood"] = (
        "/// Made by tools/help/make_pages.py.\nnamespace iv\n\n"
        "/// A page as somebody wrote it, in Markdown.\npriv struct HelpSource { path: str, source: str }\n\n"
        f"priv fn help_sources() -> Vec<HelpSource> {{ [\n{''.join(lines)}] }}\n"
    )
    return files


def main() -> None:
    files = make_files()
    old = {file.name: file.read_text() for file in OUTPUT.glob("*.blood")}
    if old == files:
        return
    if "--check" in sys.argv:
        sys.exit("iv/help/pages is out of date. Run tools/help/make_pages.py")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name in old.keys() - files.keys():
        (OUTPUT / name).unlink()
    for name, text in files.items():
        (OUTPUT / name).write_text(text)


if __name__ == "__main__":
    main()
