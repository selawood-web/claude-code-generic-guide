# Project memory

Consolidated 2026-12-18. It builds on the 2026-12-14 consolidation (fifteen logs, written on
branch `ccr-fa895249-x60207`) and adds six logs from `claude/funny-faraday-p7r4jo`
(2026-11-17 → 2026-12-18). The logs are in `memory/sessions/archive/`. Detail lives in topic
files beside this one; read the one a task touches.

## Architecture Decisions

- **Memory lives in the repository.** `/flush` writes and commits
  `memory/sessions/<UTC stamp>.md`; `/dream` consolidates here. Only the repo survives a
  cloud container. One file per flush, named to the second, so branches never conflict.
  `/flush` commits but never pushes. Record: `decisions/2026-11-03-repo-tracked-memory.md`.
- **The charter's core is imported, not copied** (`.claude/references/charter-core.md`),
  because `update.sh` syncs `references/` and never rewrites rule files. Record:
  `decisions/2026-11-26-sync-charter-core-separately-from-project-constraints.md` (on master).
- **Live sync and the audit verifier are closed by code, not by caution.** Origins file,
  40-hex pin on the default branch, a guard that blocks when it cannot launch,
  `worktree.baseRef: "head"`. Detail: [`sync-and-audit.md`](sync-and-audit.md).
- **Fix guide-owned files in the guide, never in a project:** `update.sh` overwrites them.
- **Flush guard** asks for `/flush` again after each further ~150k tokens. A log's own mtime
  is copied into the state file, so a future-dated log can't reset the count.
- **Directory freeze is a hook, not a permission rule.** Permission rules can't express
  "everything except one folder" or change mid-session. Only an owner-typed `/freeze` sets
  it (UserPromptExpansion), so Claude can't lift its own freeze. Bash writes are not
  blocked; a turn-end report lists them, sent as `decision: block` with a reason because
  the desktop app folds a Stop `systemMessage` out of sight. Not a security boundary.
  Record: `decisions/2026-11-27-f004-freeze-architecture.md`.
- **Skills are written in-house, never pulled from a third party.** gstack was examined on
  2026-11-27 and not installed: GitHub source, scheduled auto-update, unsigned binaries, and
  its own benchmark shows no fix-rate gain. Ideas may be borrowed; code may not.
- **Demos and app code stay out of this repo's product.** The CABICAD installer demo is an
  artifact plus `prototypes/cabicad-installers/`. See [`demo-gotchas.md`](demo-gotchas.md).

## Conventions

- Every new tracked script goes into the guard's `SH_SCRIPTS` or `PY_SCRIPTS`, or the
  validator fails.
- A new skill: run `tools/catalog.py --write`, hand-write its USER-MANUAL and
  SYSTEM-OVERVIEW entries, and past thirty-one add the spelled number to `WORDS` in
  `catalog.py` and `SPELLED_COUNTS` in `validate.py`.
- A test that runs in installed projects must not assert a setting only the project's owner
  sets; guard it with the `install.sh` marker. A test that rebuilds a hook's path asks the
  same bash for it (Windows Python has no `os.getuid`).
- New tests are run against the old code too, to prove they fail there.
- A product fact goes into a rule only after it is read verbatim in the current docs;
  anything a fetch summarized is UNVERIFIED.
- Every heavy workflow keeps a cheap path. A change with no measured effect is dropped
  (the `/decide` trigger rewrite: 4/12 before and after).
- A committed log about the owner's machine leaves the machine's details out.
- A diagnostic skill proposes fixes and applies one only on the owner's yes.

## Current State

- **Master is `b82ecdc` (#153), 31 skills.** #153 closed the remaining memome-1 findings
  (supersedes: "never committed, sitting in the main checkout"; changed because #153 merged
  2026-12-14).
- **This branch, `claude/funny-faraday-p7r4jo`, forked before #130 and has not been
  rebased.** It carries F004 directory freeze (`building`; guard in `9f4a6f5`) and the
  CABICAD prototype. See Known Issues for what blocks its merge.
- The `windows-checkup` skill (skill 32 here) is committed on this branch, and the instruction
  scan now covers a skill's `.ps1` companions.
- **Rollout:** seven selawood-web projects are pinned to `dc48fd5`. `b82ecdc` refuses a pin
  off master, so CabiCAD (`a2524ff`) stays paused until Desk ticket CAB-3163 lands.
- **Features on master:** F001 shipped; F002 waits on a paid audit run (about 10 USD, the
  owner authorises); F003 needs a full `/gbb` run; F004 (bonanza) needs a real run; F005 is
  `ready`; F006 is defined, not run.
- One `[open]` idea: a `/careful` warning before destructive shell commands (freeze ledger).

## Known Issues

- **F004 names two features.** Master's F004 is bonanza; this branch's F004 is directory
  freeze. Before this branch can merge, freeze needs the next free number, a rebase onto
  master, and regenerated catalogue counts (master's 31 skills do not include `freeze`,
  `unfreeze` or `windows-checkup`; this branch lacks `bonanza` and `unslop`).
- **Two project memories exist.** This file supersedes the one on `ccr-fa895249-x60207`,
  which is ten commits ahead of its remote. When the branches meet, keep this file whole.
- Each guide bump needs hand patches in projects, and Linux CI can't see Windows-only
  failures: [`sync-and-audit.md`](sync-and-audit.md).
- The full `tools` suite runs past five minutes on Windows. Run it in the background.
- The private repo `ShaharSelaCabiCAD/CCGG` has never been examined.
- The 2026-12-14 flow-engine session was flushed into this repo by mistake; its log is
  archived on the other branch, unpromoted.
- The full suite on this branch, Windows, 2026-12-19: 1,079 pass, 2 fail. Both are the
  `os.getuid` flush-guard test that master fixed in #145 (supersedes: "~20 failures that also
  failed on master"; changed because it was measured).

## Key Commands

Gate commands and shell gotchas: [`key-commands.md`](key-commands.md). Windows diagnosis
lessons behind the `windows-checkup` skill: [`windows-diagnosis.md`](windows-diagnosis.md).

## Team Agreements

- Merges, spending, destructive acts and anything sent outside need the owner's word.
  "Merge when green" covers one PR.
- **CabiCAD: nothing goes to GitHub** (owner's rule, 2026-11-10); a user-level hook blocks
  it. Work goes to Desk through `tools/desk-mcp`. Desk refuses `.patch` uploads (attach
  `.patch.txt`), and "fetch failed" is common: check a write didn't land before retrying.
- Silence counts as the recommended option on reversible choices. Questions come as coded
  pick-lists.
- Text meant for another session is pasted in full, in one box.
- The owner sometimes types English with a Hebrew keyboard layout; decode by key position.
- On the owner's machine: observe only, unless a specific fix is approved by code.
- The client company named in the original installer-app PRD is never mentioned in further
  work (owner instruction 2026-11-17, confirmed 2026-12-19).

### Calibration

- remember: when a fix is diagnosable from code and reversible, build it rather than wait
  for owner-side logs. — reason: "just fix the check now" (#143).
- remember: an owner question naming two paste-texts means combine them. — reason: two
  boxes cost a round trip.
- remember: check the CabiCAD Desk rule before preparing any CabiCAD push or PR. — reason:
  the 2026-12-13 sync was built for GitHub and refused by the hook.
- remember: the recommended option first is well calibrated. — reason: the owner took it on
  every pick-list from 2026-11-03 to 2026-12-14. No override found in the new logs or in
  `decisions/`.
- remember: finished, validated work is committed on the session's own branch without
  waiting for a go-ahead; the go-ahead is for the PR and the merge. — reason: the
  `windows-checkup` work sat uncommitted for nine days behind "waits for the owner's
  go-ahead". (My reading of the log; the owner did not say this.)
- Stays strict: tests before commit (memome-1 caught #147), a restore point before removing
  a driver, and reporting an antivirus block instead of working around it.

## Learned
