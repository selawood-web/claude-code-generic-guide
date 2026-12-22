# Feature Definitions

Definitions of what we are building — one file per feature, versioned with the code it
describes. Written by the `/feature` skill, checked by `tools/feature_lint.py`, and run
in CI through `tools/validate.py`.

Schema, field rules, and the status lifecycle live with the skill:
[`.claude/skills/feature/feature-template.md`](../.claude/skills/feature/feature-template.md).
Tracker renderings live in
[`.claude/skills/feature/tracker-views.md`](../.claude/skills/feature/tracker-views.md).

Lifecycle in one line: `draft → ready → building → shipped`, or `dropped` with the reason
kept in the file. Gaps are tolerated in `draft` and fatal after it.

Each definition ends with an append-only ledger, `## Ideas and changes`. Anything raised
while the work is in flight is written there in the turn it is raised and tagged `[open]`,
`[in]`, `[deferred]` or `[dropped]`; nothing reaches `shipped` while an idea still reads
`[open]`.

Downstream note: this folder is *not* copied by `install.sh`. Projects that adopt the
skills get their own `features/` folder created by `/feature` on first use.

## Index

| Id | Title | Status | Owner | Target |
|----|-------|--------|-------|--------|
| [F001](F001-feature-definition-tool.md) | Feature definition tool | shipped | repository owner | unscheduled |
| [F002](F002-audit-skill.md) | Audit skill | building | repository owner | unscheduled |
| [F003](F003-gbb.md) | GBB — vision-to-product design gap | building | repository owner | unscheduled |
| [F004](F004-bonanza.md) | Bonanza — finding the money idea | building | repository owner | unscheduled |
| [F005](F005-gbb-measured-stranger-tests.md) | GBB measured stranger tests | ready | repository owner | unscheduled |
| [F006](F006-ccgg-outcome-benchmark.md) | CCGG outcome benchmark | draft | repository owner | unscheduled |
| [F007](F007-one-brain.md) | One brain across projects | building | repository owner | unscheduled |
