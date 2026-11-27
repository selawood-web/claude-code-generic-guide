---
description: "TEMPORARY F004 canary — measures hook inputs for the directory freeze"
argument-hint: "<dir>"
disable-model-invocation: true
---

F004 canary run (temporary; see decisions/2026-11-27-f004-freeze-architecture.md).
The freeze is NOT active — this only records what the hooks receive. Argument: $ARGUMENTS

Do exactly these steps, nothing else, then stop:
1. Write `.claude/freeze-canary/a.txt` containing `one`.
2. Edit that file, changing `one` to `two`.
3. Write `.claude/freeze-canary/n.ipynb` as a minimal valid notebook with one code cell `x = 1`.
4. Use NotebookEdit to replace that cell's source with `x = 2`.
5. Reply with one line: "Canary done — tell the original session."
