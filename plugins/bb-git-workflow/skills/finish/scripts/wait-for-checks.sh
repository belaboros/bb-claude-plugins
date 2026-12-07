#!/usr/bin/env bash
# Wait until the checks of the current branch's pull request are done. Read-only.
# Usage: wait-for-checks.sh <commit sha that was pushed>
# Exit:  0 all passed | 1 a check failed or was cancelled | 2 error (gh failed, or the pull request is at
#        another commit) | 3 no checks appeared | 8 not done yet, run again
# One call takes at most MAX_WAIT seconds, so it fits in one foreground command.
set -uo pipefail

sha="${1:?usage: wait-for-checks.sh <commit sha>}"
interval="${INTERVAL:-10}"
max_wait="${MAX_WAIT:-540}"
none_wait="${NONE_WAIT:-120}"   # CI needs some time to register its first check after a push

errfile=$(mktemp) || exit 2
trap 'rm -f "$errfile"' EXIT
passed_before=no
state="nothing read yet"
code=2

while :; do
  if ! head=$(gh pr view --json headRefOid --jq .headRefOid 2>"$errfile"); then
    state="gh pr view failed: $(cat "$errfile")"; code=2; passed_before=no
  elif [ "$head" != "$sha" ]; then
    state="the pull request is at $head, not at $sha"; code=2; passed_before=no
  else
    # gh exits non-zero for pending and failed checks too, so look at the output first.
    checks=$(gh pr checks --json bucket,name,link --jq '.[] | [.bucket, .name, .link] | @tsv' 2>"$errfile") || true
    if [ -n "$checks" ]; then
      if grep -qE '^(fail|cancel)' <<<"$checks"; then printf 'failed\n%s\n' "$checks"; exit 1; fi
      state="$checks"
      if grep -qvE '^(pass|skipping)' <<<"$checks"; then
        code=8; passed_before=no
      else
        # Pass only if it holds twice in a row: a second workflow may register its checks a bit later.
        if [ "$passed_before" = yes ]; then printf 'passed\n%s\n' "$checks"; exit 0; fi
        code=8; passed_before=yes
      fi
    elif [ ! -s "$errfile" ] || grep -qi 'no checks reported' "$errfile"; then
      state="no checks reported"; code=3; passed_before=no
      if [ "$SECONDS" -ge "$none_wait" ]; then echo "$state after ${SECONDS}s"; exit 3; fi
    else
      state="gh pr checks failed: $(cat "$errfile")"; code=2; passed_before=no
    fi
  fi
  # Errors (a short network problem, a pull request lagging behind the push) get as long as missing checks.
  if [ "$code" = 2 ] && [ "$SECONDS" -ge "$none_wait" ]; then echo "$state"; exit 2; fi
  if [ "$SECONDS" -ge "$max_wait" ]; then printf 'not done after %ss\n%s\n' "$SECONDS" "$state"; exit "$code"; fi
  sleep "$interval"
done
