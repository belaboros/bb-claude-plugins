#!/usr/bin/env bash
# Say whether GitHub accepts direct pushes to a branch. Read-only.
# Usage: direct-push-allowed.sh <branch>
# Prints "yes", "no: <what is required>" or "unknown: <why>".
set -uo pipefail

branch="${1:?usage: direct-push-allowed.sh <branch>}"
api="repos/{owner}/{repo}"

# Classic branch protection. GitHub answers 404 "Branch not protected" if there is none.
classic_known=yes
if classic=$(gh api "$api/branches/$branch/protection" 2>&1); then
  case "$classic" in *'"required_pull_request_reviews"'*) echo "no: a pull request is required"; exit 0 ;; esac
  case "$classic" in *'"required_status_checks"'*) echo "no: status checks are required"; exit 0 ;; esac
else
  case "$classic" in *'Branch not protected'*) ;; *) classic_known=no ;; esac
fi

# Rulesets.
if ! rules=$(gh api "$api/rules/branches/$branch" 2>&1); then
  echo "unknown: $(tail -n 1 <<<"$rules")"; exit 0
fi
if grep -qE '"type": *"pull_request"' <<<"$rules"; then echo "no: a ruleset requires a pull request"; exit 0; fi
if grep -qE '"type": *"required_status_checks"' <<<"$rules"; then echo "no: a ruleset requires status checks"; exit 0; fi

if [ "$classic_known" = yes ]; then echo yes; else echo "unknown: $(tail -n 1 <<<"$classic")"; fi
