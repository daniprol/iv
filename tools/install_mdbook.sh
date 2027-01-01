#!/bin/sh
# Downloads mdBook, which makes the website of the docs, to target/mdbook. Does nothing if it is there already.
set -eu
cd "$(dirname "$0")/.."
version=0.5.4
case "$(uname -s) $(uname -m)" in
    "Linux x86_64") system=x86_64-unknown-linux-musl sum=5222beabd3e37dc5be0d18ff99b79058469354db5c220153a1b92db5ba12be89 ;;
    "Linux aarch64") system=aarch64-unknown-linux-musl sum=753e5c5c363ee8a56972344dcf91466f005a51db84a7aeffe427ae3ef83d6d44 ;;
    "Darwin arm64") system=aarch64-apple-darwin sum=03e8a6d8b13a2971e0b3280affd03b388373c1485e26f73407c3a76b0b1838df ;;
    *) echo "There is no mdBook for this system. See https://rust-lang.github.io/mdBook/guide/installation.html" >&2; exit 1 ;;
esac
if [ "$(target/mdbook --version 2>/dev/null)" = "mdbook v$version" ]; then exit; fi
mkdir -p target
download=$(mktemp)
trap 'rm -f "$download"' EXIT
curl -fsSL "https://github.com/rust-lang/mdBook/releases/download/v$version/mdbook-v$version-$system.tar.gz" -o "$download"
if command -v sha256sum >/dev/null; then found=$(sha256sum "$download"); else found=$(shasum -a 256 "$download"); fi
[ "${found%% *}" = "$sum" ] || { echo "The download of mdBook isn't what it should be." >&2; exit 1; }
tar -xzf "$download" -C target mdbook
