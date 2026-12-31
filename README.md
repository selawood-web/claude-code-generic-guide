# Generic AI Development Infrastructure

A complete, generic infrastructure for software development with AI coding assistants (Claude Code, GitHub Copilot CLI, and compatible tools). Designed to make every session smarter than the last through persistent knowledge, structured workflows, and professional engineering standards.

---

## See It In Action

→ **[SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md)** — How it all fits together: a plain-language visual map of every skill, hook, and guard, the flows connecting them, and the idea behind the system.

→ **[demo/WALKTHROUGH.md](demo/WALKTHROUGH.md)** — A full session walkthrough: debugging a JWT auth bug using `/debug`, `/ccgg-code-review`, `/commit`, and `/learn`, from bug report to committed fix in ~17 minutes.

---

## What This Is

A **plug-in infrastructure layer** you drop into any project to get:
- A senior principal engineer mindset embedded in your AI assistant
- 32 production-ready skill workflows (commit, PR, code review, architecture, code generation, decision-making, deployment, memory capture, etc.)
- Automatic knowledge capture across sessions — context that accumulates over time
- Self-criticism and quality gates built into every workflow
- A seeded knowledge base with architecture patterns, engineering principles, and common pitfalls

---

## Quick Start

### The fast way — one command
```bash
./install.sh /path/to/your-project
```
Copies everything below in one step — rules, bridge, all 32 skills, hooks,
validator, and CI — without overwriting anything that already exists, then
prints the only steps that need a human: filling in your project's conventions
and constraints, and the `/context` verification. Prefer to understand each
piece first? The manual steps:

### 1. Drop AGENTS.md, WORKING-CHARTER.md and CLAUDE.md into your project root
```bash
cp AGENTS.md WORKING-CHARTER.md CLAUDE.md /path/to/your-project/
```
This gives your AI assistant professional engineering behavior. All three are
needed: Claude Code reads `CLAUDE.md`, which imports `@AGENTS.md` and
`@WORKING-CHARTER.md`, while other assistants read `AGENTS.md` directly. Without
the bridge Claude Code loads none of the rules; without the charter the import
points at nothing, and the rules only it states never load. The charter in turn
imports its core from `.claude/references/charter-core.md`, which step 2 copies.

### 2. Copy the .claude/ directory
```bash
cp -r .claude/ /path/to/your-project/.claude/
```
This installs all 32 skill workflows, their critic and strategy references, and the hook wiring (`settings.json`).

### 3. Memory needs no enabling
Claude Code's auto memory is on by default: Claude keeps per-project notes at
`~/.claude/projects/<project>/memory/` and loads the `MEMORY.md` index there at
the start of every session. Curated instructions load from `CLAUDE.md` (which
imports `AGENTS.md` here) and from `~/.claude/CLAUDE.md`. On top of that, this
repo's `/flush` and `/dream` skills maintain the session-log layer, committed under
`memory/` in your repository so it survives throwaway cloud containers. Nothing to
switch on.

### 4. Seed your global memory
```bash
# Append the global memory seed to your user-level instructions
cat MEMORY.md >> ~/.claude/CLAUDE.md
```
`~/.claude/CLAUDE.md` is loaded at the start of every session in every project,
so this pre-loads engineering wisdom everywhere.

### 5. Use the session protocol
Read `session-protocol.md` to understand how to start, manage, and end sessions to maximize knowledge retention.

### Keeping installed projects current (live sync)
Set all three of `CCGG_HOME`, `CCGG_REPO` and `CCGG_REF` in each project's
`.claude/settings.json` under `"env"`:
```json
{ "env": {
    "CCGG_HOME": "/path/to/claude-code-generic-guide",
    "CCGG_REPO": "https://github.com/<owner>/claude-code-generic-guide.git",
    "CCGG_REF": "<a 40-hex commit of the guide>"
} }
```
…and record the origin you expect, one URL per line, in two places: the
project's `.claude/ccgg-origins` (what the validator checks) and, once per
machine, `~/.claude/ccgg-origins` (what the hook checks before it clones or
syncs anything):
```
https://github.com/<owner>/claude-code-generic-guide.git
```
`CCGG_REPO` is what lets the hook shallow-clone the guide when `CCGG_HOME` does
not exist yet (a fresh machine, a cloud session), so the same committed settings
work on every machine that can reach the guide repo.

This is a trust boundary, stated plainly: whatever that revision's `update.sh`
does runs in every session of the project with your permissions, and under
`claude -p` with no trust dialog. None of the three is optional — with any of
them missing the hook prints a line and runs nothing, and `tools/validate.py`
fails the project. The hook clones only at `CCGG_REF`, `update.sh` fetches only
that ref, and the sync is skipped with a printed line when the clone is not at
it or its working tree no longer matches it: an edited file, or anything
untracked under the directories `update.sh` copies wholesale. A tag or branch is
refused twice over — the hook skips the sync and the validator fails the project:
whoever owns the guide can move a name, and a 40-hex commit is the one form nobody can.

`.claude/ccgg-origins` is the other half. It lives outside the env block, so
re-pointing the sync at a different repository is a named change in a diff
rather than one line inside a settings file. The validator fails any
`CCGG_REPO` the record does not list, fails a `CCGG_REPO` with no record at all,
and cautions only when the record exists but lists nothing.

The hook does not read that in-tree record: a branch that adds the env block
can add the record beside it. It reads `~/.claude/ccgg-origins` (or
`$CLAUDE_CONFIG_DIR/ccgg-origins`), a file no repository ships, and clones or
syncs only a `CCGG_REPO` listed there. No record allows nothing, and the hook
prints a line saying so.
The session-start hook then runs `update.sh` on every session start, resume, and
compact: it pulls the guide's latest master and overwrites the **CCGG-owned**
files (skills, hooks, validator) in the project. Rules files you customized
(`AGENTS.md`, `CLAUDE.md`, `WORKING-CHARTER.md`, `settings.json`) are never
touched. Skill updates apply mid-session on the next invocation; behavior-rule
updates load at the next session start. Customized a CCGG skill in place?
Rename its directory (it becomes yours) or leave `CCGG_HOME` unset.
Run by hand without `CCGG_REF`, `update.sh` refuses a guide clone that is not on
the remote's default branch, so unmerged guide code never reaches a project.
Your own scripts the audit verifier may run go in
`.claude/hooks/audit-verifier-guard.local`, one path per line — the guard itself is
CCGG-owned and overwritten, that file is yours and never is.

### Skills everywhere, without a project (personal install)
Skills can also live in your personal Claude directory, where they load in every
session whatever folder Claude opens — useful for the workflow skills you want
on hand outside a wired repository:
```bash
./update.sh --user     # syncs into $CLAUDE_CONFIG_DIR, else ~/.claude/skills
```
This is a pull, not live sync: with no project there is no session-start hook to
run, so re-run it after pulling the guide. It copies **skills only** — hooks need
a `settings.json` to invoke them and installing project hooks globally would run
them in unrelated repositories, while the validator and catalog need a repository
to act on. A personal install therefore gives you the skills without the behavior
rules; wire the project itself to get both.

**A personal skill overrides the project's copy of the same name** — Claude Code
resolves a name clash as enterprise over personal over project
([skills reference](https://code.claude.com/docs/en/skills)). So in every wired
project on the machine, `/deploy`, `/ship`, `/wire` and the rest run the personal
copy, not the one the project pinned with `CCGG_REF`, and a personal copy left
behind by an older guide keeps running long after the projects moved on. Use the
personal install on a machine without wired projects, or keep it current with every
pull — never both unattended.

Neither mode ever deletes. A skill directory in the target that the guide does
not ship — one of yours, or what an upstream rename left behind — is reported and
left in place.

**Names matter here.** A personal skill whose name matches a Claude Code built-in
does not shadow it: the clash drops both, and takes the rest of the built-in set
with it. CCGG's own review skills are named `ccgg-code-review` and
`ccgg-security-review` for exactly this reason.

### 6. Adopt the working charter
```bash
cp WORKING-CHARTER.md /path/to/your-project/WORKING-CHARTER.md
```
`WORKING-CHARTER.md` is the standing agreement for every session: the pre-execution checks, how answers are phrased, when to ask instead of decide, the skill vetting rule, and the four-stage quality gate that wakes only for real code changes. Those rules are the core, in `.claude/references/charter-core.md`: CCGG's, kept current by `update.sh`, never edited in a project. `WORKING-CHARTER.md` imports it and holds the one section that is yours — replace **This repository** with your project's branch boundary, what must never break, and how to verify.

---

## Repository Structure

```
claude-code-generic-guide/
│
├── install.sh                   ← One-command install into another project
├── update.sh                    ← Live sync: push merged guide changes into installed projects
├── SYSTEM-OVERVIEW.md           ← Plain-language visual map of the whole system
├── AGENTS.md                    ← Master AI behavior rules (copy to your project)
├── CLAUDE.md                    ← Import bridge: how Claude Code loads AGENTS.md
├── MEMORY.md                    ← Global memory seed template
├── session-protocol.md          ← How to manage sessions for knowledge persistence
├── WORKING-CHARTER.md           ← Standing operating agreement: how the AI thinks, talks, and gates code
│
├── .claude/                     ← AI tooling configuration
│   ├── settings.json            ← Hook registration (SessionStart, UserPromptSubmit, UserPromptExpansion, PreCompact, SessionEnd, PreToolUse)
│   ├── references/              ← The charter's core (always loaded, by import) and on-demand companions (e.g. the code gate)
│   ├── skills/                  ← 32 reusable skill workflows
│   │   ├── commit/              ← Conventional commits
│   │   ├── pr/                  ← Pull request creation
│   │   ├── ccgg-code-review/         ← Systematic code review
│   │   ├── architecture/        ← System architecture design
│   │   ├── requirements/        ← Requirements gathering
│   │   ├── feature/             ← Feature definitions: schema, linter, tracker views
│   │   ├── testing/             ← Test suite generation
│   │   ├── debug/               ← Systematic debugging
│   │   ├── refactor/            ← Safe refactoring
│   │   ├── learn/               ← Knowledge capture
│   │   ├── standup/             ← Session summaries
│   │   ├── deploy/              ← Deployment workflow
│   │   ├── ccgg-security-review/     ← Security audit
│   │   ├── code-generation/     ← Production-ready code generation
│   │   ├── flush/               ← Session summary to memory log
│   │   ├── dream/               ← Memory consolidation
│   │   ├── skillify/            ← Workflow capture as new skill
│   │   ├── reconcile-docs/      ← One home per rule across documents
│   │   ├── decide/              ← Structured decisions with debate and records
│   │   ├── product-brief/       ← Product/app idea evaluation
│   │   ├── bonanza/             ← Money-making ideas: generators, blind gates, one move
│   │   ├── gbb/                 ← Vision-to-product design gap: council + GBB ladder
│   │   ├── git-steward/         ← Project bootstrap + automatic git lifecycle
│   │   ├── deploy-steward/      ← Deploy target (Railway) + execution obligation
│   │   └── ship/                ← One command: commit → push → PR → green CI → merge
│   └── hooks/                   ← Session lifecycle hooks
│
├── decisions/                   ← Durable decision records and product briefs
├── features/                    ← Feature definitions — what is being built, and when it is done
│
├── knowledge-base/              ← Seeded engineering wisdom (patterns, principles, pitfalls)
├── tools/                       ← the gate: validate.py, feature_lint.py, catalog.py, the audit scripts, and their tests
└── .github/workflows/           ← CI: runs the validator on every PR
```

---

## Available Skills

<!-- ccgg:skills:start -->
| Skill | Invoke | Purpose |
|-------|--------|---------|
| `architecture` | `/architecture` | System design with trade-off analysis |
| `bonanza` | `/bonanza` | "Money-making ideas: wide generation, blind gates, one sharpened move" |
| `ccgg-audit` | `/ccgg-audit` | Read-only three-layer audit with verified findings |
| `ccgg-code-review` | `/ccgg-code-review` | Multi-dimension review with severity levels |
| `ccgg-security-review` | `/ccgg-security-review` | OWASP-based security audit |
| `code-generation` | `/code-generation` | Production-ready implementation with critic pass |
| `commit` | `/commit` | Conventional commits with staged diff review |
| `debug` | `/debug` | Systematic root cause analysis |
| `decide` | `/decide` | "Structured decision: research, debate, durable record" |
| `deploy-steward` | `/deploy-steward` | Provision Railway, enforce "done = executing deployed" at every milestone |
| `deploy` | `/deploy` | Deployment with pre-flight checklist |
| `dream` | `/dream` | Consolidate session logs into the knowledge base |
| `efficiency` | `/efficiency` | Audit the project against the charter's token-efficiency rules |
| `eli10` | `/eli10` | Plain-words explanation or instructions, one ELI10 card at a time |
| `feature` | `/feature` | Feature idea into a checked, tracked definition |
| `flush` | `/flush` | Structured session summary written to the memory log |
| `gbb` | `/gbb` | "Vision-to-product design gap: research, stranger walk, design council, GBB ladder" |
| `git-steward` | `/git-steward` | Name a new project, create its GitHub repo, own the git lifecycle automatically |
| `learn` | `/learn` | Explicit knowledge capture to memory |
| `momentum` | `/momentum` | Drive a task to done — next step always named, blockers asked precisely |
| `pr` | `/pr` | PR creation with structured description |
| `product-brief` | `/product-brief` | "Evaluate a product/app idea: market research, Go/No-go/Pivot" |
| `reconcile-docs` | `/reconcile-docs` | "One home per rule: merge duplicated statements across docs" |
| `refactor` | `/refactor` | Safe refactoring with regression safety |
| `requirements` | `/requirements` | Vague idea → actionable spec |
| `ship` | `/ship` | "The whole finish line in one command: commit, push, PR, green CI, merge" |
| `skillify` | `/skillify` | Capture a completed workflow as a new skill |
| `standup` | `/standup` | Session summary / daily report |
| `testing` | `/testing` | Test suite generation (unit/integration/E2E) |
| `unslop` | `/unslop` | Strip AI writing patterns from prose, keeping every fact |
| `wire` | `/wire` | "Roll CCGG into another repo: install, live-sync config, validated PR" |
| `writing-guide` | `/writing-guide` | Hebrew and English writing rules |
<!-- ccgg:skills:end -->

---

## Knowledge Persistence System

The knowledge system has three layers:

### 1. Automatic (built-in)
- Auto memory: Claude writes and recalls per-project notes in `~/.claude/projects/<project>/memory/`; the index loads every session
- `CLAUDE.md` (importing `AGENTS.md`) and `~/.claude/CLAUDE.md` load every session
- Session-start, pre-compaction, and session-end hooks fire via `.claude/settings.json` — every session opens with repo health and memory pointers
- A context guard stops `/ccgg-audit`, `/gbb`, `/product-brief`, `/bonanza` and `/dream` once on a session already over 100k tokens, and warns past 300k — see [USER-MANUAL.md](USER-MANUAL.md#keeping-sessions-cheap)

### 2. Semi-automatic (you trigger it)
- `/flush` — write an LLM-generated session summary before compacting or closing
- `/dream` — consolidate scattered session logs into organized topics (run weekly)
- `learn` skill — capture a specific pattern or decision

### 3. Manual (curated)
- `MEMORY.md` in the repo — the seed you append to `~/.claude/CLAUDE.md`
- `~/.claude/CLAUDE.md` — global engineering principles, loaded every session
- Knowledge base entries in `knowledge-base/entries/`
- Decision records in `decisions/` — written by `/decide` and `/product-brief`, versioned in git

---

## Customizing for Your Project

### Project conventions (in AGENTS.md)
Edit the "Project Conventions" section of `AGENTS.md` with your actual stack:
```markdown
## Project Conventions
- Language: TypeScript (strict mode)
- Framework: Next.js 14
- Database: PostgreSQL via Prisma
- Tests: Vitest
- Branch: feature/<ticket-id>-description
```

### Adding skills
Create `.claude/skills/<name>/SKILL.md` with YAML frontmatter:
```markdown
---
name: my-workflow
description: [trigger description for auto-invocation]
purpose: [one-line catalog text]
---
# Steps
...
```
Then run `python3 tools/catalog.py --write` — the README/AGENTS tables and all
stated skill counts are generated from frontmatter, never edited by hand.

### Capturing learnings
After any significant session:
```
/flush           ← save session summary
/learn           ← capture key patterns
/dream           ← consolidate (weekly)
```

---

## Claude Code Reference

For the product itself — sessions, memory, skills, subagents, MCP servers, plugins,
hooks, settings — the source is the official documentation at
https://code.claude.com/docs. This repository does not mirror it: a copy goes
stale, and a stale copy is read as current.

---

## Philosophy

> Every session should be smarter than the last.

This infrastructure is built around one principle: **knowledge should compound**. Each debugging session, architecture decision, and discovered pattern is an asset. The goal is to make the AI's context richer over time — so that by month 3, it starts sessions knowing the project's architecture, conventions, and history, rather than starting from scratch every time.

