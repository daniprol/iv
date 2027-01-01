#!/usr/bin/env python3
"""Puts the C code of Tree-sitter and of our languages in parser/vendor.

It comes from crates.io, where the authors of each grammar publish what their generator has written. We keep it in
the repository, so that building iv needs no network. Nobody edits it: to use another version, change the list
below and run this again. A wrong checksum stops it.

    tools/fetch_grammars.py            downloads what is missing or has another version
    tools/fetch_grammars.py --check    only says whether parser/vendor fits the list
"""
import hashlib
import io
import pathlib
import shutil
import sys
import tarfile
import urllib.request

VENDOR = pathlib.Path(__file__).resolve().parent.parent / "parser" / "vendor"

# Folder, name on crates.io, version, SHA-256 of the download, and which parts of it we need.
SOURCES = [
    ("tree-sitter", "tree-sitter", "0.27.3", "8221f172d73e6d0f86fda99359d832340b3d96fa9e7a16893dd3dba485621efc", ["src", "include"]),
    ("bash", "tree-sitter-bash", "0.25.1", "9e5ec769279cc91b561d3df0d8a5deb26b0ad40d183127f409494d6d8fc53062", ["src"]),
    ("blood", "tree-sitter-blood", "0.0.2", "a1d9f3a044ba17058404fc8b7e739ce8c4ca044f5625a3a2b68a77bfeaba72b6", ["src"]),
    ("c", "tree-sitter-c", "0.24.2", "a9b2eb57a55fed6b00812912e730b7a275cf4fe98bfd6a5d76263d4438371728", ["src"]),
    ("cmake", "tree-sitter-cmake", "0.7.8", "15db37291d9e3f68d7a8d4d1d1277ec502865d4ab805378ecc41dd31b915e1c2", ["src"]),
    ("cpp", "tree-sitter-cpp", "0.23.4", "df2196ea9d47b4ab4a31b9297eaa5a5d19a0b121dceb9f118f6790ad0ab94743", ["src"]),
    ("css", "tree-sitter-css", "0.25.0", "a5cbc5e18f29a2c6d6435891f42569525cf95435a3e01c2f1947abcde178686f", ["src"]),
    ("diff", "tree-sitter-diff", "0.1.0", "dfe1e5ca280a65dfe5ba4205c1bcc84edf486464fed315db53dee6da9a335889", ["src"]),
    ("dockerfile", "tree-sitter-containerfile", "0.9.2", "f4811d55a5a2c32bb024b441c32b7417c3ec1af1a080a25fa20d321627b65a2b", ["src"]),
    ("fish", "tree-sitter-fish", "3.6.0", "014e3b299f251e9c2e372e3b5e1b0323ef21196e9aa2e90a5bc1f6130cbe8b18", ["src"]),
    ("go", "tree-sitter-go", "0.25.0", "c8560a4d2f835cc0d4d2c2e03cbd0dde2f6114b43bc491164238d333e28b16ea", ["src"]),
    ("graphql", "tree-sitter-graphql", "0.3.1", "d2a840845c86b4dee32222bb6f7bd8e41b45aebcc22d2debfd4c16b83bd675c7", ["src"]),
    ("hcl", "tree-sitter-hcl", "2.0.0", "46eb1b1b477dd7812c2277817d90e846072b46c115a0acc69f962a74c670b670", ["src"]),
    ("html", "tree-sitter-html", "0.23.2", "261b708e5d92061ede329babaaa427b819329a9d427a1d710abb0f67bbef63ee", ["src"]),
    ("ini", "tree-sitter-ini", "1.4.0", "387f79682cd53b7c0a5777c96e601a02b9965a787984ef86dbb8952bdab2d62f", ["src"]),
    ("java", "tree-sitter-java", "0.23.5", "0aa6cbcdc8c679b214e616fd3300da67da0e492e066df01bcf5a5921a71e90d6", ["src"]),
    ("javascript", "tree-sitter-javascript", "0.25.0", "68204f2abc0627a90bdf06e605f5c470aa26fdcb2081ea553a04bdad756693f5", ["src"]),
    ("json", "tree-sitter-json", "0.24.8", "4d727acca406c0020cffc6cf35516764f36c8e3dc4408e5ebe2cb35a947ec471", ["src"]),
    ("just", "tree-sitter-just", "0.2.0", "bd46794f2c270f43d73b2f2c8c256992471f3493c903604da0886df984771920", ["src"]),
    ("lua", "tree-sitter-lua", "0.5.0", "8daaf5f4235188a58603c39760d5fa5d4b920d36a299c934adddae757f32a10c", ["src"]),
    ("make", "tree-sitter-make", "1.1.1", "c5998dc7cbcbdab19fae8aefef982bf2d6544513d8d2e69cc44aec4c63810104", ["src"]),
    ("markdown", "tree-sitter-md", "0.5.4", "8ed661bfe3c264961425f77cd89ad2998bf5d629e71ce8bab1e5d7e940d6246e", ["tree-sitter-markdown/src", "tree-sitter-markdown-inline/src"]),
    ("nix", "tree-sitter-nix", "0.3.0", "4952a9733f3a98f6683a0ccd1035d84ab7a52f7e84eeed58548d86765ad92de3", ["src"]),
    ("php", "tree-sitter-php", "0.26.0", "1fe289445372ee2671ec665866ea497f0677826bc1ab3221923d45a44c6b79b5", ["common", "php/src"]),
    ("proto", "tree-sitter-proto", "0.6.1", "968b11baece8316bb26363c0c2c54900c35b71d4e85e5617dda2687bc4368c2d", ["src"]),
    ("python", "tree-sitter-python", "0.25.0", "6bf85fd39652e740bf60f46f4cda9492c3a9ad75880575bf14960f775cb74a1c", ["src"]),
    ("ruby", "tree-sitter-ruby", "0.23.1", "be0484ea4ef6bb9c575b4fdabde7e31340a8d2dbc7d52b321ac83da703249f95", ["src"]),
    ("rust", "tree-sitter-rust", "0.24.2", "439e577dbe07423ec2582ac62c7531120dbfccfa6e5f92406f93dd271a120e45", ["src"]),
    ("toml", "tree-sitter-toml-ng", "0.7.0", "e9adc2c898ae49730e857d75be403da3f92bb81d8e37a2f918a08dd10de5ebb1", ["src"]),
    ("typescript", "tree-sitter-typescript", "0.23.2", "6c5f76ed8d947a75cc446d5fccd8b602ebf0cde64ccf2ffa434d873d7a575eff", ["common", "typescript/src", "tsx/src"]),
    ("xml", "tree-sitter-xml", "0.7.0", "e670041f591d994f54d597ddcd8f4ebc930e282c4c76a42268743b71f0c8b6b3", ["common", "xml/src"]),
    ("yaml", "tree-sitter-yaml", "0.8.0", "4398ce38cb0547c54f972b4b4fe6ec192d7cf432e838f1a45996c6ee3eb5c214", ["src"]),
    ("zig", "tree-sitter-zig", "2.0.0", "4acbd6b626a5de360508cbfa07ca533e2aa6081e5f7f2de8393bc72ac00705ae", ["src"]),
]

# For the folders whose download has no licence file: the holder of the copyright, as npm or
# crates.io name them for the same version.
AUTHORS = {
    "json": "2014 Max Brunsfeld",
    "ruby": "2016 Rob Rix",
    "cpp": "2014 Max Brunsfeld",
    "html": "2014 Max Brunsfeld",
    "java": "2017 Ayman Nadeem",
    "typescript": "2017 Max Brunsfeld",
    "lua": "Munif Tanjim",
    "toml": "Ika <ikatyang@gmail.com>, Amaan Qureshi <amaanq12@gmail.com>",
    "diff": "Michael Davis",
    "markdown": "MDeiml",
    "make": "Amaan Qureshi <amaanq12@gmail.com>",
    "just": "the authors of https://github.com/casey/tree-sitter-just",
    "xml": "ObserverOfTime <chronobserver@disroot.org>, Amaan Qureshi <amaanq12@gmail.com>",
    "fish": "the authors of https://github.com/ram02z/tree-sitter-fish",
}
MIT = """The MIT License (MIT)

Copyright (c) AUTHOR

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


def wanted(path, parts):
    """C code and licences. Not the description of the grammar, and not the browser's part of the library."""
    if path.startswith("LICENSE"):
        return True
    if "wasm-stdlib/" in path or "/unicode/" in path and not path.endswith((".h", "LICENSE")):
        return False
    return path.endswith((".c", ".h", "/LICENSE")) and any(path.startswith(part + "/") for part in parts)


def add_licence(folder):
    """Some authors forget the licence in what they publish. All of ours use the MIT licence, or bring their own."""
    if not (VENDOR / folder / "LICENSE").exists():
        (VENDOR / folder / "LICENSE").write_text(MIT.replace("AUTHOR", AUTHORS[folder]))


def version_file(folder):
    return VENDOR / folder / "VERSION"


def is_current(folder, crate, version):
    file = version_file(folder)
    return file.exists() and file.read_text() == f"{crate} {version}\n"


def fetch(folder, crate, version, checksum, parts):
    url = f"https://static.crates.io/crates/{crate}/{crate}-{version}.crate"
    request = urllib.request.Request(url, headers={"User-Agent": "iv"})
    data = urllib.request.urlopen(request, timeout=60).read()
    found = hashlib.sha256(data).hexdigest()
    if found != checksum:
        sys.exit(f"{crate} {version} has the checksum {found}, and not {checksum or 'one in the list'}.")
    shutil.rmtree(VENDOR / folder, ignore_errors=True)
    with tarfile.open(fileobj=io.BytesIO(data)) as crate_file:
        for member in crate_file.getmembers():
            path = member.name.partition("/")[2]
            if not member.isfile() or ".." in path or not wanted(path, parts):
                continue
            target = VENDOR / folder / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(crate_file.extractfile(member).read())
    add_licence(folder)
    version_file(folder).write_text(f"{crate} {version}\n")
    print(f"{folder}: {crate} {version}")


def main():
    only_check = sys.argv[1:] == ["--check"]
    missing = [source for source in SOURCES if not is_current(*source[:3])]
    if only_check and missing:
        sys.exit("Run tools/fetch_grammars.py for: " + ", ".join(source[0] for source in missing))
    for source in missing:
        fetch(*source)


if __name__ == "__main__":
    main()
