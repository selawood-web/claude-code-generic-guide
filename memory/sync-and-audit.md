# Live sync, installer and audit verifier — detail

Moved out of `PROJECT-MEMORY.md` on 2026-12-18 to keep it inside its budget.

## Decisions

- **Live sync trusts nothing it can be handed.** `CCGG_REPO` must appear in the user-level
  `~/.claude/ccgg-origins`, and `CCGG_REF` must be a 40-hex commit on the guide's default
  branch. An unpinned `update.sh` refuses a clone that isn't on master (#144), and a detached
  checkout syncs only with `CCGG_REF` exported. A committed `CLAUDE_CONFIG_DIR` is refused.
  These close audit findings R-002, S-002 and S-001 (memome-1 audit).
- **The audit verifier is boxed in by code.**
  - Its guard allows commands by name; `unittest discover` passes only when every file it
    would import is one of the gate's own scripts (H-001, #147).
  - `"onFailure": "block"` on its registration means a guard that can't launch blocks
    everything.
  - Its worktree needs `worktree.baseRef: "head"`, or every finding is verified against
    the default branch. The validator fails a project that ships the verifier without it.
    Files git ignores do not exist in the worktree, so the verifier gets its batch inline.
- **The installer picks the CI branch from a local main/master before the current branch**
  (#151). `/wire` always runs from a working branch, so the current branch is the wrong guess
  exactly then. There is no `ls-remote`, because it can prompt or hang. A zero-byte
  `validate.yml` is treated as left over from an aborted run and is replaced.
- **A probe list says whose gate it describes** (`# describes: guide`); outside the guide the
  harness reports "not applicable". `update.sh` replaces a project's probe list only when it
  is byte-identical to a past guide version, so an edited list is never touched.
- **The secret scan covers `memory/` only** (validator check 36): other folders hold test
  fixtures that would false-alarm.
- **Skill usage is logged machine-local** by `skill-usage.sh`; `/flush` carries the tally
  into the committed log, so there is no commit per skill use.

## Known issues

- **Each guide bump needs hand patches.** Changes that depend on project-owned files
  (`settings.json` registrations, `tools/probes.txt`) never reach a project through sync.
  Probes that name the `facts` or `validate-tests` gates need `test -f tools/<module> || exit 3`,
  because those test modules aren't shipped. A follow-up would be for `audit_probes` to skip
  gates whose test module is absent.
- H-002: in installed projects the guard still allows the guide-only test names. It needs a
  design decision, because a branch can add any file, including `install.sh`.
- Linux CI can't see Windows-only failures. Simulate such limits in a test:
  - CreateProcess caps a command line at 32,767 characters, counting escaped quotes (#148).
  - A bare `bash` resolves to System32's WSL launcher; use `tools/audit_env.bash_path()`.
  - `test_validate` GateIntegration loses the executable bit in its temporary copy on Windows.
- `tools/test_install.py` defines `UnpinnedSyncBranchTests` after its `__main__` block: discover
  runs it, while running the file directly skips it.
- `--setting-sources user` loads no project hooks, so the headless audit never sees them.
