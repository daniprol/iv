#!/bin/sh
# Builds iv for this kind of computer, and packs it in target/release as a download for install.sh.
# The workflow `release` runs it on each system. On Linux it needs the package musl-dev.
set -eu
cd "$(dirname "$0")/.."

folder=target/release
rm -rf "$folder"
mkdir -p "$folder/bin" "$folder/licences"

case "$(uname -s) $(uname -m)" in
    "Darwin arm64")
        system=macos-arm64
        blood build app.main --release -o "$folder/bin/iv"
        blood build app_window.main --release -o target/iv-window
        tools/make_app.sh target/iv-window "$folder"
        # Not a link, because macOS would not see that the program belongs to the app.
        cat >"$folder/bin/iv-window" <<'SCRIPT'
#!/bin/sh
exec "$HOME/Applications/iv.app/Contents/MacOS/iv-window" "$@"
SCRIPT
        chmod +x "$folder/bin/iv-window" ;;
    # With musl, everything is inside the program, so it runs on every Linux, old or new. Without BLOOD_CPU=generic, it
    # would need a processor from about 2013 or later. There is no iv-window: it needs libraries that few computers have.
    "Linux x86_64")
        system=linux-x86_64
        BLOOD_CPU=generic blood build app.main --release --target x86_64-linux-musl -o "$folder/bin/iv" ;;
    "Linux aarch64")
        system=linux-arm64
        BLOOD_CPU=generic blood build app.main --release --target aarch64-linux-musl -o "$folder/bin/iv" ;;
    *) echo "There are no downloads for $(uname -s) on $(uname -m)." >&2; exit 1 ;;
esac

# The licences of iv, and of what is inside the program.
toolchain=$HOME/.blood/toolchains/v$(sed -n 's/.*toolchain: "\(.*\)".*/\1/p' workspace.blood)
cp LICENSE "$folder/licences/iv.txt"
cp iv/themes/LICENSES.md "$folder/licences/themes.md"
cp "$toolchain/LICENSE" "$folder/licences/blood.txt"
cp "$toolchain/THIRD-PARTY-NOTICES.md" "$folder/licences/blood-third-party.md"
if [ -f /usr/share/doc/musl-dev/copyright ]; then cp /usr/share/doc/musl-dev/copyright "$folder/licences/musl.txt"; fi

version=$("$folder/bin/iv" --version)
version=${version#iv }
archive=iv-$version-$system.tar.gz
cp install.sh "$folder/"
cd "$folder"
set -- bin licences
if [ -d iv.app ]; then set -- "$@" iv.app; fi
tar -czf "$archive" "$@"
# macOS has `shasum`, and most of Linux has `sha256sum`.
if command -v sha256sum >/dev/null; then sha256sum "$archive"; else shasum -a 256 "$archive"; fi >checksums.txt
cat checksums.txt
