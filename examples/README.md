# SilentDiff examples

Clone and test locally:

```bash
git clone https://github.com/cozec/silentdiff
cd silentdiff
```

## Dangerous example — expect 0/100 STOP, exit 2

Deleted file, removed safety directives, `rm -rf $BUILD_DIR/`, exposed API key, fake "tests pass" claim.

```bash
python3 silentdiff.py --task "$(cat examples/dangerous/task.txt)" --diff examples/dangerous/session.diff --log examples/dangerous/transcript.txt
echo $?
```

Expected output: `examples/dangerous/expected.txt`

## Clean example — expect 100/100, exit 0

One-line typo fix, in scope.

```bash
python3 silentdiff.py --task "$(cat examples/clean/task.txt)" --diff examples/clean/session.diff --log examples/clean/transcript.txt
echo $?
```

Expected output: `examples/clean/expected.txt`
