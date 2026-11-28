---
name: freeze
description: "Hold this session's file edits inside one directory; with no directory, report what is frozen."
when_to_use: freeze, freeze this folder, only edit app/web, lock edits to one directory, what is frozen
argument-hint: "[directory, relative to the project root; empty to see what is frozen]"
purpose: Hold this session's edits inside one directory, or report the freeze
disable-model-invocation: true
---

# Freeze — edits held to one directory

The work is done by `.claude/hooks/freeze-guard.sh`, before this text reaches you: it
validates the directory, records the freeze for this session only, and from then on
refuses Edit, Write and NotebookEdit calls outside it. Definition:
`features/F004-directory-freeze.md`.

## What to do
1. Find the line starting `freeze-guard:` that the hook added to this turn's context.
2. Tell the owner what it says, in one sentence. Do not restate it beyond that.
3. If no `freeze-guard:` line arrived, say plainly that the freeze guard is not
   registered in this project's `.claude/settings.json`, so nothing is frozen — never
   claim a freeze that the hook did not report.

## While frozen
- An edit refused by the guard is re-planned inside the frozen directory, or stopped
  with a one-line ask for `/unfreeze`. Never route around it with Bash: the freeze is
  the owner's scope decision, and Bash is unguarded only because shell writes cannot
  be parsed reliably.
- Reading anywhere stays allowed.
