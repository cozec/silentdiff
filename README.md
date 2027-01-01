# SilentDiff MVP

Audit an AI coding-agent session before you merge: silent file/feature deletions,
removed safety directives in CLAUDE.md/AGENTS.md, destructive commands
(unquoted `rm -rf $VAR`, force push, worktree removal), exposed secrets,
scope creep, and unverified "tests pass" claims. Local-only, stdlib-only.

![SilentDiff demo: 0/100 STOP](demo.png)

## Run
```bash
python3 silentdiff.py --demo
git diff HEAD | python3 silentdiff.py --task "Refactor login validation only"
python3 silentdiff.py --task "..." --diff session.diff --log transcript.txt
```
Exit code 2 = STOP, do not merge yet (usable as a pre-merge / CI gate).

## Examples
Clone and run both: [examples/](examples/README.md) — dangerous scores
0/100 STOP (exit 2), clean scores 100/100 (exit 0).

## Hooks (free)
Auto-run on Claude Code stop or git pre-push: [hooks/README.md](hooks/README.md)

## Pricing hypothesis
Free CLI audit · $19 one-time launch kit (planned) · $12/mo Solo (planned, hooks/history). Comparable guardrail
kits sell at $12–$49 one-time and $19/dev/mo (Dec 2026 listings).

## Limits
Pattern matching, not a sandbox: encoded/generated destructive code can evade it.
It audits after the session; pair with backups, branch protection, and hooks.
