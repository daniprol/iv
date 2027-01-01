#!/bin/sh
# Builds iv for this kind of computer, and packs it in target/release as a download for install.sh.
# The workflow `release` runs it on each system. On Linux it needs the package musl-dev, and Docker.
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
    "Linux x86_64") system=linux-x86_64 ;;
    "Linux aarch64") system=linux-arm64 ;;
    *) echo "There are no downloads for $(uname -s) on $(uname -m)." >&2; exit 1 ;;
esac

if [ "$(uname -s)" = Linux ]; then
    # With musl, everything is inside the program, so it runs on every Linux, old or new. Without BLOOD_CPU=generic, it
    # would need a processor from about 2013 or later.
    BLOOD_CPU=generic blood build app.main --release --target "$(uname -m)-linux-musl" -o "$folder/bin/iv"
    tools/build_linux_window.sh "$folder/bin/iv-window"
    mkdir -p "$folder/share/applications" "$folder/share/icons/hicolor/scalable/apps"
    cp app_window/iv.desktop "$folder/share/applications/"
    cp art/icon.svg "$folder/share/icons/hicolor/scalable/apps/iv.svg"
fi

# The licences of iv, and of what is inside the program.
toolchain=$HOME/.blood/toolchains/v$(sed -n 's/.*toolchain: "\(.*\)".*/\1/p' workspace.blood)
cp LICENSE "$folder/licences/iv.txt"
cp iv/themes/LICENSES.md "$folder/licences/themes.md"
cp "$toolchain/LICENSE" "$folder/licences/blood.txt"
cp "$toolchain/THIRD-PARTY-NOTICES.md" "$folder/licences/blood-third-party.md"
for licence in parser/vendor/*/LICENSE*; do
    cp "$licence" "$folder/licences/$(basename "$(dirname "$licence")")-$(basename "$licence").txt"
done
if [ -f /usr/share/doc/musl-dev/copyright ]; then cp /usr/share/doc/musl-dev/copyright "$folder/licences/musl.txt"; fi

version=$("$folder/bin/iv" --version)
version=${version#iv }
for file in app/package.blood app_window/package.blood app_window/main.blood app_window/Info.plist; do
    grep -qF "$version" "$file" || { echo "iv says that it is version $version, but $file has another number." >&2; exit 1; }
done
archive=iv-$version-$system.tar.gz
cp install.sh "$folder/"
cd "$folder"
set -- bin licences
for more in iv.app share; do
    if [ -d "$more" ]; then set -- "$@" "$more"; fi
done
tar -czf "$archive" "$@"
# macOS has `shasum`, and most of Linux has `sha256sum`.
if command -v sha256sum >/dev/null; then sha256sum "$archive"; else shasum -a 256 "$archive"; fi >checksums.txt
cat checksums.txt
