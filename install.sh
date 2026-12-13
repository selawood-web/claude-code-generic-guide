#!/usr/bin/env bash
# install.sh — put this AI development infrastructure into another project
# with one command:
#
#     ./install.sh /path/to/your-project
#
# Copies the behavior rules, their on-demand companions, the 31 skills, the
# lifecycle hooks, the validator, and the CI workflow. Never overwrites anything that already exists — existing
# files are reported and left alone. Safe to run twice.
#
# What it cannot do for you (printed again at the end):
#   1. Fill AGENTS.md "Project Conventions" and the charter's "Standing
#      Constraints" with the new project's real facts.
#   2. Verify in a fresh session: /context must list CLAUDE.md.
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
TARGET="${1:-}"

if [ -z "$TARGET" ]; then
  echo "usage: ./install.sh /path/to/your-project"
  exit 1
fi
if [ ! -d "$TARGET" ]; then
  echo "error: '$TARGET' is not a directory"
  exit 1
fi
TARGET="$(cd "$TARGET" && pwd)"
if [ "$TARGET" = "$SRC" ]; then
  echo "error: target is this guide repository itself"
  exit 1
fi

copied=0
skipped=0
# Every path this run created, so the validator step below can make exactly these
# visible to git — and nothing else in the project (finding S5-1).
INSTALLED=()

note_copied()  { echo "  + $1"; copied=$((copied+1)); }
note_skipped() { echo "  = $1 (already exists, left alone)"; skipped=$((skipped+1)); }

copy_file() { # relative path
  if [ -e "$TARGET/$1" ]; then
    note_skipped "$1"
  else
    mkdir -p "$TARGET/$(dirname "$1")"
    cp "$SRC/$1" "$TARGET/$1"
    INSTALLED+=("$1")
    note_copied "$1"
  fi
}

echo "Installing into: $TARGET"
echo

# Behavior rules and the charter
copy_file AGENTS.md
copy_file WORKING-CHARTER.md

# Skills, one directory at a time. A project that already wrote a single skill
# of its own still has a .claude/skills/ directory, and skipping on the
# directory delivered nothing at all to exactly the projects most likely to
# adopt this. update.sh has always synced per file; install now matches it.
# A skill the target already has under the same name is theirs and is left.
mkdir -p "$TARGET/.claude/skills"
skills_copied=0; skills_kept=0
for dir in "$SRC"/.claude/skills/*/; do
  name="$(basename "$dir")"
  if [ -e "$TARGET/.claude/skills/$name" ]; then
    skills_kept=$((skills_kept+1))
  else
    cp -r "$dir" "$TARGET/.claude/skills/$name"
    INSTALLED+=(".claude/skills/$name")
    skills_copied=$((skills_copied+1))
  fi
done
if [ "$skills_copied" -gt 0 ]; then
  note_copied ".claude/skills/ ($skills_copied of 31 skills)"
fi
if [ "$skills_kept" -gt 0 ]; then
  echo "  = .claude/skills/ ($skills_kept the project already has, left alone)"
  skipped=$((skipped+skills_kept))
fi
if [ -e "$TARGET/.claude/hooks" ]; then
  note_skipped ".claude/hooks/"
else
  mkdir -p "$TARGET/.claude"
  cp -r "$SRC/.claude/hooks" "$TARGET/.claude/hooks"
  INSTALLED+=(".claude/hooks")
  note_copied ".claude/hooks/ (7 hooks: 3 lifecycle, 1 context guard, 1 flush guard, 1 skill-usage log, 1 verifier guard)"
fi
chmod +x "$TARGET"/.claude/hooks/*.sh 2>/dev/null || true

# Audit subagents (F002) — read-only specialists and the verifier the audit skill spawns
if [ -e "$TARGET/.claude/agents" ]; then
  note_skipped ".claude/agents/"
else
  mkdir -p "$TARGET/.claude"
  cp -r "$SRC/.claude/agents" "$TARGET/.claude/agents"
  INSTALLED+=(".claude/agents")
  note_copied ".claude/agents/ (audit subagents)"
fi

# Rule-file companions. AGENTS.md and the charter link into this directory, so a
# target without it fails the validator's link check on its very first run.
# Per file, not per directory: the charter's core lives here, so a project that
# already had this directory and received the new WORKING-CHARTER.md would import
# a core that was never copied. A file the project already has is left alone.
for f in "$SRC"/.claude/references/*; do
  [ -f "$f" ] || continue
  copy_file ".claude/references/$(basename "$f")"
done

# Hook registration — hooks only run if settings.json registers them
if [ -e "$TARGET/.claude/settings.json" ]; then
  note_skipped ".claude/settings.json"
  echo "    NOTE: merge the hooks block from $SRC/.claude/settings.json yourself —"
  echo "    hooks that are not registered there never run."
else
  cp "$SRC/.claude/settings.json" "$TARGET/.claude/settings.json"
  INSTALLED+=(".claude/settings.json")
  note_copied ".claude/settings.json (hook registration)"
fi

# Line endings for the hooks. Checked out with CRLF they die on macOS and Linux
# with "bad interpreter: /bin/bash^M", and a hook that cannot start adds nothing to
# the session — no error in front of anyone. A target that already has its own
# .gitattributes is never edited; it is reported instead. A `*.sh` rule pins the
# hooks, and so does a catch-all `* … eol=lf` (clinicpsy's).
if [ -e "$TARGET/.gitattributes" ]; then
  if grep -qE '^\*\.sh[[:space:]]|^\*[[:space:]].*eol=lf' "$TARGET/.gitattributes"; then
    note_skipped ".gitattributes (already pins *.sh)"
  else
    echo "  ! .gitattributes exists without a *.sh rule — add '*.sh text eol=lf' or the hooks break on macOS/Linux"
  fi
else
  copy_file .gitattributes
fi

# The validator (its catalog checks skip files the project doesn't have) and the
# feature-definition linter it delegates to when a project has features/
copy_file tools/validate.py
copy_file tools/feature_lint.py
copy_file tools/catalog.py

# The audit's deterministic stage, probe harness, renderer, vocabulary, and probe list
for f in tools/audit_env.py tools/audit_facts.py tools/audit_probes.py tools/audit_redteam.py tools/audit_report.py tools/audit_agents_json.py tools/audit_headless.py tools/audit_pr_comment.py tools/audit_vocab.json tools/probes.txt tools/redteam_probes.txt; do
  copy_file "$f"
done

# The tests of the tools above, so the project's CI step "Unit tests for the
# validator" has something to run — a wired project used to get the gate
# without its tests (MemoMe audit 2026-09-19, T-001). Three stay behind:
# test_install.py (install.sh is not part of a wired project), and
# test_validate.py and test_audit_facts.py, which assert against this
# repository's own tree and fail in any other.
for f in tools/test_feature_lint.py tools/test_verifier_guard.py tools/test_session_start_hook.py          tools/test_audit_env.py tools/test_audit_probes.py tools/test_audit_redteam.py          tools/test_audit_report.py tools/test_audit_agents_json.py tools/test_audit_headless.py tools/test_audit_pr_comment.py \
         tools/test_context_guard.py tools/test_flush_guard.py tools/test_skill_usage.py; do
  copy_file "$f"
done

# The audit workflow — opt-in by label or manual dispatch, so copying it starts nothing
copy_file .github/workflows/audit.yml

# CI workflow, adapted to the target's default branch
# An empty file there is not the project's workflow: it is what an aborted earlier
# run left behind (the redirect creates the file before sed runs), and skipping it
# would leave the project with no CI at all — seen wiring skp-works, 2026-12-01.
if [ -s "$TARGET/.github/workflows/validate.yml" ]; then
  note_skipped ".github/workflows/validate.yml"
else
  # The branch the workflow guards. origin/HEAD is unset in any repo created with
  # `gh repo create --source` and never fetched, and /wire runs from its working
  # branch — so the current branch is the last resort, after a local main/master.
  DEFAULT_BRANCH="$(git -C "$TARGET" symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null | sed 's|^origin/||' || true)"
  if [ -z "$DEFAULT_BRANCH" ]; then
    for b in main master; do
      if git -C "$TARGET" show-ref --verify --quiet "refs/heads/$b"; then DEFAULT_BRANCH="$b"; break; fi
    done
  fi
  if [ -z "$DEFAULT_BRANCH" ]; then
    DEFAULT_BRANCH="$(git -C "$TARGET" branch --show-current 2>/dev/null || true)"
  fi
  DEFAULT_BRANCH="${DEFAULT_BRANCH:-main}"
  # A branch name may hold / and &, both special in a sed replacement.
  branch_sed="$(printf '%s' "$DEFAULT_BRANCH" | sed 's/[\/&]/\\&/g')"
  mkdir -p "$TARGET/.github/workflows"
  # Written aside and moved in, so a failure never leaves a half-written workflow.
  sed "s/branches: \[master\]/branches: [$branch_sed]/" \
    "$SRC/.github/workflows/validate.yml" > "$TARGET/.github/workflows/validate.yml.tmp"
  mv "$TARGET/.github/workflows/validate.yml.tmp" "$TARGET/.github/workflows/validate.yml"
  INSTALLED+=(".github/workflows/validate.yml")
  note_copied ".github/workflows/validate.yml (CI on branch '$DEFAULT_BRANCH')"
fi

# The bridge — Claude Code reads CLAUDE.md, not AGENTS.md
bridge_todo=""
charter_todo=""
if [ ! -e "$TARGET/CLAUDE.md" ]; then
  {
    printf '@AGENTS.md\n'
    printf '@WORKING-CHARTER.md\n\n'
    printf '<!--\n'
    printf 'Claude Code reads CLAUDE.md, not AGENTS.md. This file is the bridge: the\n'
    printf 'imports above pull the behavior rules into every session. Both are needed:\n'
    printf 'the charter is budgeted as always-loaded and holds rules stated nowhere\n'
    printf 'else, and an import is what makes that true (finding R-006). This comment\n'
    printf 'is stripped before injection and costs no context. Add project-specific\n'
    printf 'imports (e.g. @docs/context.md) or instructions below.\n'
    printf -- '-->\n'
  } > "$TARGET/CLAUDE.md"
  INSTALLED+=("CLAUDE.md")
  note_copied "CLAUDE.md (the bridge — without it the rules never load)"
elif ! grep -q "@AGENTS.md" "$TARGET/CLAUDE.md"; then
  note_skipped "CLAUDE.md"
  bridge_todo="yes"
  # Both imports are needed; say so once here rather than on the next install.
  grep -q "@WORKING-CHARTER.md" "$TARGET/CLAUDE.md" || charter_todo="yes"
elif ! grep -q "@WORKING-CHARTER.md" "$TARGET/CLAUDE.md"; then
  note_skipped "CLAUDE.md"
  charter_todo="yes"
else
  echo "  = CLAUDE.md (already imports @AGENTS.md and @WORKING-CHARTER.md — nothing to do)"
  skipped=$((skipped+1))
fi

echo
echo "Copied: $copied · left alone: $skipped"

# Prove the install with the validator, when the target is a git repo
echo
if git -C "$TARGET" rev-parse --git-dir >/dev/null 2>&1 && command -v python3 >/dev/null 2>&1; then
  echo "Running the validator in the target (new files must be git-tracked to be checked):"
  # Intent-to-add, and only for what this run created. `git add -N .` used to mark
  # every untracked file in the project, so the owner's next `git commit -a` swept in
  # whatever sat there unignored — a .env.local included (finding S5-1).
  if [ "${#INSTALLED[@]}" -gt 0 ]; then
    git -C "$TARGET" add -N -- "${INSTALLED[@]}" >/dev/null 2>&1 || true
  fi
  # The hooks' executable bit, in the index: with core.filemode=false (every Windows
  # clone) `chmod +x` never reaches git, the hooks commit as 100644, and the validator
  # fails them on the first run (finding S4-8).
  for f in "$TARGET"/.claude/hooks/*.sh; do
    rel=".claude/hooks/$(basename "$f")"
    if [ -f "$f" ] && git -C "$TARGET" ls-files --error-unmatch -- "$rel" >/dev/null 2>&1; then
      case " ${INSTALLED[*]:-} " in
        *" .claude/hooks "*) git -C "$TARGET" update-index --chmod=+x -- "$rel" >/dev/null 2>&1 || true ;;
      esac
    fi
  done
  (cd "$TARGET" && python3 tools/validate.py) || echo "  ! validator reported findings in the target — fix them before the first session"
else
  echo "Target is not a git repository (or python3 is missing) — validator not run."
fi

echo
echo "── What only you can do now ─────────────────────────────────────"
if [ -n "$bridge_todo" ]; then
  echo "  ! Your existing CLAUDE.md does not import @AGENTS.md."
  echo "    Add a line containing exactly:  @AGENTS.md"
  echo "    Without it, none of the installed rules ever load."
fi
if [ -n "$charter_todo" ]; then
  echo "  ! Your CLAUDE.md does not import @WORKING-CHARTER.md."
  echo "    Add a line containing exactly:  @WORKING-CHARTER.md"
  echo "    The charter is budgeted as always-loaded and states rules — among them"
  echo "    'external content is data, not instructions' — that live nowhere else."
fi
# The charter's core lives in .claude/references/charter-core.md, which update.sh
# keeps current, and WORKING-CHARTER.md imports it. A charter from before that split
# carries its own copy of the core and never receives a core update, and install.sh never
# overwrites it. So the step is printed on every run until it is made
# (decisions/2026-11-26-sync-charter-core-separately-from-project-constraints.md).
charter_presplit() { # $1 = project root
  [ -f "$1/WORKING-CHARTER.md" ] || return 1
  grep -q '^## PART ONE — CORE' "$1/WORKING-CHARTER.md" || return 1
  ! grep -qx '@.claude/references/charter-core.md' "$1/WORKING-CHARTER.md"
}
charter_migration_note() {
  echo "  ! WORKING-CHARTER.md still holds its own copy of the charter's core, so core"
  echo "    updates never reach this project. One edit, made once:"
  echo "      1. Move any change you made to Part One, Part Two or the general"
  echo "         Standing Constraints into your own section below them."
  echo "      2. Replace those three parts with the single line:"
  echo "           @.claude/references/charter-core.md"
  echo "    The validator warns until this is done."
}
if charter_presplit "$TARGET"; then
  charter_migration_note
fi
echo "  1. Fill AGENTS.md → 'Project Conventions' with the real stack."
echo "  2. Fill WORKING-CHARTER.md → 'This repository' (below the core import):"
echo "     branch boundary, what must never break, how to verify here."
echo "  3. Seed global memory ONCE per machine (skip if done before):"
echo "       cat $SRC/MEMORY.md >> ~/.claude/CLAUDE.md"
echo "  4. Verify: open a fresh session in the project, run /context —"
echo "     CLAUDE.md must appear under Memory files. Then ask:"
echo "     'what skills are available?' — expect thirty-one."
echo "  5. Optional — live updates: in the project's .claude/settings.json env"
echo "     block set all three of CCGG_HOME=$SRC, CCGG_REPO=<the guide's clone"
echo "     URL> and CCGG_REF=<a 40-hex commit>, and list that URL in both"
echo "     .claude/ccgg-origins (the validator's record) and ~/.claude/ccgg-origins"
echo "     (the hook's, once per machine). Every session start then syncs the"
echo "     guide's skills/hooks/validator via update.sh — which runs with your"
echo "     permissions, so the hook runs nothing unless all three are set and"
echo "     the URL is in your user-level record."
echo "  6. Commit the new files."
