#!/bin/sh
# Everything that has to pass before a change goes to main. CI runs the same.
set -eu
cd "$(dirname "$0")/.."

echo "== types, style, tests"
blood check
blood lint
blood test

echo "== walls between the packages"
fail() { echo "$1" >&2; exit 1; }
manifests=$(git ls-files --cached --others --exclude-standard '*package.blood' | grep -v '^\.claude/')
for manifest in $manifests; do
    grep -q 'caps:' "$manifest" || fail "$manifest has no caps, so the package may touch everything."
done
for package in edit patterns vim iv view rpc lsp script plugins/git_tools; do
    grep -Eq '^ *caps: \[\]|^Package \{.* caps: \[\]' "$package/package.blood" || fail "The package $package must have caps: []."
done
# shellcheck disable=SC2086 # One word for each manifest.
if grep -l 'name: "luna"' $manifests | grep -v '^script/'; then fail "Only script may use luna."; fi
# shellcheck disable=SC2086
if grep -l 'c_sources' $manifests | grep -Ev '^(parser|desktop)/'; then fail "Only parser and desktop may have C code."; fi
if blood map --sig 'script.*' | grep 'pub .*luna\.'; then fail "Nobody outside script may see a type of luna."; fi
if git grep --untracked -n 'luna\.' -- 'script/*.blood' ':!script/lua' ':!script/package.blood'; then fail "Only script/lua may use luna."; fi
if git grep --untracked -n 'std\.Unsafe' -- '*.blood' ':!.claude'; then fail "No std.Unsafe."; fi

tools/fetch_grammars.py --check
tools/help/make_pages.py --check

echo "== the window"
# On Linux it needs a library that most computers don't have: docs/help/guides/window.md. The checks above read its code there.
if [ "$(uname)" = Darwin ]; then blood build app_window.main --release -o target/iv-window; fi

echo "== the whole program"
blood build app.main --release -o target/iv
python3 tests/tools/screen_tests.py
python3 tests/whole/run.py target/iv
