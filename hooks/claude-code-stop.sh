#!/bin/sh
# Claude Code Stop hook: audit working-tree diff when Claude finishes.
# Add to .claude/settings.json (see hooks/README.md). Exit 2 blocks stop
# and shows the report to Claude/user. Bypass: SILENTDIFF_SKIP=1
[ "$SILENTDIFF_SKIP" = "1" ] && exit 0
ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || exit 0
cd "$ROOT" || exit 0
git diff HEAD | python3 "$ROOT/silentdiff.py" --task "${SILENTDIFF_TASK:-agent session}"
