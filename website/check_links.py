#!/usr/bin/env python3
"""Says which links and pictures of index.html lead nowhere: files, places on the page, and files of this repository on GitHub.
Links to the docs work only after tools/help/make_website.py.

    website/check_links.py
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ON_GITHUB = "https://github.com/daniprol/iv/blob/main/"
ONLINE = "https://daniprol.github.io/iv/"

page = (HERE / "index.html").read_text()
style = (HERE / "style.css").read_text()
links = re.findall(r'(?:href|src)="([^"]+)"', page) + re.findall(r'content="(https://[^"]+)"', page) + re.findall(r"url\(([^)]+)\)", style)

broken = []
for link in links:
    if link.startswith("#"):
        exists = f'id="{link[1:]}"' in page
    elif link.startswith(ON_GITHUB):
        exists = (ROOT / link.removeprefix(ON_GITHUB)).is_file()
    elif link.startswith(ONLINE):
        exists = (HERE / (link.removeprefix(ONLINE) or "index.html")).is_file()
    elif link.startswith("https://"):
        continue
    else:
        file = HERE / link
        exists = file.is_file() or (file / "index.html").is_file()
    if not exists:
        broken.append(link)

print(f"{len(links)} links, {len(broken)} broken")
if broken:
    sys.exit("\n".join(broken))
