#!/usr/bin/env bash
# Install or upgrade every plugin of the bb-claude-plugins marketplace in ~/.claude (user scope)
# to the latest version on GitHub (belaboros/bb-claude-plugins, default branch).
#
# Usage: ./upgrade-to-latest-bb-claude-plugins.sh
# Restart Claude Code (or run /reload-plugins) afterwards to load the new versions.
set -euo pipefail

MARKETPLACE="bb-claude-plugins"
REPO="belaboros/bb-claude-plugins"

command -v claude >/dev/null || { echo "error: 'claude' CLI not found on PATH" >&2; exit 1; }
command -v python3 >/dev/null || { echo "error: python3 not found on PATH" >&2; exit 1; }

# 1. Make sure the marketplace is known at user level, then pull its latest catalog from GitHub.
if claude plugin marketplace list --json | python3 -c '
import json, sys
sys.exit(0 if any(m.get("name") == sys.argv[1] for m in json.load(sys.stdin)) else 1)
' "$MARKETPLACE"; then
  echo "==> Updating marketplace $MARKETPLACE"
  claude plugin marketplace update "$MARKETPLACE"
else
  echo "==> Adding marketplace $MARKETPLACE from github.com/$REPO"
  claude plugin marketplace add "$REPO" --scope user
fi

# 2. Read the plugin list from the refreshed marketplace checkout.
location=$(claude plugin marketplace list --json | python3 -c '
import json, sys
print(next(m["installLocation"] for m in json.load(sys.stdin) if m.get("name") == sys.argv[1]))
' "$MARKETPLACE")
plugins=$(python3 -c '
import json, sys
for p in json.load(open(sys.argv[1]))["plugins"]:
    print(p["name"])
' "$location/.claude-plugin/marketplace.json")

# 3. Plugins already installed at user scope get updated; the rest get installed.
installed=$(claude plugin list --json | python3 -c '
import json, sys
for p in json.load(sys.stdin):
    if p.get("scope") == "user":
        print(p["id"])
')

failed=0
for name in $plugins; do
  id="$name@$MARKETPLACE"
  if grep -qxF "$id" <<<"$installed"; then
    echo "==> Updating $id"
    claude plugin update "$id" --scope user || failed=1
  else
    echo "==> Installing $id"
    claude plugin install "$id" --scope user || failed=1
  fi
done

echo
claude plugin list --json | python3 -c '
import json, sys
for p in json.load(sys.stdin):
    if p["id"].endswith("@" + sys.argv[1]) and p.get("scope") == "user":
        state = "enabled" if p.get("enabled") else "disabled"
        print("  %-45s %-10s %s" % (p["id"], p.get("version", "?"), state))
' "$MARKETPLACE"

if [ "$failed" -ne 0 ]; then
  echo "Some plugins failed to install or update; see the messages above." >&2
  exit 1
fi
echo "Done. Restart Claude Code (or run /reload-plugins) to load the new versions."
