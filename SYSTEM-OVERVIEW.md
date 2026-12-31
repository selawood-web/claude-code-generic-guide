# System Overview — Every Session Smarter

A plain-language map of the AI development system in this repository: every part,
what it is for, how it behaves, and the one idea that connects it all.

---

## The idea: knowledge should not evaporate

Normally, every AI session starts from zero. You explain your project, your rules,
your past decisions — and when the session ends, all of it is gone. Next time, you
explain again.

This system fixes that with three moves:

1. **Rules load automatically.** The AI starts every session already knowing how to
   behave and what this project is.
2. **Knowledge gets written down.** Decisions, lessons, and workflows are saved as
   files, so the next session can read them.
3. **A robot checks everything.** An automatic validator makes sure the whole system
   stays true — nothing documented that doesn't exist, nothing existing that isn't
   documented.

One rule holds it together: **every rule lives in exactly one place**, and every
other document points to it. Two copies of the same rule always drift apart — so
there are never two copies.

---

## Flow 1 — The session loop

A session is a loop. It opens with automatic context, work happens through skills,
knowledge is saved, and the session closes — leaving the next session with more to
start from than this one had.

```mermaid
flowchart LR
    A["Session starts<br/><i>rules + memory load</i>"] --> B["Work<br/><i>32 skills, quality gate</i>"]
    B --> C["Save knowledge<br/><i>learn · flush</i>"]
    C --> D["Session ends<br/><i>hook leaves a marker</i>"]
    D -. "the next session starts<br/>already knowing what this one learned" .-> A
```

---

## Flow 2 — The rules chain: how the AI knows how to behave

The AI's personality and rules are four files that load in a chain at the start of
every session. The first arrow in this chain is the most important line in the
repository: Claude Code only reads a file called `CLAUDE.md`, so without that little
bridge file — which imports both `AGENTS.md` and the charter — none of the rules would
load at all. (For months, it was missing — and
nobody could tell. An automatic check now guards it forever.)

The charter itself is two files. Its core — how to think, talk, end a turn and gate
code — is the guide's, lives in `.claude/references/`, and is kept current by the sync.
`WORKING-CHARTER.md` imports it and holds only the project's own constraints, so a
better core reaches every project without touching what the project wrote.

```mermaid
flowchart LR
    CM["<b>CLAUDE.md</b><br/><i>the bridge</i>"] == "imports" ==> AG["<b>AGENTS.md</b><br/><i>what applies here</i>"]
    CM == "imports" ==> WC["<b>WORKING-CHARTER.md</b><br/><i>this project's own constraints</i>"]
    WC == "imports" ==> CC["<b>.claude/references/charter-core.md</b><br/><i>how to operate — synced from the guide</i>"]
    AG -- "refers to" --> WC
    GL["<b>~/.claude/CLAUDE.md</b><br/><i>your global principles</i>"] -- "loads" --> S["The session<br/><i>starts with all of this<br/>already in its head</i>"]
    AM["<b>Auto memory index</b><br/><i>notes the AI wrote itself</i>"] -- "loads" --> S
    AG -- "loads" --> S
```

The division of labor is simple: **the charter says *how* to work** (think before
acting, speak plainly, ask only when it matters, check every skill before trusting
it), and **`AGENTS.md` says *what applies here*** (this project's conventions, the
skill catalog, the memory layout). Where they overlap, the charter wins.

---

## Flow 3 — The quality gate: how code changes are protected

The charter includes a "code module" that sleeps until a real code change happens —
a feature, a bug fix, a refactor. Then it wakes and forces every change through four
stages, in order, no stage skipped. If any stage fails, the work is thrown away, the
original state is restored, and the whole gate runs again from the top. Three tries
maximum — after that, the AI stops and writes a diagnosis instead of forcing it.

```mermaid
flowchart LR
    D1["1 · Draft<br/><i>smallest working change</i>"] --> D2["2 · Static analysis<br/><i>linter, types, security</i>"]
    D2 --> D3["3 · Tests<br/><i>edge cases + failure path</i>"]
    D3 --> D4["4 · Requirements<br/><i>each need → its proof</i>"]
    D3 -. "any failure: restore the original,<br/>start over at Draft (3 tries max)" .-> D1
```

There is a second gate, outside the AI entirely: **the main branch only changes
through a pull request that the owner merges**. The AI proposes; the human decides.

---

## The workers: 32 skills

A skill is a written procedure the AI follows instead of improvising — like a
checklist an experienced engineer would use. Each triggers when you type its command
or just describe what you want. Before relying on any skill, the AI runs the
charter's **skill checker**: does it fit this task, does it work on our real input,
does it stay inside the project's boundaries? A skill that fails gets dropped, with
one line of explanation.

### Decide — choosing what to build, and with what

| Skill | Goal | Behavior |
|-------|------|----------|
| `/decide` | A researched, debated, recorded decision | Criteria before options, live research before recommending, five personas argue, and the choice lands in `decisions/` with a revisit trigger |
| `/bonanza` | Find a new way for a business to make money | Listens first and keeps a tagged fact sheet, then generators invent without judging, a Logic judge and a Caution judge test blind and kill most of the list, and the owner leaves with one move in one sentence, a cheap test, and a record in `ideas/` that keeps what was killed and why |
| `/product-brief` | Know if an idea is worth building | Market research, viability debate, an explicit Go / No-go / Pivot verdict — the spec is only written on Go |
| `/gbb` | Close the gap between the vision and how the product feels | Writes the design intent before anything is built — who, environment, feeling, then colour, type, icons, motion and voice with a test each — then researches who it is for, walks the running product as a stranger, runs a ten-member design council, and returns a Good / Better / Best ladder with a measured test per rung, replayed on every rerun, so the bar moves only on a real change |

### Build — from vague idea to working code

| Skill | Goal | Behavior |
|-------|------|----------|
| `/feature` | Pin down what is being built, and when it is done | Writes the definition into `features/`, then a linter checks it — missing sections fail, gaps are allowed only while it is a draft, and an idea raised mid-build is appended to the file's ledger rather than left in the chat |
| `/requirements` | Turn a vague idea into a precise spec | Digs for the real problem first — users describe solutions, not problems |
| `/architecture` | Design the system | Extracts requirements, weighs trade-offs, prefers the simplest design that works, then runs its critic checklist |
| `/code-generation` | Production-ready code, not just "it runs" | Interface first, then happy path, edge cases, errors, tests — then the critic |
| `/testing` | Tests that catch real bugs | Picks the right test type; covers happy path, edge cases, and the failure path |
| `/debug` | Find the root cause, not the symptom | Reproduce → hypothesis → one change at a time → regression test that fails before the fix |
| `/refactor` | Improve code without changing behavior | Tests first as a safety net, then small verified steps |

### Ship — getting work reviewed and released

| Skill | Goal | Behavior |
|-------|------|----------|
| `/commit` | Clean, meaningful commits | Inspects the diff, writes a conventional message where the body explains *why* |
| `/pr` | A reviewable proposal | Pushes the branch, writes a structured description of what changed and why |
| `/ccgg-code-review` | Catch problems before merge | Six dimensions in priority order; findings rated blocker / important / suggestion — and calls out what's done well |
| `/ccgg-security-review` | Find exploitable weaknesses | OWASP-based audit; flags only what it is confident about, rated by severity |
| `/ccgg-audit` | Know what the gate cannot see | Deterministic checks and mutation probes first, then read-only specialist agents, then a verifier that reproduces every finding inside a worktree — never edits a tracked file |
| `/deploy` | Ship safely | Pre-flight checklist, a known rollback plan before anything moves, verification after |
| `/git-steward` | Git handled automatically | Names a new project, creates its GitHub repo, then commits at verified milestones and pushes — destructive acts always ask first |
| `/deploy-steward` | Every milestone runs deployed | Provisions Railway at bootstrap, then deploys each milestone to staging and health-checks it — "works on my machine" is not done |
| `/ship` | The finish line in one word | Commit, push, PR, CI to green, merge — one report at the end; a red gate, conflict, or changes-requested review always stops it |

### Remember — the memory system, where "smarter" comes from

| Skill | Goal | Behavior |
|-------|------|----------|
| `/learn` | Keep a lesson forever | Extracts the reusable rule (not just what happened) and saves it with its reason and tags |
| `/flush` | Save the session before it's lost | Writes a structured summary — goal, decisions with reasons, open threads — to the session log |
| `/dream` | Turn piled-up logs into organized knowledge | Merges, removes duplicates, flags contradictions — never deletes sources, only archives them |
| `/momentum` | Never stall halfway | Every reply names the next step, work continues until the whole task is done, and a blocker arrives as one precise, answerable request |
| `/eli10` | Understand it on the first read | Re-explains the last reply, a list, or a set of steps as plain-words cards, one by one, each with what to do and how to tell it worked |
| `/unslop` | Text that reads like a person wrote it | Strips filler, hedges, inflated words and formula structure from prose — a file, the last reply, or pasted text — checks every fact survived, and never touches code |
| `/writing-guide` | Documents a reader can act on, in Hebrew or English | Loads the rules for the kind of text and its language, writes each language from the facts, and checks the draft against a final checklist before handing it over |
| `/standup` | A clear progress report | Done / in progress / next / notes — specific and verifiable, never "worked on X" |

### Evolve — the system improving itself

| Skill | Goal | Behavior |
|-------|------|----------|
| `/skillify` | Turn a workflow that worked into a new skill | Checks it's worth keeping, writes the procedure *including what went wrong*, adds it to the catalog |
| `/reconcile-docs` | One home per rule | Finds every restatement, picks the authoritative home, turns the rest into references — then sweeps again, because drift always hides in more places than the first search finds |
| `/efficiency` | Spend tokens where judgment lives | Audits the auto-loaded context for cache stability, subagent isolation and model right-sizing, and reports concrete fixes |
| `/wire` | CCGG rolled into another repo in one command | Installs, adds the live-sync env config, validates in the target, opens the PR — already-wired projects get update-only |

---

## The automation: six hooks that run by themselves

A hook is a small script the system runs automatically at fixed moments — no one
has to remember anything.

| Hook | When it runs | What it does |
|------|-------------|--------------|
| **Session start** | The moment a session opens | Syncs CCGG-owned files from the guide clone when `CCGG_HOME`, `CCGG_REPO` and `CCGG_REF` are all set (so merged guide PRs reach every session; any one of them missing and it runs nothing), runs the validator and shows the repo's health, points at the last session log in `memory/sessions/` and asks for `/dream` once five pile up, and counts open decision records and open feature-ledger ideas. In a project without these tools, it stays silent |
| **Before compaction** | Just before the AI compresses its conversation history | Tells the compaction model what the summary must keep — boundary, decisions, gate state, open threads — so the facts whose loss causes re-work survive the compression |
| **Session end** | The session closes | Leaves a timestamped marker, per project, that the next session's start hook reads back |
| **Context guard** | Every prompt, and every typed command | Stops a heavy command (`/ccgg-audit`, `/gbb`, `/product-brief`, `/bonanza`, `/dream`) once when the session is already over 100k tokens and names the cheaper path — `/flush`, `/clear`, run it again; past 300k it warns once per 100k. Typing the command again runs it anyway |
| **Flush guard** | Each time a reply ends | Whenever the session has grown ~150k tokens since it was last saved (or since it last asked), sends the reply back to run `/flush` first — so a long session saves itself instead of waiting for someone to remember |
| **Skill usage** | Each time a skill runs, typed or called by the AI | Appends the skill's name to a local log; `/flush` copies the tally into the session log, and `/efficiency` uses it to name skills that never run. Prints nothing |

A seventh hook script, the audit verifier's guard, is registered too, but scoped to one
subagent: `.claude/settings.json` runs it on that agent's Bash only, the agent's own
definition declares it again for headless runs, and it refuses write-shaped commands
only while that agent runs.

---

## Flow 4 — Memory: where knowledge actually lives

```mermaid
flowchart LR
    S["This session<br/><i>works, decides, discovers</i>"] -- "learn:<br/>durable facts" --> MM
    KB["<b>Knowledge base</b><br/><i>knowledge-base/entries/<br/>seeded lessons, read on demand</i>"]
    S -- "flush:<br/>session summary" --> SL["<b>Session logs</b><br/><i>memory/sessions/ in the repo,<br/>committed by flush</i>"]
    S -- "automatic" --> AM["<b>Auto memory</b><br/><i>notes Claude writes by itself</i>"]
    SL -- "dream" --> MM["<b>PROJECT-MEMORY.md</b><br/><i>memory/ in the repo,<br/>organized reference</i>"]
    KB -.-> N["The next session<br/>reads all of it back"]
    MM -.-> N
    AM -.-> N
```

> **One honest caveat:** when the AI runs in a temporary cloud computer, everything
> outside the repository dies with the machine — auto memory included. That is why
> session logs and consolidated memory are committed under `memory/`, beside the
> knowledge base, the documents and the commit messages. The repo is the memory that
> cannot be lost, once the branch carrying it is pushed.

---

## The guard: a robot that keeps the system honest

The most dangerous failures here are *silent* ones: a skill with a broken header
simply never loads, a hook without registration simply never runs, and nothing tells
you. So one small program — `tools/validate.py` — checks the whole system, and an
automatic pipeline runs it on every proposed change. Nothing reaches the main branch
while any check fails.

It checks: no empty documents · every link goes somewhere real · every anchor
exists · every skill's header parses · every skill is in every catalog · stated
counts match reality · settings files parse · the `CLAUDE.md` bridge exists · hooks
are executable and valid · every feature definition meets its schema · every audit
subagent keeps its read-only boundary.

The list itself has a story: several checks exist because that exact failure
happened once and was caught by hand. The system's rule is that **a problem found
twice by a human becomes a check run forever by the machine**.

---

## Who does what

| Role | Responsibility |
|------|----------------|
| **You (the owner)** | Decide. Every change reaches the main branch only through a pull request you merge. Judgment calls — what to delete, what to rewrite — are always yours |
| **The AI** | Works by the charter: thinks before acting, verifies before claiming, asks all its questions at once as coded pick-lists, explains in plain-words cards, escalates instead of proceeding on anything destructive |
| **The 32 skills** | Written procedures for repeatable work — each checked for fit before it is trusted |
| **The 6 hooks** | Run automatically at session start, before compaction, at session end, on every prompt (the context guard), as each reply ends (the flush guard), and whenever a skill runs (the usage log) — the part of the system that needs no one to remember it |
| **The validator + CI** | Check every proposed change against every check in `tools/validate.py` and block anything broken from reaching the main branch |
| **The knowledge base** | The permanent lessons — including the lessons learned while building this very system |

---

## Why it is built this way

Every piece follows from one demand: **everything documented must actually run, and
everything that runs must be documented.** When this system was first examined, half
of it was beautiful intention — hooks nothing executed, commands that didn't exist,
a rules file the AI never read. Rebuilding it meant testing every claim against the
real product, wiring what was dead, deleting what was fiction, and then installing
the validator so the gap between story and reality can never quietly open again.

The result is a system that practices what it preaches — and that used its own tools
to build itself: its lessons were saved with `/learn`, its sessions logged with
`/flush`, its newest skill created by `/skillify` from the very workflow that fixed
it.
