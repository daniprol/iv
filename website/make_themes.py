#!/usr/bin/env python3
"""Writes themes.css, with the colours of the themes that come with iv, for the pictures of iv on the page.

    website/make_themes.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
THEMES = HERE.parent / "iv" / "themes"

page = (HERE / "index.html").read_text()
style = (HERE / "style.css").read_text()
names = re.findall(r'<option value="([\w-]+)"', page)
used = set(re.findall(r"var\(--iv-([a-z_]+)\)", style))

themes = {}
for file in sorted(THEMES.glob("*.blood")):
    for name, fields in re.findall(r'\n        name: "([\w-]+)"\n(.*?)\n    }', file.read_text(), re.S):
        themes[name] = re.findall(r"(\w+): 0x([0-9A-F]{6})", fields)

rules = ["/* Made by make_themes.py from iv/themes. Change those files, not this one. */"]
for name in names:
    colours = "; ".join(f"--iv-{field}: #{colour.lower()}" for field, colour in themes[name] if field in used)
    rules.append(f'[data-theme="{name}"] {{ {colours} }}')
(HERE / "themes.css").write_text("\n".join(rules) + "\n")
