#!/bin/sh
# Says if iv got slower. Compares this folder with a commit, which is main if you don't name one:
#     tools/compare_speed.sh [commit] [--may-be-slower]
# With the second one, it only has to be within the limits.
# CI runs it for each pull request. What "too slow" means is in bench/program.py.
set -eu
cd "$(dirname "$0")/.."
commit=$(git rev-parse --verify --quiet "${1:-origin/main}^{commit}") || { echo "There is no commit ${1:-origin/main}." >&2; exit 1; }

# The other iv is built in a folder of its own, without touching this one.
other=$(mktemp -d)
trap 'rm -rf "$other"' EXIT
git archive "$commit" | tar -x -C "$other"
(cd "$other" && mkdir -p target && blood build app.main --release -o target/iv >/dev/null)
blood build app.main --release -o target/iv >/dev/null

echo "Compared with $(git log -1 --format='%h, %s' "$commit")"
echo
# Blood makes the same program from the same code. So after a change of the docs there is nothing to measure.
if cmp -s target/iv "$other/target/iv"; then
    echo "Both are the same program."
else
    python3 bench/program.py target/iv "$other/target/iv" ${2:+"$2"}
fi
