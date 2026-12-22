---
name: commit
description: "Create a conventional-commits git commit after reviewing the staged diff."
when_to_use: commit, save my work, check in code, git commit
argument-hint: "[optional: scope or message hint]"
purpose: Conventional commits with staged diff review
---

# Git Commit Skill

## Steps

1. **Inspect staged and unstaged changes**
   ```
   git --no-pager diff --staged
   git --no-pager diff
   git --no-pager status
   ```
   Success: You understand what changed and why.

2. **Stage files** (if nothing staged yet) — by name: `git add -- <files>`, built from
   the status in step 1. Never the whole tree; the reason is *Stage by name* in
   [`field-traps.md`](../../references/field-traps.md). A file you did not change in this
   session stays unstaged unless the owner names it.

3. **Determine commit type and scope** — the types, subject rules and body rule are
   AGENTS.md's *Commit conventions*, in one place; pick from there.

4. **Compose message** by those conventions, then:
   - Footer: use your team's AI attribution convention if one exists (e.g. a
     `Co-authored-by:` trailer naming the assistant actually in use). Do not
     hardcode a specific assistant — attribution must match who did the work.

5. **Commit**
   ```
   git commit -m "<subject>" -m "<body if needed>"
   ```

6. **Confirm**
   Run `git --no-pager log --oneline -3` — verify commit appears correctly.

## Knowledge Extraction
After committing, check: did this session reveal a pattern worth remembering? If yes, note it in memory before ending the session.
