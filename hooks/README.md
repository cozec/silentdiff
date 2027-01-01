# SilentDiff hooks (free sample)

Auto-run the audit instead of remembering to. Both recipes assume
`silentdiff.py` sits at your repo root. Exit 2 = STOP.

## 1. Git pre-push gate

Blocks `git push` when the unpushed diff scores STOP.

```bash
cp hooks/pre-push .git/hooks/pre-push
chmod +x .git/hooks/pre-push
```

Reviewed it and pushing anyway: `SILENTDIFF_SKIP=1 git push`
Set task text: `SILENTDIFF_TASK="Refactor login only" git push`

## 2. Claude Code Stop hook

Audits the working-tree diff every time Claude finishes a turn.
Exit 2 blocks the stop and surfaces the report.

Copy `hooks/claude-code-stop.sh` into your repo, then add to
`.claude/settings.json`:

```json
{
  "hooks": {
    "Stop": [
      { "hooks": [ { "type": "command",
                     "command": "$CLAUDE_PROJECT_DIR/hooks/claude-code-stop.sh" } ] }
    ]
  }
}
```

Bypass: `SILENTDIFF_SKIP=1 claude`

## Tested

Scratch repo, file deleted + "Never delete user data" removed from CLAUDE.md:
Stop hook → 11/100 STOP, exit 2. Clean tree → exit 0.
Pre-push on the same commit → 11/100 STOP, exit 2; `SILENTDIFF_SKIP=1` → exit 0.

Limits: pattern matching, not a sandbox. Hooks audit the diff they can see —
committed-and-pushed damage and untracked deletions need branch protection
and backups too.
