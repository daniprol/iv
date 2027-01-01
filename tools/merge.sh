#!/bin/sh
# Merges the pull request of this branch, after checking it together with what is on main now:
#     tools/merge.sh 12
# Two changes can be fine alone and broken together. CI has only seen this one with main as it was then. Running CI
# again each time would take so long that somebody else merges first, so this runs tools/check.sh here instead.
#
# A pull request becomes one commit. One that joins several others keeps all their commits, so that GitHub shows each of them
# as merged too. docs/plan.md, under G, says how to join them:
#     tools/merge.sh 12 --joined
set -eu
cd "$(dirname "$0")/.."
repository=repos/daniprol/iv
number=${1:?"Which pull request? For example: tools/merge.sh 12"}
case "${2:-}" in
    "") method=squash ;;
    --joined) method=merge ;;
    *) echo "There is no option $2. Did you mean --joined?" >&2; exit 1 ;;
esac
fail() { echo "Not merged. $1" >&2; exit 1; }

[ -z "$(git status --porcelain)" ] || fail "There are changes that aren't committed."
head=$(gh api "$repository/pulls/$number" -q .head.sha)
[ "$(git rev-parse HEAD)" = "$head" ] || fail "This folder isn't at the last commit of pull request $number. Push or pull first."

checks=$(gh api "$repository/commits/$head/check-runs?per_page=100" -q '.check_runs[] | .name + ": " + (.conclusion // "still running")')
echo "$checks"
echo "$checks" | grep -q '^check ' || fail "CI hasn't looked at it yet."
if echo "$checks" | grep -Ev ': (success|skipped|neutral)$' >/dev/null; then fail "CI has to be green first."; fi

checked=$head
for attempt in 1 2 3 4 5; do
    git fetch -q origin main
    if git merge-base --is-ancestor origin/main HEAD; then break; fi
    echo "== with main as it is now: $(git log -1 --format='%h, %s' origin/main)"
    git merge -q --no-edit origin/main || fail "Solve the conflicts, commit, push, and wait for CI."
    tools/check.sh || fail "It doesn't work together with main. Repair it, push, and wait for CI."
    checked=$(git rev-parse HEAD)
done
git merge-base --is-ancestor origin/main "$checked" || fail "Main changed $attempt times in between. Try again."

[ "$checked" = "$head" ] || git push -q origin "HEAD:$(gh api "$repository/pulls/$number" -q .head.ref)"
title=$(gh api "$repository/pulls/$number" -q .title)
if [ "$method" = merge ]; then
    # One line for each pull request in it.
    text=$(git log --reverse --merges --format=%s origin/main..HEAD | grep '^Merge pull request #' | sort -u)
else
    # The text of the first commit describes the change. Later ones are mostly repairs.
    text=$(git log -1 --format=%b "$(git log --reverse --no-merges --format=%H origin/main..HEAD | head -n 1)")
fi
# GitHub needs a moment after a push, until it knows the new commit.
for attempt in 1 2 3 4 5 6; do
    if gh api -X PUT "$repository/pulls/$number/merge" -f merge_method=$method -f sha="$checked" \
        -f commit_title="$title (#$number)" -f commit_message="$text" -q .message; then exit 0; fi
    sleep 3
done
fail "GitHub refused. The reason is above."
