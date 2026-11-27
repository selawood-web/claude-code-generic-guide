# Architecture — directory freeze (F004)

- **Date:** 2026-11-27
- **Status:** decided
- **Type:** architecture
- **Deciders:** repository owner
- **Supersedes / superseded by:** —
- **Source feature:** [F004 — Directory freeze](../features/F004-directory-freeze.md)

## Context

F004 is `ready`: the owner types `/freeze <dir>`, Claude's file edits outside it are
refused for the rest of the session, and changes made outside it by other routes are
reported at turn end. This record fixes how. Product facts were checked against the
official hooks, skills and permissions reference on 2026-11-27; what that check could
not confirm was measured by the first build step; see *Canary results*.

Reversibility: a two-way door. One hook script and two skills, removable by deleting
them and their three settings registrations.

## Research findings that shaped the design

- **Native permission rules do not fit.** `Edit(path)` deny rules exist, but they are a
  deny-list read at session start: "everything except one folder" is not expressible as
  a deny, an allow rule only removes prompts (it blocks nothing in auto or acceptEdits
  mode), and there is no per-session deny toggle. A hook is required.
- **PreToolUse exit 2 blocks the call and hands stderr to Claude** — the refusal path.
- **`tool_input.file_path` is always absolute** for Write and Edit.
- **UserPromptExpansion fires when a user-typed command expands**, carrying
  `command_name`, `command_args` and the common `session_id`. UserPromptSubmit carries
  the raw `prompt`. Plain stdout from either is added to Claude's context.
- **`systemMessage` is a universal JSON field, "shown to the user".** Its behaviour on a
  Stop hook exiting 0 is not stated.
- **Skills see `${CLAUDE_SESSION_ID}` by substitution**; no shell variable is documented.

## Decision

One script, `.claude/hooks/freeze-guard.sh`, dispatching on `hook_event_name`, plus
two skills, `/freeze` and `/unfreeze`. Bash, pure-bash JSON reading as in
`flush-guard.sh`, no python3 on the hot path.

```
 owner types /freeze app/web
        │
        ▼
 UserPromptExpansion ──► freeze-guard.sh ──► state/<session>.freeze      (dir)
   (owner-typed only)        │           └─► state/<session>.freeze-base (git status)
                             └─ stdout: "Frozen to app/web" ──► Claude's context

 Claude: Edit / Write / MultiEdit / NotebookEdit
        │
        ▼
 PreToolUse ──► freeze-guard.sh ── no state file ──► exit 0, no output (fast path)
                     │
                     └─ resolve path ── inside ──► exit 0
                                     └─ outside ─► exit 2, stderr names dir + path

 Claude finishes a reply
        │
        ▼
 Stop ──► freeze-guard.sh ── git status − baseline − inside dir ──► systemMessage list
```

| Concern | Choice | Why | Rejected |
|---------|--------|-----|----------|
| Who sets the freeze | The UserPromptExpansion hook, on `command_name` `freeze` / `unfreeze` | Only an owner-typed command expands; Claude cannot freeze or unfreeze itself through the Skill tool | The skill writing state itself: it would be Claude's action, so Claude could also undo it |
| Skill role | `disable-model-invocation: true`; body confirms the state the hook reported, and says the hook is not registered if no such context arrived | Fail loudly rather than claim a freeze that does not exist | A skill that does the work |
| State | `${TMPDIR:-/tmp}/ccgg-context-guard-$UID/<session>.freeze` and `.freeze-base` | Same folder and session-id sanitising as context-guard and flush-guard; keyed by session, so a second session in the same checkout starts unfrozen | Environment variable (no way for a hook to set one for later hooks); a file in the repo (would be committed or shared across sessions) |
| Path resolution | `\` → `/`, `C:/` → `/c/`, then `realpath -m` against the project root; inside means equal to the dir or prefixed by `dir/` | Covers the three Windows forms, `..`, and symlinks; `-m` accepts files not yet created | Prefix match on the raw string: `app/web/../api` and `app/webapp` both pass wrongly |
| Tools guarded | Matcher `Edit\|Write\|MultiEdit\|NotebookEdit`; `notebook_path` read when `file_path` is absent | Every built-in file writer; F004 open question 1, default taken | MCP file writers: unknown shapes; they surface in the turn-end report instead |
| Bash writes | Not blocked; caught by the Stop report | F004 non-goal; shell-write parsing is unreliable | A Bash guard like `audit-verifier-guard.sh`: fail-closed allow-lists cost more than this feature is worth |
| Turn-end report | Its own branch in this script, registered on Stop, returning `decision: block` with the list as `reason` when there is one, silent while `stop_hook_active` (canary result 2); reports only files changed since the freeze and outside the dir | Independent of `flush-guard.sh`, so either can be disabled alone; baseline stops pre-existing dirt being blamed on this session | A section inside `flush-guard.sh` (couples two features); exit 2 to make Claude say it (costs a model turn every time) |
| When to offer a freeze | A UserPromptSubmit branch: no freeze active, no offer yet this session, and the prompt names exactly one existing project directory → stdout context asking Claude to offer `/freeze <dir>` in one line, then mark the session as offered | Deterministic trigger at the moment a task is stated; costs no always-loaded bytes; Claude still judges, and the owner still types the command | A line in the charter or AGENTS.md (paid in every session, fires on judgement alone); an offer every prompt (nagging) |
| Disable switch | `CCGG_FREEZE_GUARD=off` | Same pattern as `CCGG_FLUSH_GUARD` | — |

## Canary results — measured 2026-11-28

One live session in the desktop app, raw hook input logged for all four events.

1. **Holds.** `/freeze app/web` fires UserPromptSubmit (raw `prompt`) and then
   UserPromptExpansion with `expansion_type` `slash_command`, `command_name` `freeze`,
   `command_args` `app/web`, `command_source` `projectSettings`. Measured on a command
   file; a skill is expected to match, and the guard slice's live check confirms it.
2. **Does not hold well enough.** The Stop `systemMessage` arrives, but the desktop app
   folds it into a collapsed "Claude Code notice" row that shows no text until clicked,
   and Claude never sees it. A report that is easy to miss fails its purpose. The
   fallback is taken: when, and only when, there is something to report, Stop returns
   `decision: block` with the list as `reason`, and does nothing while
   `stop_hook_active` is true, so the cost is one short turn per reported list.
3. **Holds.** NotebookEdit carries `notebook_path`. Write and Edit carry `file_path`.
   Every path arrived absolute in Windows form (`C:\Users\...`), so the normalisation
   step is required, not defensive. MultiEdit was not exercised; its matcher entry is
   harmless if the tool does not exist.
4. **Holds.** No built-in collided; the project's command ran.

## Risks

| Risk | If it lands badly | Cheapest early signal |
|------|-------------------|-----------------------|
| Hook input differs from the reference | Freeze never set, or edits never checked — silently | Canary hook logging raw input for the four events, one live session, before the guard is written |
| Windows path forms resolve differently | False refusal blocks work, or a false pass lets edits through | Test table in `tools/test_freeze_guard.py` with all three forms, `..`, a symlink, and a sibling named `app/webapp` |
| Latency on Git Bash | Every edit feels slow | Unfrozen path forks nothing; frozen path forks `realpath` once. Time 20 edits each way against the 150 ms budget |
| Claude deletes the state file through Bash | Freeze silently lifted | Accepted: F004 says this is not a security boundary. Stop report notes a freeze that disappeared mid-session |

## What to build first

1. **Canary** — a throwaway hook that appends raw input to a log for
   UserPromptExpansion, UserPromptSubmit, PreToolUse and Stop, plus a Stop
   `systemMessage`; one live session settles all four unverified items.
2. **Guard slice** — `freeze-guard.sh` (expansion + PreToolUse branches), the two
   skills, registrations, `tools/test_freeze_guard.py`, catalogue rows in `AGENTS.md`.
   Verified installed in one wired project through `update.sh`, with a live refused edit.
3. **Report slice** — the Stop branch and its tests.
4. **Offer slice** — the UserPromptSubmit offer branch and its tests (added 2026-11-27
   at the owner's request).

## Revisit trigger

The product adds a per-session deny rule or a native directory scope: replace the hook.

## Outcome

To be filled in when F004 ships.
