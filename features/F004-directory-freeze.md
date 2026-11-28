---
id: F004
title: Directory freeze — edits held to one folder
status: building
owner: repository owner
target: unscheduled
---

# F004 — Directory freeze — edits held to one folder

## Summary
The owner types `/freeze app/web` (any directory) and, for the rest of that session, Claude's file edits
outside that directory are refused before they land; `/unfreeze` lifts it. At turn end,
any file changed outside the frozen directory by other means is reported. CCGG's own
hook and skill, built natively; the idea comes from gstack's `/freeze`, nothing is copied.

## Problem
The charter's branch boundary limits *which branch* work lands on, not *which files*
inside it. In multi-area repositories — CabiCAD's apps, this guide's `tools/` versus
its skills — a task meant for one folder can drift into neighbouring ones, and the
owner finds out at diff review, after the work is done. Today the only guard is the
owner reading the diff. Evidence: the owner's 2026-11-27 choice of this idea from the
YouTube research round; no incident count exists yet, which is itself a finding about
the priority — this is a cheap guard, not a measured fire.

## Outcome
Out-of-scope edits are refused at the moment they are attempted rather than found at
review, at a cost the owner does not notice.

- Metric: edits by Edit, Write or NotebookEdit that land outside a frozen directory,
  from unmeasured to 0, measured by the hook's test table (`tools/`) and a live canary
  edit in a real session
- Metric: added latency per guarded edit on Windows Git Bash, under 150 ms median,
  measured by timing 20 edits with and without the hook
- Metric: files changed outside the freeze by any route (Bash included) that reach turn
  end unreported, from unmeasured to 0, measured by a canary `echo > outside/file`

## Scope
- The owner can run `/freeze` with a directory to hold this session's edits inside one directory,
  given relative to the project root
- The owner can run `/unfreeze` to lift it; a new session starts unfrozen
- The owner can ask what is frozen and get the directory, or "nothing"
- Claude gets a refusal naming the frozen directory and the path it tried, so it can
  re-plan rather than retry
- The owner is offered `/freeze` with the folder filled in, in one line, when a request
  names exactly one folder of the project and nothing is frozen — at most once per session
- The owner sees, at turn end, a list of files changed outside the frozen directory by
  routes the edit guard cannot see — Bash redirects, `sed -i`, generated files

## Non-goals
- Not a security boundary — Bash can still write anywhere; the turn-end report makes
  that visible rather than impossible. Parsing shell commands for writes is unreliable,
  and `audit-verifier-guard.sh` already shows what a fail-closed Bash guard costs
- Not more than one frozen directory — one is the use case; a list is a later definition
- Not a read restriction — Claude may read the whole repository
- Not a replacement for the branch boundary — they stack
- Not persistent across sessions — a freeze that outlives its session is a surprise
- Not gstack's `/careful` destructive-command warning — separate idea, see the ledger

## Acceptance criteria
- Given `/freeze app/web` in a session, when Claude edits `app/web/src/a.ts`, then the
  edit lands with no prompt or delay the owner notices
- Given `/freeze app/web`, when Claude calls Edit or Write on `app/api/b.ts`, then the
  call is refused before the file changes and the reason names `app/web` and `app/api/b.ts`
- Given `/freeze app/web`, when Claude edits `app/web/../api/b.ts` or a symlink inside
  `app/web` pointing outside it, then the call is refused — paths are resolved first
- Given `/freeze app/web` in session A, when session B starts in the same checkout,
  then session B is unfrozen
- Given `/freeze app/web` and a Bash command that writes `app/api/c.ts`, when the turn
  ends, then the owner sees `app/api/c.ts` listed as changed outside the freeze
- Given no freeze and a prompt naming one existing project folder (`fix the form in
  app/web`), when Claude replies, then its reply offers `/freeze app/web` in one line
  and starts the work without waiting
- Given that offer was already made in this session, when another one-folder prompt
  arrives, then no second offer appears
- Given a prompt naming two folders, or none, or a freeze already active, when Claude
  replies, then no offer appears
- Given `/unfreeze`, when Claude edits `app/api/b.ts`, then the edit lands
- Given `/freeze no/such/dir`, when it runs, then it refuses with the reason and nothing
  is frozen
- Given no freeze, when any edit runs, then the hook exits with no output and no opinion
- Given a project that installed CCGG, when it syncs this guide, then the hook and skill
  arrive through `install.sh` with no manual step and `tools/validate.py` stays green

## Dependencies and risks
- **Hook input shape.** Depends on PreToolUse receiving the tool's file path and a
  session id. Risk: a field name differs from memory. Early signal: a canary hook that
  logs its input, run once before the guard is written — the 2026-09-17 verifier lesson
  (a registration that measurably did not fire) says measure, don't assume.
- **Windows path forms.** `C:\…`, `/c/…` and relative paths must all resolve to one form.
  Risk: a false refusal or, worse, a false pass. Early signal: the test table carries
  all three forms.
- **Hook latency.** Every edit pays the hook's start-up. Risk: the owner feels it. Early
  signal: the 150 ms metric, measured before shipping.
- **Skill name collisions.** A skill named like a built-in silently drops (memory:
  CCGG skill-loading gotchas). Early signal: `/context` after install shows `/freeze`.
- **Always-loaded budget.** Adding the skills to the AGENTS.md catalogue costs bytes in
  every session; the validator enforces the budget.

## Open questions
- Should the edit guard also refuse NotebookEdit and any MCP file-write tools present,
  or Edit and Write only? — owner: repository owner, blocks: no — answered 2026-11-27:
  every built-in file writer; MCP writers surface in the turn-end report
  ([architecture](../decisions/2026-11-27-f004-freeze-architecture.md))
- Where does the session's freeze state live? — owner: `/architecture`, blocks: no —
  answered 2026-11-27: a file keyed by session id beside the other guards' state
- Is the turn-end report a Stop hook of its own or a section of `flush-guard.sh`? —
  owner: `/architecture`, blocks: no — answered 2026-11-27: its own, in `freeze-guard.sh`
- Do the four unverified hook behaviours hold (expansion fields, Stop `systemMessage`
  shown, notebook path field, no name collision)? — owner: build step 1 (canary),
  blocks: no — answered 2026-11-28: three hold; the Stop notice is folded out of
  sight, so the report uses the block-with-reason fallback (architecture record)

## Ideas and changes
- 2026-11-27 — Borrowed from gstack's `/freeze`, `/unfreeze` and `/guard`; idea only,
  gstack itself not installed (charter: no code from GitHub; auto-updates; unsigned
  binaries) — [in]
- 2026-11-27 — gstack's `/careful`: warn before destructive shell commands
  (`rm -rf`, force-push, `DROP TABLE`) — [open]
- 2026-11-27 — Freeze to a list of directories rather than one — [deferred] until one
  directory has been used in a real project and found short
- 2026-11-27 — Only an owner-typed `/freeze` sets or lifts the freeze; Claude cannot,
  because the hook acts on command expansion, which the Skill tool does not trigger —
  [in] [architecture]
- 2026-11-27 — Claude suggests `/freeze` at the start of a task that clearly
  belongs to one folder; the owner still types it — [in] owner asked for it; once per
  session, a hint to Claude rather than a rule, so a wrong guess costs one line
- 2026-11-28 — Guard slice built: `freeze-guard.sh`, `/freeze` (bare `/freeze` reports
  the state), `/unfreeze`, 23 tests in `tools/test_freeze_guard.py`; 88 ms per guarded
  edit on Windows Git Bash, of which 80 ms is starting bash — [in]
- 2026-11-28 — A bad directory (missing, a file, outside the project, the project
  root) is refused before the command expands, so nothing half-freezes — [in]
