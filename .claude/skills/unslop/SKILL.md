---
name: unslop
description: "Strip AI writing patterns from prose — filler, hedges, inflated words, formula structure — keeping every fact. Prose only, never code."
when_to_use: unslop, de-slop, sounds like AI, sounds like ChatGPT, too wordy, make it sound human, remove the fluff, tighten this prose
argument-hint: "[optional: a file path, \"last\" for the last reply, or pasted text — default is the last reply]"
purpose: Strip AI writing patterns from prose, keeping every fact
disable-model-invocation: true
---

# Unslop Skill — Human Prose, Same Facts

## Purpose
Rewrite prose that reads as machine-written so it reads as written by a person who
knows the subject. The target voice is the charter's — *How I talk* in
[`../../references/charter-core.md`](../../references/charter-core.md): lead with
the point, at eye level, professional but not stiff. This skill is the procedure for
getting existing text there; it adds no new style rule.

It runs only when typed: an unrequested rewrite of someone's words is never welcome.

## Procedure

1. **Pick the target.** No argument or `last`: the last reply. A path: that file.
   Pasted text: that text. A file under `memory/`, a decision record, or anything quoting
   a person keeps its quotes untouched — they are evidence, not prose to improve.
2. **Fence off what is not prose.** Never change: code blocks, inline code, commands,
   paths, URLs, link targets, frontmatter, table structure, headings that other files
   link to (an anchor changes with its heading), quoted text, names, numbers, and dates.
3. **Find the patterns** in the table below. Read the whole text first — several of them
   are only visible across paragraphs.
4. **Rewrite sentence by sentence.** Cut first; rephrase only what cutting cannot fix.
   Every fact, caveat, condition and number survives. If removing a hedge would turn
   a real uncertainty into a false certainty, keep the uncertainty and state it once,
   plainly ("not verified", "I think").
5. **Check the result against the original.** List each fact in the original and find
   it in the rewrite. A missing one goes back in. A rewrite that is not shorter or
   clearer is dropped — leave good text alone and say so.
6. **Deliver.**
   - A file: edit it in place, then report the edit count and the two or three most
     telling before/after pairs. If the file is a CCGG doc, run `python3 tools/validate.py`
     — a reworded heading can break an anchor.
   - The last reply or pasted text: give the rewritten text only, ready to copy.

## Patterns

| Pattern | Looks like | Do |
|---------|-----------|-----|
| Throat-clearing | "Great question", "Certainly!", "Let's dive in", "In this section we will" | Delete; start at the point |
| Closing filler | "I hope this helps", "Let me know if…", "Happy to help" | Delete |
| Summary restating the body | "In summary…", "Overall…", a last paragraph saying it again | Delete, unless the text is long enough to need one |
| Inflated vocabulary | delve, leverage, utilize, robust, seamless, crucial, pivotal, tapestry, landscape, realm, elevate, empower | Plain word: use, strong, important — or nothing |
| Empty intensifiers | truly, incredibly, really, very, absolutely, essentially | Delete |
| Stacked hedges | "it may potentially be worth considering" | One hedge, or none if the claim is known |
| Not X but Y | "It's not just a tool — it's a mindset" | State Y |
| Rule of three by reflex | "fast, reliable, and scalable" where one is meant | Keep the ones that are true and matter |
| Em-dash habit | an em dash in every sentence | Keep where it earns it; use a period or comma elsewhere |
| Fake structure | bullets or bold for what is one line of thought; a heading per paragraph | Prose (charter: structure only where the content is structured) |
| Signposting | "It's worth noting that", "It's important to remember" | Delete; say the thing |
| Vague attribution | "experts say", "many believe", "studies show" | Name the source, or drop the claim |
| Sycophancy | "You're absolutely right", "What a great idea" | Delete |
| Uniform rhythm | every sentence the same length and shape | Vary: some short, some longer |
| Abstract over concrete | "enhances the user experience" | Say what changes for whom |
| Emoji as decoration | ✨ 🚀 in technical text | Delete |

## Not this skill
- Code, comments in code, or anything the validator or a parser reads. It edits
  prose for people.
- Changing what the text claims. It removes noise; it does not edit the argument.
- Translating or correcting English the owner dictated (charter, *Imperfect input*).
- Restyling text that is already plain. "Nothing to cut" is a valid result.
