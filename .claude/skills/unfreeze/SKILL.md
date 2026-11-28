---
name: unfreeze
description: "Lift this session's directory freeze so edits may land anywhere in the project again."
when_to_use: unfreeze, lift the freeze, unlock edits, edit outside the frozen folder
argument-hint: "(no arguments)"
purpose: Lift this session's directory freeze
disable-model-invocation: true
---

# Unfreeze — lift the directory freeze

`.claude/hooks/freeze-guard.sh` removes this session's freeze before this text reaches
you and adds a line starting `freeze-guard:` to this turn's context.

## What to do
1. Tell the owner what that line says, in one sentence.
2. If no `freeze-guard:` line arrived, say that the freeze guard is not registered in
   this project's `.claude/settings.json`, so its state is unknown.
