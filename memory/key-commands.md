# Key commands and shell gotchas

Moved out of `PROJECT-MEMORY.md` on 2026-12-14 to keep it inside its budget.


- `python3 tools/validate.py`, then `python3 -m pytest -q tools`. Write the output to a file
  and test `$?`: `cmd | tail` reports `tail`'s exit code and can drop the summary.
- `python3 tools/audit_probes.py` tests the committed HEAD (`git archive HEAD`), so commit
  first. A probe that passed only because of a bug stops working when the bug is fixed;
  re-read the probes a fix touches.
- `test_validate` GateIntegration copies tracked files only: stage new files before running
  the suite.
- To measure product behaviour, use a probe hook plus a Haiku `claude -p` run. It costs cents,
  and it settled what the docs didn't (Stop fires headless; `--setting-sources user` loads no
  project hooks).
- Line endings on Windows:
  - Python text-mode writes, `catalog.py --write` included, turn LF files into CRLF, and
    every edited file then diffs as a full rewrite. Match each file to its HEAD blob before
    committing.
  - Clone with `-c core.autocrlf=false`, set before checkout.
- `sed ... > file` creates the file before sed runs. Under `set -e` a failure leaves an empty
  file that "exists" checks then trust: write to a temp file and `mv` it into place.
- In this shell, heredocs mangle `\n` and backslashes inside Python strings. Edit files with
  the Edit tool.
- Teleporting a cloud session moves the conversation and the branch only. Commit or publish
  scratchpad work first.
- `git diff --ignore-cr-at-eol` shows the real change when a file diffs as a full rewrite.
  `catalog.py` now writes LF; the fix is uncommitted on `claude/funny-faraday-p7r4jo`.
- The full `tools` suite runs past five minutes on Windows: start it in the background and
  read its exit code from a file.
- YouTube research: descriptions and chapters are readable from
  `ytInitialPlayerResponse.videoDetails` in the built-in browser; transcripts are not.
- `validate.py` reads `git ls-files`: stage moved or new files before running it.
- An empty `git merge-base` in a shallow clone is an artifact, not unrelated histories;
  check `git rev-parse --is-shallow-repository` first.
- Before `/dream` writes a first project memory on a branch, look for one elsewhere:
  `git log --all --oneline -- memory/PROJECT-MEMORY.md`.
