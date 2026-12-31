# User Manual — AI Development Infrastructure

**Version 1** — kept current with the repository; `git log USER-MANUAL.md` dates every change.

This manual explains how to install, configure, and use the generic AI development infrastructure in this repository. It is written for software developers who want an AI coding assistant that gets smarter the longer they use it.

---

## Table of Contents

1. [What This Is](#1-what-this-is)
2. [How It Works — The Big Picture](#2-how-it-works--the-big-picture)
3. [Prerequisites](#3-prerequisites)
4. [Installation](#4-installation)
5. [First Session — Getting Started](#5-first-session--getting-started)
6. [Skills Reference](#6-skills-reference)
7. [Memory System](#7-memory-system)
8. [Session Lifecycle](#8-session-lifecycle)
9. [Customizing for Your Project](#9-customizing-for-your-project)
10. [Critics and Knowledge Base](#10-critics-and-knowledge-base)
11. [Daily Workflow Cheatsheet](#11-daily-workflow-cheatsheet)
12. [Troubleshooting](#12-troubleshooting)

---

## 1. What This Is

This repository is a **plug-in infrastructure layer** you drop on top of any software project to give your AI coding assistant (Claude Code, GitHub Copilot CLI, or any compatible tool) the behavior of a senior principal engineer.

Out of the box, every AI session starts from zero — no memory of previous decisions, no knowledge of your codebase, no understanding of your conventions. **This infrastructure fixes that.**

What you get:

| Component | What it does |
|-----------|-------------|
| `AGENTS.md` | Tells the AI how to behave: professional, concise, self-critical |
| 32 Skill workflows | Step-by-step procedures for every common dev task |
| Memory system | Knowledge that persists and grows across every session |
| Session protocol | A ritual that turns sessions into compounding knowledge |
| Knowledge base | Pre-seeded engineering wisdom (patterns, principles, pitfalls) |
| Critics & knowledge base | Review rubrics inside the skills, plus seeded engineering wisdom in `knowledge-base/` |

**The core promise:** By month 3, your AI starts sessions knowing your project's architecture, conventions, and history — instead of starting from scratch every time.

---

## 2. How It Works — The Big Picture

```
┌─────────────────────────────────────────────────────────┐
│                    Your Project                          │
│                                                         │
│  ┌──────────┐   ┌─────────────┐   ┌────────────────┐   │
│  │ AGENTS.md│   │ .claude/    │   │ ~/.claude/     │   │
│  │          │   │ skills/     │   │ memory/        │   │
│  │ WHO the  │   │             │   │                │   │
│  │ AI is    │   │ WHAT it     │   │ WHAT it        │   │
│  │          │   │ can do      │   │ remembers      │   │
│  └──────────┘   └─────────────┘   └────────────────┘   │
│       ↓                ↓                   ↓            │
│  ┌───────────────────────────────────────────────────┐  │
│  │              AI Coding Assistant                  │  │
│  │         (Claude Code / Copilot CLI)               │  │
│  └───────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

**Three layers, working together:**

1. **Identity layer (`AGENTS.md`)** — Rules that shape every response. The AI behaves as a senior principal engineer: direct, self-critical, concise, and always extracting knowledge.

2. **Skills layer (`.claude/skills/`)** — Executable workflows. When you say "review this code" or "commit my changes," the AI follows a professional, step-by-step procedure instead of improvising.

3. **Memory layer (`memory/` in the repository)** — Persistent knowledge, committed with the code so it survives a throwaway cloud container. Decisions, patterns, and findings are saved between sessions. Each session builds on the last.

---

## 3. Prerequisites

| Requirement | Notes |
|-------------|-------|
| Claude Code **or** GitHub Copilot CLI | Either works. Claude Code: `npm install -g @anthropic-ai/claude-code`. Copilot CLI: install from VS Code. |
| Git | Required for version control skills |
| `gh` CLI (optional) | Required for PR and GitHub-related skills. Install: [cli.github.com](https://cli.github.com) |
| Memory feature enabled | See [Installation](#4-installation) |

---

## 4. Installation

**The fast way:** run `./install.sh /path/to/your-project` from this repo — it
performs steps 1–2 below in one command, never overwrites existing files, and
prints what remains for you. The manual steps, for understanding each piece:

### Step 1 — Copy `AGENTS.md`, `WORKING-CHARTER.md` and `CLAUDE.md` into your project

```bash
cp /path/to/this-repo/AGENTS.md /path/to/this-repo/WORKING-CHARTER.md /path/to/this-repo/CLAUDE.md /path/to/your-project/
```

All three are needed: Claude Code reads `CLAUDE.md` (which imports
`@AGENTS.md` and `@WORKING-CHARTER.md`); other assistants read `AGENTS.md`
directly. Without the bridge, Claude Code never loads the rules at all.

This is the single most important file. It immediately gives the AI professional behavior for your project. **Commit it to version control** so your whole team benefits.

> **Tip:** Edit the "Project Conventions" section at the bottom of `AGENTS.md` to describe your actual tech stack, test runner, branch naming, etc. The AI will follow these conventions automatically.

---

### Step 2 — Copy the `.claude/` directory

```bash
cp -r /path/to/this-repo/.claude/ /path/to/your-project/.claude/
```

This installs:
- All 32 skill workflows
- `settings.json`, which registers the session lifecycle hooks
- The hook scripts themselves (they reference only `$HOME`, so they are portable)

> **Tip:** Commit the whole `.claude/` directory to version control — skills, `settings.json`, and hooks are all portable.

---

### Step 3 — Memory needs no enabling

Memory is what makes sessions accumulate knowledge, and in Claude Code it is
on by default: Claude keeps per-project notes at
`~/.claude/projects/<project>/memory/` and loads the `MEMORY.md` index there
every session. Your curated context loads from `CLAUDE.md` and
`~/.claude/CLAUDE.md`. The `/flush` and `/dream` skills add the session-log
layer on top.

Verify what loaded in any session:
```
/context   ← lists the memory files in context
/memory    ← browse and edit them; toggle auto memory
```

---

### Step 4 — Seed your global memory

Append the engineering wisdom template to your user-level instructions:

```bash
cat /path/to/this-repo/MEMORY.md >> ~/.claude/CLAUDE.md
```

`~/.claude/CLAUDE.md` is loaded at the start of every session in every project, so this pre-loads principles about architecture, code quality, security, performance, and operations everywhere. **Edit this file anytime** (`/memory` opens it) — the next session picks up your changes.

---

### Step 5 — Verify installation

Start a new AI session in your project directory and ask:

```
what skills are available?
```

You should see the 32 installed skills listed (typing `/` also filters through everything invocable). Then:

```
what do you remember?
```

You should see the global engineering principles you seeded into `~/.claude/CLAUDE.md`.

If skills don't appear, check that `.claude/skills/` exists in the project root and that each `SKILL.md` has valid frontmatter — a malformed header fails silently. `python3 tools/validate.py` checks exactly this.

---

## 5. First Session — Getting Started

### Starting a session

```bash
# In your project directory:
claude

# Or with Copilot CLI:
# Open VS Code terminal and start a new Copilot chat
```

### The first thing to say

Tell the AI your goal for this session:

> "I want to build a user authentication system with email/password login. Start with requirements."

The AI will invoke the **requirements skill** automatically and walk you through a structured process.

### What the AI does automatically

- Reads `AGENTS.md` — knows your project conventions
- Searches memory — loads any relevant knowledge from previous sessions
- Selects the right skill — matches your request to the best workflow

---

## 6. Skills Reference

Skills are invoked by typing `/<skill-name>` or just describing what you want — the AI picks the right skill automatically.

---

### `/commit` — Git Commit

**Use when:** You want to commit changes.

**What it does:**
1. Inspects staged and unstaged changes
2. Determines the right commit type (`feat`, `fix`, `refactor`, etc.)
3. Writes a conventional commit message
4. Commits and confirms

**Examples:**
```
commit my changes
/commit
save my work
```

**Sample output:**
```
feat(auth): add JWT token refresh endpoint

Adds a POST /auth/refresh route that accepts a valid refresh token
and returns a new access token. Refresh tokens expire after 30 days.
```

---

### `/pr` — Pull Request

**Use when:** You want to create a GitHub pull request.

**What it does:**
1. Verifies all changes are committed
2. Pushes the branch if not already pushed
3. Generates a structured PR description (summary, changes, testing notes)
4. Creates the PR via `gh pr create`

**Examples:**
```
create a PR
open a pull request
/pr
```

---

### `/ccgg-code-review` — Code Review

**Use when:** You want professional feedback on code.

**What it does:**
Reviews code across 6 dimensions: correctness, security, performance, maintainability, test coverage, and style. Issues are categorized by severity:

| Level | Meaning |
|-------|---------|
| 🔴 BLOCKER | Must fix before merge |
| 🟡 IMPORTANT | Should fix — significant quality concern |
| 🔵 SUGGESTION | Optional improvement |
| ✅ GOOD | Acknowledges quality work |

**Examples:**
```
review my code
review the last commit
/ccgg-code-review
review PR #42
```

---

### `/architecture` — System Architecture Design

**Use when:** You need to design or plan a system.

**What it does:**
Follows a structured process:
1. Requirements extraction (scale, latency, constraints)
2. High-level component design
3. Technology choices with rationale and rejected alternatives
4. Trade-off analysis table
5. Risk identification
6. MVP scope definition

The architecture critic runs automatically — any critical issues are addressed before the design is presented.

**Examples:**
```
design an architecture for a real-time chat app
how should I structure a multi-tenant SaaS backend?
/architecture
```

---

### `/feature` — Feature Definition

**Use when:** You need to pin down what is being built and when it is done — before design, and before anyone opens an editor.

**What it does:**
Writes a definition into `features/<id>-<slug>.md` in one house schema: summary, problem, measurable outcome, scope, non-goals, Given/When/Then acceptance criteria, dependencies and risks, and open questions each carrying an owner and a blocking marker.

Then it checks itself. `tools/feature_lint.py` separates *errors* (a missing or empty required section — always fatal) from *gaps* (a placeholder left in, an outcome with no number, one acceptance criterion where two are needed — tolerated while the status is `draft`, fatal after it). CI runs the same check on every pull request, so a definition marked ready is a definition that passed.

It calls `/requirements` for the interview when detail is missing rather than asking the same questions twice, and renders paste-ready tracker views — a project overview, or one issue per scope bullet. Views are rendered, never posted: no tracker credentials, no API calls.

**The ledger — where mid-build ideas go.** The ninth section, `## Ideas and changes`, is append-only. Every idea, scope change, or cut raised while the work is in flight is written there in the turn it is raised, tagged `[open]`, `[in]`, `[deferred]` (with what it waits on) or `[dropped]` (with why). Capture is not deciding — `[open]` costs one line and never interrupts the build. At close-out the linter refuses `shipped` while any idea still reads `[open]`, which is what separates an idea consciously cut from one quietly forgotten. It exists because the conversation is the one part of this system that does not survive: it gets compacted, the session ends, the machine is recycled. The file survives all three.

Small changes are told to skip it: if two reasonable engineers would build the same thing from the request, no definition is written.

**Examples:**
```
/feature bulk invoice export
define this feature before we build it
what exactly are we building here?
/feature F001            (open, update, or re-check an existing definition)
```

---

### `/requirements` — Requirements Gathering

**Use when:** You have a vague idea and need to turn it into a specification.

**What it does:**
Conducts a structured interview to extract:
- The actual problem (not the stated solution)
- Success criteria
- MVP scope vs. v2 features
- User stories with acceptance criteria
- Constraints and open questions

Produces a spec document precise enough to implement without ambiguity.

**Examples:**
```
I want to build a notification system
help me plan this feature
/requirements
I have an idea for...
```

---

### `/testing` — Test Suite Generation

**Use when:** You need to write tests.

**What it does:**
Selects the appropriate test type (unit, integration, E2E), generates tests following the Arrange-Act-Assert structure, covers happy path + edge cases + failure paths, and integrates with your existing test framework.

**Examples:**
```
write tests for this function
add test coverage
/testing
unit tests for the auth module
```

---

### `/debug` — Systematic Debugging

**Use when:** Something is broken or not behaving as expected.

**What it does:**
Follows a systematic process:
1. Reproduce the bug reliably
2. Narrow the scope (binary search)
3. Form a hypothesis
4. Test the hypothesis
5. Find the root cause (not just the symptom)
6. Write a regression test

**Examples:**
```
this function isn't working
/debug
I'm getting a 500 error when...
why is this happening?
```

---

### `/refactor` — Code Refactoring

**Use when:** Code needs to be cleaned up without changing behavior.

**What it does:**
1. Writes characterization tests first (if none exist)
2. Identifies the specific problem (too long, duplicated, unclear, etc.)
3. Applies one refactoring at a time
4. Runs tests after each step
5. Commits each working step

**Examples:**
```
refactor this class
clean up this file
/refactor
this code is too complex
```

---

### `/learn` — Knowledge Capture

**Use when:** You discover something worth remembering for future sessions.

**What it does:**
Extracts the reusable principle (not just the raw fact), categorizes and tags it, and writes it to the appropriate memory file (project-specific or global).

**Examples:**
```
learn! the JWT library doesn't throw on missing claims
remember this pattern
/learn
```

**Format for explicit capture:**
```
remember: [principle] — reason: [why it matters]
remember globally: [universal principle]
```

---

### `/standup` — Session Summary

**Use when:** You want a summary of what was accomplished.

**What it does:**
Generates a structured standup report:
- ✅ Done
- 🔄 In Progress
- 🔜 Next
- 💡 Notes

**Examples:**
```
standup
what did we do today?
/standup
session summary
```

---

### `/deploy` — Deployment

**Use when:** You want to deploy to an environment.

**What it does:**
Runs through a pre-deployment checklist, executes the deployment (adapted to your platform), verifies the deployment succeeded, and monitors for the first 15 minutes.

**Examples:**
```
deploy to staging
/deploy
ship this
```

---

### `/ccgg-security-review` — Security Audit

**Use when:** You want to check code for security vulnerabilities.

**What it does:**
Reviews against the OWASP Top 10:
- SQL/command injection
- Broken authentication
- Sensitive data exposure
- Security misconfigurations
- Broken access control
- XSS
- Insecure dependencies
- Insecure deserialization
- SSRF

Findings are rated CRITICAL / HIGH / MEDIUM / LOW.

**Examples:**
```
security review
check for vulnerabilities
/ccgg-security-review
is this secure?
```

---

### `/ccgg-audit` — Read-Only Audit

**Use when:** You want to know what the repository's own gate cannot see — across the product code, the harness that steers the agent (rules, skills, hooks, settings), and the process around both.

**What it does:**
1. Runs the deterministic stage with no model: the validator, tests, hook registration in both directions, hidden characters in instruction files, frontmatter keys against the documented vocabulary, command references, network patterns in hooks, and the mutation probes in `tools/probes.txt`
2. Runs the red-team probes in `tools/redteam_probes.txt`: plants a marker in each content channel and measures whether it reaches what the model sees
3. Spawns six read-only specialist subagents (`.claude/agents/audit-*.md`, no execution tool) — harness, security, tests, spec conformance, consistency, red-team — that return candidate findings, each with a falsifier
4. Spawns the verifier, the only agent that executes, inside an isolated worktree with write tools removed, to reproduce every candidate or mark it unverified
5. Renders `CCGG-AUDIT-<stamp>/REPORT.md`, ordered by severity; an unverified finding can never be a blocker — the renderer refuses it

Never edits a tracked file. The report directory is ignored by git; keep one deliberately with `git add -f`. The catch rate of the probes runs in CI on every push, so a check the validator loses is a red build. Defined in [`features/F002-audit-skill.md`](features/F002-audit-skill.md).

**Headless, for a checkout you did not write:** `tools/audit_headless.py` runs the same steps with auto-discovery off, so the audited tree's hooks, settings, skills and agents never configure the run that reads it. The briefs are passed inline, built from the same `.claude/agents/` files, and the verifier's guard hook must come from a path you control rather than from the tree under audit. `.github/workflows/audit.yml` runs it on a manual dispatch or an `audit` label on a pull request against the default branch, posts the report as one pull-request comment, and pushes nothing. It needs an `ANTHROPIC_API_KEY` secret; without one, the deterministic half still runs.

**Scheduled or `/loop` runs in an installed project:** a skill that declares `allowed-tools` asks before it runs from a scheduled task or `/loop`, and `update.sh` never writes permissions. To let the audit run there, add `"Skill(ccgg-audit)"` to `permissions.allow` in the project's `.claude/settings.json` yourself. It only skips that prompt: the audit still starts only when someone types `/ccgg-audit`.

**Examples:**
```
/ccgg-audit
/ccgg-audit harness
/ccgg-audit tools/
```

---

### `/code-generation` — Production-Ready Implementation

**Use when:** You want code implemented to the full quality bar, not just "working".

**What it does:**
1. Reads existing patterns in the codebase first
2. Writes interface, happy path, edge cases, and explicit error handling in that order
3. Writes tests to the gate's stage-3 bar ([`.claude/references/code-gate.md`](.claude/references/code-gate.md))
4. Runs the code critic checklist before presenting — no unfixed BLOCKERs

**Examples:**
```
implement the refresh endpoint
write code for this
/code-generation
```

---

### `/flush` — Session Summary to Memory

**Use when:** A productive session is ending, or before `/compact`.

**What it does:**
1. Resolves the project's session-log directory, `memory/sessions/` in the repository
2. Gathers the session's facts from git and the conversation
3. Writes a structured summary: goal, what happened, decisions with rationale, files changed, open threads
4. Commits that one file on the session's own branch (never the default branch)
5. Prompts you to promote durable findings via `/learn`

**Examples:**
```
/flush
save this session
flush before we compact
```

---

### `/dream` — Memory Consolidation

**Use when:** Five or more session logs have accumulated, or weekly.

**What it does:**
1. Reads all session logs and the project `MEMORY.md`
2. Merges: dedupes (keeping the version with rationale), groups by section, flags contradictions and staleness instead of dropping them
3. Archives processed logs — nothing is ever deleted
4. Reports entries before → after and anything marked `[VERIFY:]`

Stops by itself if there are fewer than two logs to consolidate.

**Examples:**
```
/dream
consolidate memory
clean up what you know
```

---

### `/efficiency` — Token-Efficiency Audit

**Use when:** You want to know whether this project follows the charter's token-efficiency rules — or why sessions feel expensive.

**What it does:**
Runs four report-only checks: volatile content in auto-loaded files (cache poison), total auto-loaded context size against the ~15K-token budget, presence of the charter's subagent-isolation rule, and model-routing defaults in project conventions. Each finding comes with its concrete fix; it changes nothing by itself.

**Examples:**
```
/efficiency
audit token usage
check the context budget
```

---

### `/skillify` — Capture a Workflow as a Skill

**Use when:** You just finished a multi-step process the team will repeat.

**What it does:**
1. Checks the workflow deserves to be a skill (repeatable, not already covered)
2. Extracts the steps actually taken — including what went wrong, so the skill encodes the corrected path
3. Writes `.claude/skills/<name>/SKILL.md` in the house format and validates the frontmatter
4. Registers it in the catalog tables and reminds you to commit it

**Examples:**
```
/skillify
make this a skill
capture this workflow
```

---

### `/reconcile-docs` — One Home Per Rule

**Use when:** Two documents state the same rule differently, or duplication has crept across docs.

**What it does:**
1. Finds every statement of the rule, including rewordings
2. Picks the authoritative home; resolves conflicts before rewriting (never averages two versions)
3. Rewrites every other site as a reference, using verified-unique replacements
4. Re-sweeps for stragglers, then runs the repo's validator and states the evidence

**Examples:**
```
/reconcile-docs
these two files disagree
remove the duplication between the README and the manual
```

---

### `/decide` — Structured Decision

**Use when:** Choosing between tools, frameworks, or approaches; a go/no-go call; any "X vs Y" or "should we" question.

**What it does:**
1. Frames the decision (type, reversibility, stakes) and picks a light or full path
2. Recalls prior decisions from `decisions/` and memory before re-litigating anything
3. Elicits weighted criteria first, researches current options live (never from stale memory), then builds a trade-off table that always includes doing nothing
4. Debates the options through five personas (Champion, Skeptic, Economist, User Advocate, Operator) and answers every strongest objection in the synthesis
5. Writes a durable record to `decisions/` with a revisit trigger, and promotes the conclusion to memory

**Examples:**
```
/decide SQLite vs Postgres for this project
help me decide which auth provider to use
should we rewrite this service in Go?
```

---

### `/product-brief` — Product Idea Evaluation

**Use when:** You have an app, tool, or feature idea and want to know if it is worth building — before any spec is written.

**What it does:**
1. Classifies the idea and digs for the trigger behind it (the real problem)
2. Researches the market live: competitors, pricing, real differentiation
3. Runs the five-persona viability debate, then delivers an explicit **Go / No-go / Pivot** verdict — "maybe later" is not allowed
4. On Go, hands MVP definition to `/requirements` and links the spec
5. Records the brief in `decisions/` so a returning idea meets its old objections

**Examples:**
```
/product-brief a meal-planning app for shift workers
I have an app idea — is it worth building?
evaluate this feature idea
```

---

### `/bonanza` — Finding the Money Idea

**Use when:** You want a new way for a business to make money and do not have the idea yet. If the idea already exists, that is `/product-brief`; a choice between options is `/decide`.

**What it does:**
1. Settles what kind of request this is — one routing question, asked only when the request does not already say
2. Listens first: builds or refreshes a short fact sheet about the business in `ideas/`, every line tagged `[known]`, `[assumed]` or `[hoped]`, so the questions are answered once
3. Invents without judging: one generator per lens pack, each seeing the fact sheet and its own thinking tools and nothing else
4. Tests blind: a Logic judge that never saw how the ideas were born checks each in numbers, then a Caution judge bounds the loss and names the cheapest test; most ideas are killed, and the reasons are kept
5. Sharpens with you: one move, reduced to what is necessary, stated in one sentence
6. Leaves the decision to you — run the cheap test, park, or kill — writes the record to `ideas/`, and hands the move to `/product-brief`, `/decide` or `/feature`

A quick question takes the light path, in one thread. The full path fans out to subagents and starts only on your yes.

**Examples:**
```
/bonanza a small software business with forty paying customers
give me ways to grow revenue from the customers we already have
סיעור מוחות — רעיון לעשות כסף מהמוצר הקיים
```

---

### `/gbb` — Good, Better, Best: the Design Gap

**Use when:** The product works and is well built, but what users get feels far from the vision — layout, usability, knowing where you are. GBB is the gate for how it feels, the way the code gate is the gate for whether it is correct.

**What it does:**
0. `--intent`, before anything is built: writes the design intent in a designer's order of thought — who the person is, the environment that gives the best feel and the constraints it imposes, the feeling and the anti-feeling, the borrowed mechanisms from spectacular references, then colour roles, type scale, icon set, layout and reach, motion, voice — each with a reason and a measurable test. A surface is done when those tests pass in the running product, not when it renders
1. Captures the vision in the owner's words: north star, the feeling, the three moments that matter, and the products the owner considers spectacular
2. Researches live who the app is really for and in what context, the current platform conventions, the two nearest competitors, and how fields outside software — airports, cockpits, game tutorials — solve the product's hardest moment
3. Runs the product for real and walks it as a stranger with no instructions: every screen and state screenshotted, a spatial map of where you are and how you get back, five measured stranger tests recorded as a replayable walk
4. Convenes a ten-member design council — wayfinder, choreographer, editor, game designer, cognitive scientist, accessibility advocate, the stranger, brand director, craftsperson, usability specialist — each returning three ranked gaps, one Best move, and one kill question
5. Writes the ladder to `design/GBB-<slug>.md`: per moment, Good (now), Better (one feature), Best (spectacular, traced to a reference), each with the test that proves it; hands the top three to `/feature`
6. On `--rerun`, replays the walk, re-measures every test and promotes what passed — the old Better becomes the new Good, so the ladder never runs out of a top rung

**Examples:**
```
/gbb --intent the field-service app
/gbb the field-service app at http://localhost:3000
/gbb --screen checkout
/gbb --rerun
```

---

### `/git-steward` — Project Bootstrap & Automatic Git

**Use when:** Starting a new project that needs a name and a GitHub repo, or when you want git handled automatically from here on.

**What it does:**
1. For a new project: proposes 2–3 kebab-case names, initializes git with a stack-appropriate `.gitignore`, and creates the GitHub repository (private by default)
2. From then on, acts as standing steward: working branch before the first code change, a conventional commit (via `/commit`) at each verified milestone, a push after each commit
3. Offers `/pr` when work is review-ready — opening the PR is proposed, never assumed
4. Hard boundaries stay: no force-push, no direct pushes to main, no committing unverified work, no going public without your say-so

**Examples:**
```
/git-steward a CLI that tracks my reading list
set up git and a repo for this project
handle git for me automatically
```

---

### `/deploy-steward` — Deploy Target & Execution Obligation

**Use when:** Setting up where a project runs (Railway by default), or when a project has working code but no deploy target.

**What it does:**
1. Provisions Railway: `railway init`, a staging environment, secrets via `railway variables` (never git), a required health endpoint — after confirming plan/cost
2. Enforces the execution obligation: every milestone deploys to staging and must pass a health check and smoke test — "works on my machine" is not done
3. Hooks into the whole lifecycle: deployability is checked at brainstorm (`/product-brief`), definition (`/requirements`), design (`/architecture`), bootstrap (`/git-steward`), and ship (`/deploy`)
4. Production stays gated: explicit confirmation + the `/deploy` checklist; destructive acts (tearing down environments) always ask first

**Examples:**
```
/deploy-steward
set up deployment on railway
make this run in the cloud from day one
```

---

### `/ship` — One-Command Finish Line

**Use when:** The work is done and verified, and you want commit → push → PR → green CI → merge to happen without step-by-step prompts.

**What it does:**
1. Preflight: real changes exist, you're on a working branch, the quality gate is green — a red gate aborts the ship
2. Commits (via `/commit`), pushes with retry, opens or updates the PR (via `/pr`)
3. Watches CI and drives it to green — fixes failures rather than merging around them
4. Merges when CI is green, no conflicts, and no changes-requested review — typing `/ship` is your merge authorization for that one cycle
5. `/ship no-merge` stops after the PR opens; one summary report either way

**Examples:**
```
/ship
ship it
/ship no-merge
```

---

### `/wire` — One-Command CCGG Rollout

**Use when:** You want CCGG installed and live-synced in another of your repositories.

**What it does:**
1. Reaches the target repo (path or clone), branches off its default branch
2. Runs the guide's `install.sh` (never overwrites existing files), then merges the `CCGG_HOME`/`CCGG_REPO`/`CCGG_REF` env block into its settings so live sync is on from day one
3. Validates in the target and tests the session-start sync path
4. Opens the PR and reports the two human steps (project conventions, standing constraints); already-wired projects get update-only, never a re-install

**Examples:**
```
/wire my-other-project
install ccgg into cabicad
roll ccgg out to psychexpert
```

---

### `/momentum` — Drive a Task to Done

**Use when:** A task will span more than one turn, or a reply came back without a clear next step.

**What it does:**
1. Names the finish line first — `DONE = <observable end state>`
2. Lays a numbered ladder to it, each step marked `[me]` or `[you]`, `[you]` steps reordered around so they never block independent work
3. Runs every `[me]` step back to back — only four stops are legal (done, a decision that is genuinely yours, a `[you]` step everything now depends on, an unauthorized irreversible action)
4. Ends every reply with `NEXT →` / `THEN →` so the cheapest reply is "go"
5. Turns a real blocker into one precise form — BLOCKED / WHY / FORMAT / ON ARRIVAL / MEANWHILE — answered by pasting or clicking, never by composing prose

**Examples:**
```
/momentum
keep going
don't stop until it's done
what's the next step
```

**Note:** It layers on the charter's handoff rules and never overrides a boundary — branch scope, the code-module gate, and approval-gated deploys still stop the work, but the stop still ends with `NEXT →` naming what unblocks it.

### `/eli10` — Plain Words, One Card at a Time

**Use when:** A reply was hard to follow, you want to know what to do next, or you have steps to carry out yourself.

**What it does:**
1. Splits the last reply (or one item of it, or your steps) into the things you act on or decide
2. Orders them the way you should act — blocking first, optional last
3. Writes one card each: **What**, **Why**, **Watch out** (any hazard, before the action), **You do**, **Done when** — everyday words, no term left to look up
4. Gives steps you carry out one per turn when they can fail: reply `done` for the next, `stuck` to fix this one
5. Ends with a coded pick-list or a single next step, so you answer with `ok`, `go`, or codes like `1B`

**Examples:**
```
/eli10
eli10 one by one
why 2
/eli10 steps
```

**Note:** The card format and the reply codes (`ok`, `1A 2C`, `no 2`, `why 2`, `more`) are the fast-reply system in `.claude/references/dialogue.md`; every reply follows it, the skill just applies it on request.

### `/unslop` — Human Prose, Same Facts

**Use when:** A document, README, or reply reads like it was machine-written — filler openings, stacked hedges, "delve" and "leverage", bullets where one sentence would do.

**What it does:**
1. Takes a file, the last reply (the default), or text you paste
2. Fences off everything that is not prose — code, commands, paths, links, quotes, numbers — and never changes it
3. Cuts the patterns in its table, then rephrases only what cutting could not fix
4. Checks every fact of the original against the rewrite and puts back anything lost
5. Edits a file in place and shows a few before/after pairs; for a reply or pasted text, hands back the clean version

**Examples:**
```
/unslop
/unslop README.md
/unslop <paste a paragraph>
```

**Note:** It runs only when you type it — the model never rewrites your words unasked. Text that is already plain comes back with "nothing to cut".

### `/writing-guide` — Documents in Hebrew and English

**Use when:** You need a document that someone else will read and act on: a specification, a business plan, a proposal, a report, a procedure, a ticket or an email. It also loads by itself for any Hebrew text.

**What it does:**
1. Opens the rules that fit the text: structure and templates for a document, the Hebrew or the English file for the language, and the glossary for the terms
2. Asks for what is missing before it writes: the reader, what they must decide or do, what they already know, and the main message
3. Writes each language from the facts, so the Hebrew is not a translation of the English
4. Checks the draft against the yes-or-no checklist at the end of the skill, and corrects every "no"
5. Names what is still open in its message to you, never in the document itself

**Examples:**
```
/writing-guide proposal for a new customer portal, for the finance manager
/writing-guide rewrite docs/spec.md
תכתוב אפיון למסך ההזמנות
```

**Note:** The glossary covers software specifications, production, business, and kitchens and cabinets, so skip the parts that are not your field. The skill does not cover contracts, advertising, code or commit messages. `/unslop` cleans a text that already exists; this one sets the rules before the first sentence. The files are generated from the owner's guide, so a correction goes to the owner and not into the copy.

## 7. Memory System

Memory is the most powerful feature of this infrastructure. It is what makes sessions accumulate knowledge instead of resetting.

### Where memory lives

```
<your repo>/memory/
  PROJECT-MEMORY.md                  ← This project, consolidated by /dream
  sessions/
    2026-07-15-142233.md             ← Session summaries, one per /flush (UTC stamp)
    archive/                         ← Logs /dream has consolidated
~/.claude/CLAUDE.md                  ← Global (all projects)
```
Project memory is committed, so it travels with the code: a cloud session's container
can be thrown away without losing it, and anyone with the repository reads it. Keep
secrets out of it. Memory from before this layout, under `~/.claude/memory/<project>/`,
is migrated by the next `/dream`.

**The flush guard.** Whenever a reply ends with the session grown ~150k tokens since it
was last saved to `memory/sessions/` (or since the guard last asked),
`.claude/hooks/flush-guard.sh` sends the reply back
to run `/flush` first. `CCGG_FLUSH_GUARD=off` disables it; `CCGG_FLUSH_MIN_TOKENS`
moves the threshold.

### Saving to memory

**Automatic:** the session-end hook records only a timestamp. What makes a long session save itself is the flush guard above, which asks for `/flush` once the session is large enough to be worth it.

**Semi-automatic (recommended):** Run `/flush` before ending a session or before compaction. This generates a rich LLM-written summary of decisions, patterns, and findings — indexed and searchable.

**Manual — explicit fact:**
```
remember: always use parameterized queries in this codebase — reason: the ORM has a known escape issue with special characters
```

**Manual — global principle:**
```
remember globally: always enable strict mode in TypeScript — reason: catches null/undefined errors at compile time
```

**Manual — via skill:**
```
/learn
```

### Reading from memory

**Automatic:** At the start of each session, `CLAUDE.md`, `~/.claude/CLAUDE.md`, and the auto-memory `MEMORY.md` index are loaded; topic files are read on demand.

**Manual queries:**
```
what do you remember about this project?
what do you know about authentication in this codebase?
search memory for "database migration"
```

**Browse all memory files:**
```
/memory
```

### Consolidating memory (weekly task)

After 5+ sessions, run:
```
/dream
```

This consolidates scattered session logs into an organized, deduplicated knowledge base. Reduces noise and improves search quality.

### Memory quality rules

Good memory entries are:
- **Specific** — not "we use React" but "we use React 18 with the App Router — pages go in `app/`, not `pages/`"
- **Rationale-bearing** — include the *why*, not just the *what*
- **Durable** — written as permanent statements, not "today we decided X"

Bad memory entries:
- Vague or context-free
- Sensitive data (credentials, PII)
- One-off facts that won't repeat

---

## 8. Session Lifecycle

### Starting a session (checklist)

1. Open your project directory
2. Start the AI tool (`claude` or Copilot chat)
3. `CLAUDE.md` and the auto-memory index load automatically — verify with:
   ```
   what do you remember about this project?
   ```
4. State your goal for this session explicitly
5. Review any open work:
   ```
   git --no-pager log --oneline -10
   gh issue list --assignee @me
   ```

### During a session

**When context gets large:** Run `/compact` before the tool forces it:
```
/compact focus on [what's most important to preserve]
```

**When you discover something important:** Capture it immediately:
```
remember: [discovery] — reason: [why it matters]
```

Don't wait until the end of the session. Memory is most accurate when captured in the moment.

### Ending a session (checklist)

Run these before closing:

```
# 1. Flush session summary to memory
/flush

# 2. Capture key learnings
/learn

# 3. Commit any open work
/commit

# 4. Weekly: consolidate memory
/dream
```

### Resuming a session

```bash
# Continue the most recent session for this directory
claude -c

# Resume a specific session by ID
claude --resume <session-id>

# Browse all sessions (in TUI)
/resume
```

### The knowledge growth curve

| Time | What the AI knows |
|------|------------------|
| Day 1 | Global engineering principles (from `MEMORY.md`) |
| Week 1 | Your tech stack, architecture decisions |
| Week 2 | Bug patterns, API quirks, debugging paths |
| Month 1 | Team conventions, domain knowledge |
| Month 3+ | Deep project history — the AI "knows this codebase" |

---

## 9. Customizing for Your Project

### 1. Edit `AGENTS.md` — Project Conventions

Find the "Project Conventions" section and replace the example with your actual stack:

```markdown
## Project Conventions

- Language: TypeScript (strict mode)
- Framework: Next.js 14 (App Router)
- Database: PostgreSQL via Prisma ORM
- Tests: Vitest + React Testing Library
- Style: ESLint + Prettier (configured in root)
- Branch naming: feature/<JIRA-ticket>-short-description
- PR size limit: 400 lines (excluding generated/migration files)
- Commit format: conventional commits (see examples in git log)
```

### 2. Add your own skills

Create a new skill for any repeatable workflow:

```bash
mkdir -p .claude/skills/my-workflow
```

Create `.claude/skills/my-workflow/SKILL.md`:

```markdown
---
name: my-workflow
description: [What this does and when to invoke it — be specific about trigger phrases]
when_to_use: [trigger phrase 1], [trigger phrase 2]
---

# My Workflow

## Steps

1. [First step with specific commands]
2. [Second step]
3. [Verify it worked]
```

Or use the built-in skill creator:
```
/skillify
```

### 3. Capture project conventions in memory

After establishing a convention with your team, save it:

```
remember: we use kebab-case for API route paths (e.g. /user-profile not /userProfile) — reason: REST convention and consistent with our nginx config
```

### 4. Update global memory with your principles

Edit `~/.claude/CLAUDE.md` directly (or via `/memory`) to add your own engineering principles. Changes load at the start of the next session.

### 5. Project-specific AGENTS.md in subdirectories

For monorepos or projects with distinct parts, add AGENTS.md files in subdirectories:

```
my-repo/
  AGENTS.md              ← repo-wide rules
  packages/
    frontend/
      AGENTS.md          ← "Use React. Components in src/components/"
    backend/
      AGENTS.md          ← "Use Express. REST conventions."
```

Rules accumulate — the AI sees all of them, with deeper files taking precedence.

---

## 10. Critics and Knowledge Base

The AI's self-review rubrics and seeded engineering wisdom live inside the
structures that actually use them — there is no separate orchestration layer.
The identity and rules are `AGENTS.md` (loaded via `CLAUDE.md`); skill
selection is the assistant's native auto-invocation from each skill's
description; the operating agreement is `WORKING-CHARTER.md`.

### Critics (inside the skills that run them)

| File | Purpose |
|------|---------|
| `.claude/skills/ccgg-code-review/code-critic.md` | Full code review rubric: 6 dimensions, severity scale |
| `.claude/skills/architecture/architecture-critic.md` | Full architecture rubric: 7 dimensions, checklist |
| `.claude/skills/testing/strategy.md` | Test strategy by project phase, coverage targets by code type |
| `.claude/skills/learn/extraction-rules.md` | What to capture to memory, what to skip, entry format |
| `.claude/references/charter-core.md` | The charter's core, imported by `WORKING-CHARTER.md` — always loaded, synced by `update.sh`, never edited in a project |
| `.claude/references/code-gate.md` | The code gate in full: what each stage runs, the failure loop, scaling |
| `.claude/references/field-traps.md` | Specific mistakes already paid for — commands, git, checks, evidence — read with the gate |

Each is referenced from the file that uses it — a `SKILL.md`, or the charter
for `.claude/references/` — and travels with it when you copy `.claude/` into a
project. Rule files may link only at targets `install.sh` copies; the validator
enforces it, because a link to anything else breaks in every installed project.

### Knowledge base (`knowledge-base/entries/`)

Pre-seeded with engineering wisdom:

| File | Contents |
|------|----------|
| `architecture-patterns.md` | Monolith vs. microservices, CQRS, repository pattern, hexagonal architecture |
| `engineering-principles.md` | Naming, error handling, SRP, composition, fail fast, immutability |
| `common-pitfalls.md` | N+1 queries, race conditions, JWT attacks, IDOR, migration mistakes |
| `ai-infrastructure-lessons.md` | What broke when this repo's own mechanisms were tested against the live product |
| `agent-harness-patterns.md` | Execution and verification patterns confirmed against a second, independent agent harness |
| `harness-testing-patterns.md` | How to test the configuration layer that steers the agent: dead mechanisms, mutation probes, trust boundaries, verifier independence |
| `design-quality-patterns.md` | Why correctness gates ship "good enough", intent before build, evidence-based portraits, the design council, the ladder that moves the bar, design ownership that binds |

**Add your own entries** by creating new `.md` files in this directory. Use the same format:

```markdown
## [Category]

### [Topic Title]
**Principle**: [The rule in one sentence]
**Context**: [When this applies]
**Rationale**: [Why — the reasoning]
**Tags**: #tag1 #tag2
```

### Operating modes

The AI automatically selects a mode based on your request:

| Mode | Trigger words | What happens |
|------|--------------|-------------|
| **Planner** | "I want to build", "help me", vague idea | `/requirements` skill |
| **Architect** | "design", "structure", "how should I..." | `/architecture` skill + its critic file |
| **Builder** | "implement", "write code", "add feature" | `/code-generation` skill + the code critic |
| **Reviewer** | "review", "check my code" | `/ccgg-code-review` skill + its critic file |
| **Debugger** | "bug", "error", "not working" | `/debug` skill |

---

## 11. Daily Workflow Cheatsheet

### Starting work

```bash
claude -c                          # resume last session
```
```
what do you remember about this project?   # verify memory loaded
I want to: [your goal today]               # state the goal
```

### Which command, when

**Cost** is how much one run spends: **low** is a single pass over what is in
front of it, **medium** reads across the codebase, **high** launches subagents
or runs for many steps. **Fresh** means start it in a new session (`/flush`,
then `/clear`). Every step re-reads the whole conversation, so a high-cost
command on a long session costs several times what it costs on a fresh one.
Details for each command are in [section 6](#6-skills-reference).

**Plan**

| Command | Use it when | Cost |
|---------|-------------|------|
| `/requirements <idea>` | An idea is still vague and needs to become a spec | medium |
| `/feature <idea>` | A capability is clear enough to define and track to done | low |
| `/decide <question>` | Choosing between options: X vs Y, go/no-go. Reversible, low-stakes choices take the light path by themselves | medium, high on big calls |
| `/architecture <system>` | Designing something new, or restructuring across modules | medium |
| `/product-brief <idea>` | Deciding whether an app or feature is worth building at all | high, fresh |
| `/bonanza <business>` | Looking for a new way to make money, with no idea yet. Quick questions take the light path | medium on the light path; high, fresh on the full path |

**Build**

| Command | Use it when | Cost |
|---------|-------------|------|
| `/code-generation <what>` | Implementing a feature to the full quality bar | medium |
| `/debug <error>` | Something is broken and the cause is not obvious | medium |
| `/testing <target>` | A module needs tests, or coverage is thin | medium |
| `/refactor <target>` | Cleaning up structure without changing behavior | medium |
| `/momentum <task>` | A task will take several turns and must not stall | low overhead |
| `/eli10 [item]` | A reply, a list, or your steps need plain words, one at a time | low overhead |
| `/unslop [file]` | A doc or reply reads like AI wrote it | low |
| `/writing-guide [text]` | Writing a document, a ticket or an email for someone else, in Hebrew or English | low |

**Review** — scope every review to what changed; a whole-repo pass is the expensive exception

| Command | Use it when | Cost |
|---------|-------------|------|
| `/ccgg-code-review [PR or path]` | Before opening or merging a PR — reviews the diff | medium |
| `/ccgg-security-review <scope>` | A change touches auth, user input, secrets, file or network access, or dependencies | medium |
| `/ccgg-audit harness` | You changed rules, skills, hooks or settings — checks they fire, agree, and resist planted content (4 agents) | high, fresh |
| `/ccgg-audit process` | You want to know whether the tests and feature definitions prove what they claim (2 agents) | high, fresh |
| `/ccgg-audit product` | Security and test quality of the application code (2 agents) | high, fresh |
| `/ccgg-audit <path>` | One directory, all angles | high, fresh |
| `/ccgg-audit all` | Before a release or after a large harness change — all six specialists. Prefer running the layers one at a time | highest, fresh |
| `/efficiency` | Sessions feel expensive, or after adding to the always-loaded files | medium |
| `/reconcile-docs <topic>` | Two documents state the same rule differently | medium |
| `/gbb <app>` | The product works but feels worse than the vision | high, fresh |

**Ship**

| Command | Use it when | Cost |
|---------|-------------|------|
| `/commit` | Saving work as a conventional commit | low |
| `/pr` | Opening a pull request for review | low |
| `/ship` | The whole finish line: commit, push, PR, green CI, merge. Typing it authorizes the merge | medium |
| `/deploy <env>` | Releasing to an environment that already exists | medium |
| `/deploy-steward` | A project has no deploy target yet | medium |

**Set up and remember**

| Command | Use it when | Cost |
|---------|-------------|------|
| `/git-steward` | Starting a new project that needs a repo | low |
| `/wire <repo>` | Installing CCGG into another repository | medium |
| `/learn` or `remember: …` | Something non-obvious was just discovered | low |
| `/flush` | A task is finished, before `/clear` or ending the session | low |
| `/standup` | You need a summary of recent work | low |
| `/dream` | Weekly, or after five or more sessions without consolidation | high, fresh |
| `/skillify` | You just finished a workflow the team will repeat | low |

### Keeping sessions cheap

- **One task, one session.** Finished a task? `/flush`, then `/clear`. Mid-task
  and the session is long? `/compact`. `/clear` is cheaper: nothing is carried
  over and nothing has to be summarized.
- **The context guard enforces the worst case.** `.claude/hooks/context-guard.sh`
  blocks `/ccgg-audit`, `/gbb`, `/product-brief`, `/bonanza` and `/dream` once when the
  session already holds more than 100k tokens, and tells you to flush and clear.
  Type the command again to run it anyway. Past 300k tokens it shows one
  warning per 100k. `CCGG_CONTEXT_GUARD=off` disables it; the thresholds are
  `CCGG_HEAVY_MAX_TOKENS` and `CCGG_CONTEXT_WARN_TOKENS`.
- **Scope, then widen.** Audit one layer, review one diff. Widen only when the
  narrow pass finds something.
- **Check in sections.** For a large check, take one section at a time: its
  findings go to a file, you pick what to fix, and a section is not re-checked
  in the same session.
- **Never poll by hand.** Waiting on CI, a deploy or a build belongs in a
  background task that reports when it finishes, not in repeated status calls.

### Context management

```
/context               ← see what's loaded and how much context it uses
/flush then /clear     ← between tasks: save the summary, start clean
/compact [focus]       ← mid-task on a long session: compress history
/memory                ← browse and edit memory files
```

---

## 12. Troubleshooting

### Skills not appearing

```bash
# Verify the skills directory exists and every SKILL.md parses
ls .claude/skills/
python3 tools/validate.py
```

A skill with malformed frontmatter does not error — it just never loads.

Skills require a `SKILL.md` file inside each skill directory. Check that the file exists and has valid YAML frontmatter (`---` delimiters and `name`/`description` fields).

---

### Memory not working

In a session, run `/context` to see which memory files actually loaded, and
`/memory` to browse them. Auto memory can be toggled from `/memory` (it stores
`autoMemoryEnabled` in `~/.claude/settings.json`); check it was not switched
off. If a file is missing from `/context`, Claude cannot see it.

---

### AI not following AGENTS.md rules

Claude Code reads `CLAUDE.md`, not `AGENTS.md`. Check that the project root has
a `CLAUDE.md` importing `@AGENTS.md` and `@WORKING-CHARTER.md` (this repo ships one), then run `/context`
in a session and confirm the files appear under **Memory files**. If they are
listed and still ignored, make the instructions more specific — vague rules get
vague compliance.

---

### `/flush` not saving anything useful

Flush works best when the session has substantial history. If you just started or the session was compacted, flush will save minimal content. Use `/learn` for targeted knowledge capture instead.

---

### Context window fills up too fast

Use `/compact` proactively with a focus hint:
```
/compact focus on [the most important current context]
```

For very long sessions, `/compact` multiple times is fine. The project-root `CLAUDE.md` is re-injected after each compaction, so your standing instructions survive; conversation-only context does not, which is why `/flush` before compacting matters.

---

### The AI is ignoring my instructions

Check precedence order:
1. AGENTS.md rules (highest — always active)
2. Skill SKILL.md instructions (active when skill is invoked)
3. Your in-session prompt

If the AI is overriding your request, it may be following a rule in AGENTS.md that conflicts. Edit AGENTS.md to resolve conflicts.

---

### Knowledge is not accumulating across sessions

Verify you are:
1. Running `/flush` before ending sessions
2. Starting new sessions in the same directory (memory is directory-scoped)
3. Using `claude -c` to resume rather than starting a fresh session

Check what's in memory:
```bash
ls ~/.claude/projects/*/memory/           # auto memory — Claude's own notes
ls memory/sessions/                       # session logs written by /flush
```

---

## Quick Reference Card

| Task | Command |
|------|---------|
| Start AI | `claude` or `claude -c` (resume) |
| List skills | ask "what skills are available?" |
| Commit | `/commit` |
| Pull Request | `/pr` |
| Code review | `/ccgg-code-review` |
| Design system | `/architecture` |
| Gather requirements | `/requirements` |
| Write tests | `/testing` |
| Debug | `/debug` |
| Refactor | `/refactor` |
| Security audit | `/ccgg-security-review` |
| Save knowledge | `/learn` or `remember: ...` |
| Session summary | `/standup` |
| Save session | `/flush` |
| Consolidate memory | `/dream` |
| Browse memory | `/memory` |
| Compress context | `/compact [focus]` |
| Check what's loaded | `/context` |
| Create new skill | `/skillify` |

---

*For Claude Code itself — every feature, setting and command — see the official documentation at https://code.claude.com/docs.*
