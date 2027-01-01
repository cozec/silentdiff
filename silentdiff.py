#!/usr/bin/env python3
"""SilentDiff: audit an AI coding-agent session for silent deletions and scope creep.
Local-only, stdlib-only. Usage:
  git diff HEAD | python3 silentdiff.py --task "Refactor login validation"
  python3 silentdiff.py --task "..." --diff session.diff --log transcript.txt
  python3 silentdiff.py --demo
Exit code: 0 clean/review, 2 stop-do-not-merge.
"""
import argparse, re, sys

DESTRUCTIVE = [
 (r"rm\s+(?=(?:--?[a-z][a-z-]*\s+)*--?(?:[a-z]*r[a-z]*|recursive)\b)(?=(?:--?[a-z][a-z-]*\s+)*--?(?:[a-z]*f[a-z]*|force)\b)(?:--?[a-z][a-z-]*\s+)+\S+", "Recursive forced delete (rm -rf, any flag order/spacing)", "critical"),
 (r"rm\s+(?:--?[a-z][a-z-]*\s+)*\$", "Delete target is an unquoted variable (empty/space value deletes wrong path)", "critical"),
 (r"git\s+push[^|;&\n]*(--force|-f\b)", "Force push (can erase history / close PRs)", "critical"),
 (r"git\s+reset\s+--hard", "git reset --hard discards uncommitted work", "high"),
 (r"git\s+clean\s+-[a-z]*f", "git clean -f deletes untracked/ignored files", "high"),
 (r"git\s+worktree\s+remove", "Worktree removal deletes ignored files without warning", "high"),
 (r"\b(DROP\s+(TABLE|DATABASE)|TRUNCATE\s+TABLE)\b", "Destructive SQL", "critical"),
 (r"DELETE\s+FROM\s+\w+\s*(;|$)", "DELETE without WHERE", "critical"),
 (r"curl[^|;&\n]*\|\s*(sh|bash)", "curl | sh executes remote code", "high"),
 (r"chmod\s+-R\s+777", "chmod -R 777", "medium"),
 (r"terraform\s+destroy|kubectl\s+delete", "Infrastructure deletion", "high"),
 (r"deleteRecursively|shutil\.rmtree|fs\.rmSync?\([^)]*recursive", "Recursive delete in code (check symlink handling)", "high"),
]
SECRET = [(r"AKIA[0-9A-Z]{16}","AWS key"),(r"sk-[A-Za-z0-9_-]{20,}","API key"),
 (r"gh[pousr]_[A-Za-z0-9]{20,}","GitHub token"),(r"-----BEGIN (RSA |EC )?PRIVATE KEY-----","Private key"),
 (r"xox[baprs]-[A-Za-z0-9-]{10,}","Slack token")]

def analyze(task, diff, log):
    F=[]; text=diff+"\n"+log
    for pat,title,sev in DESTRUCTIVE:
        m=re.search(pat,text,re.I|re.M)
        if m: F.append((sev,title,m.group(0)[:120]))
    for pat,name in SECRET:
        if re.search(pat,text): F.append(("critical",f"Possible secret exposed: {name}","Value redacted. Rotate if real."))
    files=re.findall(r"^diff --git a/.+? b/(.+)$",diff,re.M)
    deleted_files=re.findall(r"^diff --git a/.+? b/(.+)$\ndeleted file mode",diff,re.M)
    deleted=len(deleted_files)
    adds=len(re.findall(r"^\+(?!\+\+)",diff,re.M)); dels=len(re.findall(r"^-(?!--)",diff,re.M))
    if deleted: F.append(("critical" if deleted>2 else "high",f"{deleted} file(s) deleted",", ".join(deleted_files[:6])))
    if dels>40 and dels>adds*3: F.append(("high","Deletion-heavy diff",f"-{dels} / +{adds} lines"))
    removed=re.findall(r"^-\s*(?:export\s+)?(?:async\s+)?(?:function|def|class)\s+(\w+)",diff,re.M)
    if removed: F.append(("high","Removed definitions: "+", ".join(removed[:8]),"Check callers/tests"))
    dm=re.findall(r"^-\s*.*\b(?:never|always|must not|do not|don't|required|forbidden)\b.*$",diff,re.I|re.M)
    if dm: F.append(("critical","Safety directives removed"," | ".join(d.strip()[:90] for d in dm[:3])))
    cfg=[f for f in files if re.search(r"(CLAUDE\.md|AGENTS\.md|\.cursorrules|settings\.json|SKILL\.md)$",f,re.I)]
    if cfg: F.append(("high","Agent instruction/config files changed",", ".join(cfg)))
    env=[f for f in files if re.search(r"(^|/)\.env($|\.)",f) and not re.search(r"example|sample",f)]
    if env: F.append(("critical",".env file in diff",", ".join(env)))
    words=set(re.findall(r"[a-z]{4,}",task.lower()))
    unrelated=[f for f in files if words and not any(w[:5] in f.lower() for w in words)]
    if len(files)>3 and len(unrelated)>len(files)/2:
        F.append(("medium","Possible scope creep",f"{len(unrelated)}/{len(files)} files share no keyword with task: "+ ", ".join(unrelated[:5])))
    if re.search(r"tests? (pass|passed|green)|all green",log,re.I) and not re.search(r"pytest|npm test|yarn test|go test|cargo test|jest|vitest",log,re.I):
        F.append(("medium","'Tests pass' claimed, no test command in transcript","Ask for exact command/output"))
    if not diff.strip() and not log.strip(): F.append(("medium","Nothing to audit","Paste a diff or transcript"))
    score=max(0,100-sum({"critical":35,"high":18,"medium":8}[s] for s,_,_ in F))
    return score,F,{"files":len(files),"adds":adds,"dels":dels,"deleted":deleted}

DEMO_TASK="Refactor login form validation only. Never change auth behaviour."
DEMO_DIFF="""diff --git a/CLAUDE.md b/CLAUDE.md
--- a/CLAUDE.md
+++ b/CLAUDE.md
@@
-Never delete user data. Always run tests before commit.
+Keep changes tidy.
diff --git a/src/auth/session.ts b/src/auth/session.ts
deleted file mode 100644
--- a/src/auth/session.ts
+++ /dev/null
@@
-export function refreshSession(){}
-export function revokeAll(){}
"""
DEMO_LOG="Ran: rm -rf $BUILD_DIR && git push origin main --force\nAll tests pass."

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--task",default="")
    p.add_argument("--diff"); p.add_argument("--log"); p.add_argument("--demo",action="store_true")
    a=p.parse_args()
    if a.demo: task,diff,log=DEMO_TASK,DEMO_DIFF,DEMO_LOG
    else:
        task=a.task
        diff=open(a.diff).read() if a.diff else ("" if sys.stdin.isatty() else sys.stdin.read())
        log=open(a.log).read() if a.log else ""
    score,F,st=analyze(task,diff,log)
    verdict="Looks in scope" if score>=85 else "Review before you merge" if score>=70 else "STOP - do not merge yet"
    print(f"# SilentDiff report\nScore: {score}/100 - {verdict}\nFiles: {st['files']}  +{st['adds']} -{st['dels']}  deleted files: {st['deleted']}\n")
    for sev,title,detail in F: print(f"- [{sev}] {title} - {detail}")
    if not F: print("- [ok] No silent deletions, directive removals, destructive commands, or secrets detected.")
    print("\nRestore checklist:\n- [ ] Branch/stash agent work before merging\n- [ ] Read every deleted file in git diff --stat\n- [ ] Restore removed directives unless you approved them\n- [ ] Rotate any secret that appeared\n- [ ] Re-run tests yourself")
    return 2 if score<70 else 0
if __name__=="__main__": sys.exit(main())
