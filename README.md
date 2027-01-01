# SilentDiff MVP

Audit an AI coding-agent session before you merge: silent file/feature deletions,
removed safety directives in CLAUDE.md/AGENTS.md, destructive commands
(unquoted `rm -rf $VAR`, force push, worktree removal), exposed secrets,
scope creep, and unverified "tests pass" claims. Local-only, stdlib-only.

## Run
```bash
python3 silentdiff.py --demo
git diff HEAD | python3 silentdiff.py --task "Refactor login validation only"
python3 silentdiff.py --task "..." --diff session.diff --log transcript.txt
```
Exit code 2 = STOP, do not merge yet (usable as a pre-merge / CI gate).

## Pricing hypothesis
Free CLI audit · $12/mo solo (hooks for Claude Code/Codex/Cursor, history) ·
$19/dev/mo team (policy packs, Slack alerts, audit trail). Comparable guardrail
kits sell at $12–$49 one-time and $19/dev/mo (Dec 2026 listings).

## Limits
Pattern matching, not a sandbox: encoded/generated destructive code can evade it.
It audits after the session; pair with backups, branch protection, and hooks.
