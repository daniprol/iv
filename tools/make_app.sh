#!/bin/sh
# Makes the app for macOS, `iv.app`, out of the program `iv-window`. macOS shows an icon only for apps, not for bare programs.
#
#     tools/make_app.sh target/iv-window target
set -eu

program=$1
app=$2/iv.app
project=$(cd "$(dirname "$0")/.." && pwd)

rm -rf "$app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
cp "$program" "$app/Contents/MacOS/iv-window"
cp "$project/app_window/Info.plist" "$app/Contents/Info.plist"

# One picture for each size that macOS asks for. `@2x` is for sharp screens, with twice as many pixels.
pictures=$(mktemp -d)/iv.iconset
mkdir "$pictures"
for size in 16 32 128 256 512; do
    sips -z $size $size "$project/art/icon.png" --out "$pictures/icon_${size}x$size.png" > /dev/null
    sips -z $((size * 2)) $((size * 2)) "$project/art/icon.png" --out "$pictures/icon_${size}x$size@2x.png" > /dev/null
done
iconutil --convert icns "$pictures" --output "$app/Contents/Resources/iv.icns"
rm -r "$(dirname "$pictures")"

# macOS on Apple silicon runs only signed programs. `-` is a signature without a name.
codesign --force --sign - "$app"
echo "$app"
