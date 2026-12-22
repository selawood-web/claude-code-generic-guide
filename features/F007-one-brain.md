---
id: F007
title: One brain across projects
status: building
owner: repository owner
target: unscheduled
---

# F007 — One brain across projects

## Summary
Make the guide the one source of rules, skills and cross-project lessons for every wired
project. A merged guide change reaches each project as a ready pull request instead of a
hand-moved pin, and a lesson that is not about one product is proposed for the guide's
shared store instead of staying in that project's memory.

## Problem
The owner works across seven wired projects and pays for the same mistake more than once.
A read-only sweep on 2026-12-22 of `~/dev` and `~/.claude` found:

- 14 lessons recorded independently in several projects' memory, because a project's
  memory loads only in that project.
- 11 different versions of the charter and of `AGENTS.md`, and five repositories on one
  older guide copy. A pin moves only when someone moves it by hand, and recent catch-ups
  needed hand patches.
- Shared mechanisms that exist only in the owner's user folder, which a cloud session or a
  second machine never sees.

Today the owner closes the gap by remembering to sync, or by correcting the agent again.

## Outcome
- Metric: wired projects more than 14 days behind the guide's default branch, from 5 of 7
  (2026-12-22) to 0, measured by comparing each project's `CCGG_REF` with the guide's
  default branch.
- Metric: cross-project lessons that exist only in one project's memory, from 14 to 0 for
  the known set, measured by re-running the 2026-12-22 memory sweep.
- Metric: time from a guide merge to a ready pin pull request in every wired project, from
  unbounded (manual) to under 24 hours, measured by the pull requests' timestamps.

## Scope
- A guide maintainer can merge a change and find, in each wired project, a pull request
  that moves its pin to that commit, with the validator's result on it.
- A project owner can see in one list how far behind the guide each wired project is.
- An agent running `/learn` or `/dream` in any project can mark a lesson as cross-project,
  and that lesson is handed over as a proposed change to the guide's shared store.
- An agent in any wired project reads the shared store at the same moment it reads the
  code gate, at no cost to always-loaded context.
- A project owner can tell from a project's memory which entries are about that project
  only, because cross-project entries are replaced by a pointer once the guide holds them.

## Non-goals
- Not unpinned or branch-following sync — the session-start hook refuses any pin that is
  not a 40-hex commit on the guide's default branch, deliberately; this feature moves the
  pin through a reviewed change and leaves that guard as it is.
- Not automatic merging of pin pull requests — a merge is an owner gate.
- Not a database, vector store or memory service — the store is Markdown in the guide.
- Not a merge of project memories into one file — project facts stay in their project.
- Not moving product, customer or business content out of a company repository — only
  methods cross, and a lesson is reworded to carry none of it.
- Not synchronising the owner's user folder between machines — it shrinks to machine
  settings; what must travel moves into the guide.

## Acceptance criteria
- Given a wired project whose pin is behind the guide's default branch, when the pin job
  runs, then that project has exactly one open pull request moving `CCGG_REF` to the
  current default-branch commit, and a second run creates no duplicate.
- Given a wired project already at the current commit, when the pin job runs, then no pull
  request is opened and the report lists it as current.
- Given a repository the session may not write to, when the pin job runs, then it is
  skipped, named in the report with the reason, and the run still completes for the rest.
- Given a lesson marked cross-project in `/learn`, when the skill finishes, then the
  project's memory holds the lesson and the owner is handed the exact text proposed for
  the guide, and nothing is pushed to the guide without the owner's go.
- Given a lesson that names a product, customer, price or person, when it is marked
  cross-project, then the proposal is refused until it is reworded without them.
- Given a pin pull request, when it is opened, then the session-start hook accepts the new
  pin in a fresh session of that project, shown by its output.

## Dependencies and risks
- The pin job is a GitHub Action in the guide that runs after each merge to the default
  branch. It needs a credential that can open pull requests in the wired repositories,
  held as a repository secret and never in a file. Risk: a token wider than it needs to
  be. Early signal: its permission list, reviewed before the first run.
- The session-start sync guard (`.claude/hooks/session-start.sh`) and `update.sh`. Risk: a
  pin pull request that the guard then refuses. Early signal: the last acceptance
  criterion, run on one project before the rest.
- Write access to each wired repository from one place. One company repository blocks
  GitHub writes from agent sessions by a user-level hook and takes its sync through its
  own tracker; it is the known skip case.
- Decision [repo-tracked memory](../decisions/2026-11-03-repo-tracked-memory.md): project
  memory stays in each repository. This feature adds a shared layer and does not move it.
- Decision [charter core syncs separately](../decisions/2026-11-26-sync-charter-core-separately-from-project-constraints.md):
  the shared store travels the same way, as a guide-owned reference a project never edits.
- Risk: the shared store grows until nobody reads it. Early signal: its byte size against
  a budget the validator enforces, and one home per lesson.
- Risk: a lesson true in one stack is promoted as universal. Early signal: a promoted
  lesson names the projects it was seen in, and one project is not enough.

## Open questions
- Which token lets the guide's workflow open pull requests in the other repositories, and
  with what minimum permissions? Proposed: a fine-grained token limited to the wired
  repositories, with Contents and Pull requests set to read and write and nothing else.
  The owner creates it; the first real run waits for it. — owner: repository owner,
  blocks: no
- Is the shared store the existing `field-traps.md` extended, or a second file for lessons
  that are not traps? — owner: repository owner, blocks: no
- Which of the user-folder mechanisms move into the guide first? — owner: repository
  owner, blocks: no

## Ideas and changes
- 2026-12-22 — Owner asked how to make "one brain" that works with all projects; chose a
  written definition before any build — [in]
- 2026-12-22 — First sketch said projects "follow master automatically"; reading the sync
  guard showed that a moving pin is refused by design, so the feature moves the pin by
  pull request instead — [in] recorded under Non-goals.
- 2026-12-22 — Owner chose where the pin job runs: a GitHub Action in the guide after each
  merge, over a manual command or a daily cloud task — [in]
- 2026-12-22 — A dashboard page listing every project's pin age — [open]
- 2026-12-23 — Pin job built: `.github/scripts/pin_bump.py` and
  `.github/workflows/pin-bump.yml`. It does nothing until an environment named `pin-bump`
  holds both the project list and the token — [in]
- 2026-12-23 — The project list is a secret, not a file or a variable: this repository is
  public, the wired projects are private, and a run's log prints variables unmasked. The
  run report numbers projects instead of naming them for the same reason — [in]
- 2026-12-23 — Both secrets live in an environment limited to the default branch, because
  a manual run from another branch uses that branch's copy of the workflow — [in]
- 2026-12-23 — A run for a commit that a later merge has overtaken does nothing, so
  re-running an old job cannot move a pull request backwards — [in]
- 2026-12-23 — A rejected token or a rate limit fails the run instead of reading as
  "skipped", so a dead job is not green — [in]
- 2026-12-23 — The tool sits outside `tools/`, so the audit verifier's guard refuses to
  run it: a script that can write to other repositories is not part of the gate — [in]
- 2026-12-23 — A project several versions behind gets one pull request to the newest
  commit, and a later guide merge updates that same pull request instead of opening a
  second — [in] closes the open question.
- 2026-12-23 — The pin moves only forward: a pin that is ahead of the target, diverged
  from it, or not a commit is left for a person — [in]
- 2026-12-23 — Moving the pin is not always the whole catch-up: earlier catch-ups also
  needed hand edits in the project (charter section, local guard list). The pull request
  does not make those — [open]
