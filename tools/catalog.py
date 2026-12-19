#!/usr/bin/env python3
"""Generate the skill catalogs from skill frontmatter — one command, zero drift.

Sources of truth: each skill's `name` and `purpose` frontmatter keys in
.claude/skills/*/SKILL.md. From those this script rewrites:

  - the skills table in README.md and AGENTS.md, inside the
    `<!-- ccgg:skills:start -->` / `<!-- ccgg:skills:end -->` markers
  - every stated skill count in README.md, USER-MANUAL.md,
    SYSTEM-OVERVIEW.md, and install.sh (plus install.sh's spelled-out count)

Files without the markers keep their tables untouched (a downstream project's
own README); files that are absent are skipped. Long-form docs (USER-MANUAL
per-skill entries, SYSTEM-OVERVIEW group tables) stay hand-written — this
script only maintains the mechanical surface. `tools/validate.py` remains the
enforcement; this is the fixer.

Usage:
  python3 tools/catalog.py            # check: exit 1 if anything is stale
  python3 tools/catalog.py --write    # apply the regeneration
"""
from __future__ import annotations

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

START, END = "<!-- ccgg:skills:start -->", "<!-- ccgg:skills:end -->"

COUNT_RE = re.compile(
    r"\b(\d+)(\s+(?:production-ready\s+|reusable\s+|installed\s+)?[Ss]kill(?:s\b| workflows\b))"
)
WORDS = {
    18: "eighteen", 19: "nineteen", 20: "twenty", 21: "twenty-one",
    22: "twenty-two", 23: "twenty-three", 24: "twenty-four", 25: "twenty-five",
    26: "twenty-six", 27: "twenty-seven", 28: "twenty-eight", 29: "twenty-nine",
    30: "thirty", 31: "thirty-one", 32: "thirty-two", 33: "thirty-three",
    34: "thirty-four", 35: "thirty-five",
}


# Exit codes are a contract: update.sh reads them to tell an operator what
# happened. Conflating them is what made a crash read as "tables are stale"
# and sent the operator to a command that crashed again.
EXIT_CURRENT, EXIT_STALE, EXIT_UNREADABLE = 0, 1, 2


def read_skills() -> tuple[list[tuple[str, str]], list[str]]:
    """The skills this tool can render, and the paths it cannot.

    A skill missing `name` or `purpose` is not always a defect of this
    repository's making: update.sh leaves a project's own skills in place by
    design, and one of those need not carry CCGG's house keys. Exiting on the
    first such file turned an ordinary sync into a crash, which update.sh then
    reported as stale tables.

    Returning the unreadable paths instead lets the caller say which file is
    the problem. It does not make them harmless: a count computed from a
    partial list is wrong, so main() refuses to write anything while any
    remain.

    So a project's own skill falls back to the keys Claude Code itself reads:
    its directory for a missing `name` (the product's own default) and the first
    sentence of `description` for a missing `purpose`. Refusing it outright made
    every installed project's CI fail the moment it added an ordinary skill
    (finding S4-1). Unreadable now means no purpose and no description either.
    """
    skills, unreadable = [], []
    for path in sorted(glob.glob(os.path.join(ROOT, ".claude/skills/*/SKILL.md"))):
        text = open(path, encoding="utf-8", errors="replace").read()
        name = re.search(r"^name:\s*(\S+)", text, re.M)
        purpose = re.search(r"^purpose:\s*(.+?)\s*$", text, re.M)
        description = re.search(r"^description:\s*[\"']?(.+?)[\"']?\s*$", text, re.M)
        if purpose:
            summary = purpose.group(1)
        elif description:
            summary = first_sentence(description.group(1))
        else:
            unreadable.append(os.path.relpath(path, ROOT))
            continue
        label = name.group(1) if name else os.path.basename(os.path.dirname(path))
        skills.append((label, summary))
    return skills, unreadable


def first_sentence(text: str) -> str:
    """Up to the first full stop that ends a sentence; the whole text when there is none."""
    match = re.match(r"(.+?[.!?])(?:\s|$)", text)
    return (match.group(1) if match else text).strip()


def render_table(skills: list[tuple[str, str]], with_invoke: bool) -> str:
    if with_invoke:
        head = "| Skill | Invoke | Purpose |\n|-------|--------|---------|\n"
        rows = "".join(f"| `{n}` | `/{n}` | {p} |\n" for n, p in skills)
    else:
        head = "| Skill | Purpose |\n|-------|---------|\n"
        rows = "".join(f"| `/{n}` | {p} |\n" for n, p in skills)
    return head + rows


def replace_region(text: str, table: str) -> str | None:
    if START not in text or END not in text:
        return None
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    return pattern.sub(START + "\n" + table + END, text)


def update_counts(text: str, n: int) -> str:
    text = COUNT_RE.sub(lambda m: f"{n}{m.group(2)}", text)
    if n in WORDS:
        text = re.sub(r"expect [a-z-]+\.", f"expect {WORDS[n]}.", text)
    return text


def main() -> int:
    write = "--write" in sys.argv
    skills, unreadable = read_skills()
    if unreadable:
        # Never write from a partial list: the counts would be rewritten to a
        # number that counts only the skills this tool could parse.
        for path in unreadable:
            print(f"catalog: {path} has neither a purpose nor a description")
        print("catalog: nothing written — every skill needs a purpose or a description "
              "before the counts can be trusted")
        return EXIT_UNREADABLE
    if not skills:
        print("catalog: no skills found under .claude/skills/")
        return EXIT_UNREADABLE
    n = len(skills)
    stale: list[str] = []

    plans = {
        "README.md": (True, True),        # (has marked table, has counts)
        "AGENTS.md": (False, False),
        "USER-MANUAL.md": (None, True),
        "SYSTEM-OVERVIEW.md": (None, True),
        "install.sh": (None, True),
    }
    for fname, (invoke_style, has_counts) in plans.items():
        path = os.path.join(ROOT, fname)
        if not os.path.exists(path):
            continue
        original = open(path, encoding="utf-8").read()
        updated = original
        if invoke_style is not None:
            table = render_table(skills, with_invoke=invoke_style)
            replaced = replace_region(updated, table)
            if replaced is not None:
                updated = replaced
        # Counts only where the plan says so. `or invoke_style is not None` made every
        # table-bearing file count-bearing too, and AGENTS.md prose that merely said
        # "5 skills" was rewritten to the catalog's number (finding S4-10).
        if has_counts:
            updated = update_counts(updated, n)
        if updated != original:
            stale.append(fname)
            if write:
                # newline="\n": text mode on Windows would rewrite every line as CRLF
                # and turn a three-line change into a whole-file diff.
                open(path, "w", encoding="utf-8", newline="\n").write(updated)

    if stale:
        verb = "regenerated" if write else "STALE (run: python3 tools/catalog.py --write)"
        print(f"catalog: {n} skills; {verb}: {', '.join(stale)}")
        if not write:
            return EXIT_STALE
    else:
        print(f"catalog: {n} skills; all catalogs current")
    return EXIT_CURRENT


if __name__ == "__main__":
    sys.exit(main())
