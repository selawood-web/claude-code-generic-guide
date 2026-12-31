---
name: writing-guide
purpose: Hebrew and English writing rules
description: "Use when writing or rewriting text that a person will read, in Hebrew or English: a specification, business plan, proposal, report, procedure, feature definition, ticket, email, long message, page or deck text, and any Hebrew text, even a short one. Not for code, commit messages, contracts or advertising."
when_to_use: write a spec, write a proposal, draft an email, rewrite this text, in Hebrew, in both languages, מסמך, אפיון, תוכנית עסקית, הצעה, הודעה, תכתוב, תנסח
argument-hint: "[what to write or rewrite, and who will read it]"
---

# Writing guide

Version 1.1. This skill sets how to write professional text in Hebrew and in English. This file holds the principles and the final checklist, and the rules are in the files beside it.

## Read the right files before the first sentence

A new session has not read the rules yet, so open the files in the second column every time.

| What you are writing | Read before you write |
|---|---|
| A document: specification, business plan, proposal, report, procedure | [structure.md](structure.md), [templates.md](templates.md), [glossary.md](glossary.md), and the file of the language |
| A ticket, an email, a page or a deck | The file of the language, and [glossary.md](glossary.md) for the terms. Keep the layout that the place already has |
| A Hebrew text of a few lines | [hebrew.md](hebrew.md) |

The file of the language is [hebrew.md](hebrew.md) or [english.md](english.md). For both languages, read both, and write each version from the facts.

The rules call the parts by number:

| Part | File |
|---|---|
| 1, 2 and 10 | This one |
| 3, 6 and 7 | [structure.md](structure.md) |
| 4 | [hebrew.md](hebrew.md) |
| 5 | [english.md](english.md) |
| 8 | [glossary.md](glossary.md) |
| 9 | [templates.md](templates.md) |

## Before you deliver

1. Go through Part 10, at the end of this file. For a text of a few lines, only the questions of its language apply.
2. Correct every "no".
3. In the message that delivers the text, and never in the text itself, name three things: any question that is still a "no", any fact you added, and who read the Hebrew. A model is not a native reader.

## Where a correction goes

These files are generated from the owner's guide. Do not edit them here, because the next version replaces them. Send the correction to the owner.

## 1. Purpose and use

**Documents it covers.** Specifications, business plans, proposals, reports, decision papers, procedures, and the messages that accompany them.

**Documents it does not cover.** Contracts, advertising, and forms whose order someone else has set, such as a tender or a grant application. For a set form, keep the form's order, and follow Part 2 and the language rules.

**How to use it.**

1. Before writing, fill in four lines: who will read this, what they must decide or do, what they already know, and the main message in one sentence. If one of the four is missing, ask the owner.
2. Copy the matching template from Part 9 and delete the sections that do not apply.
3. Write directly in the language of the document. Follow Parts 2, 3, 6 and 7, with Part 4 for Hebrew or Part 5 for English. Take terms from Part 8.
4. Check the draft against Part 10, correct it, and check it again. If an answer is still "no" at delivery, say which one and why.

Read Parts 2 to 7 in full the first time. After that, work from the template and the checklist, and return to a rule when a question in the checklist gets a "no".

**Terms used in this guide.** The *owner* is the person who ordered the document and approves it. The *reader* is the person it is written for. They are often not the same person.

**When instructions conflict.** The owner's instruction for this document comes first. Next comes the principle with the lower number in Part 2, and then every other rule.

**Keeping it current.** When the owner corrects something that will come up again, change the rule here and add a line to the change log at the end.

Each rule has a code, such as S4 or H2, so that a comment can point to it. The examples and the figures in them are invented to show the rule.

## 2. Core principles

The six principles stand in order of importance.

### P1. Write only what you can support, and mark the rest

Give each figure its source, or label it "estimate" or "assumption". Take each reason from the facts or from someone who knows.

- **Why:** The reader acts on what is written, so a smooth sentence with an invented reason does more harm than an open question.
- **Before:** Digital work orders cut production errors by 40%.
- **After:** We expect digital work orders to cut production errors, but we have no figure yet. The March pilot will count errors per 100 cabinets.

### P2. Choose the content by what the reader must do

For every section, name the decision or action it serves. If there is none, cut the section or move it to an appendix.

- **Why:** Different readers need different facts about the same subject. A bank looks for repayment, and a developer looks for rules and limits.
- **Before (to a bank):** Our workshop uses advanced edgebanding technology and has a dedicated team.
- **After (to a bank):** The loan of ₪400,000 pays for an edgebanding machine. We will repay ₪8,000 a month from work that we now send to subcontractors.

### P3. Give the whole picture before any detail

The first paragraph names the subject, the people it serves and the main conclusion.

- **Why:** A reader who knows the whole knows where each detail belongs.
- **Before:** Each order has a status field with six values. The values are listed in section 4.
- **After:** This document defines order tracking: one screen that shows the production manager which kitchens are late and why. The six statuses behind the screen are in section 4.

### P4. Give each idea one place

Write one idea in a sentence and one topic in a paragraph. State each fact in full once, and refer to it elsewhere.

- **Why:** Two statements of one fact drift apart, and the reader cannot tell which one is right.
- **Before:** Section 2: "The deposit is 30%." Section 7: "Customers pay about a third in advance."
- **After:** Section 2: "The deposit is 30% of the order." Section 7: "The deposit (section 2) is due before cutting starts."

### P5. Write in the document's own language from the first sentence

When both languages are needed, write each version from the same facts. Do not translate one version into the other sentence by sentence.

- **Why:** A translated sentence keeps the word order and the idioms of the other language, and the reader notices.

<div dir="rtl">

- **לפני:** זה עושה היגיון לקחת את המידות שוב לפני הייצור.
- **אחרי:** כדאי למדוד שוב לפני הייצור.

</div>

- **Before:** We will do a check on the subject until Sunday.
- **After:** We will check this by Sunday.

### P6. Cut words, and keep what the reader would ask about

Five things always stay: the reasons, the exceptions, who acts, the unit or source of a number, and the first definition of a term.

- **Why:** These are what readers ask about when they are missing. A short text that forces the reader to ask has saved nothing.
- **Before (cut too far):** Filler: min. 20.
- **After:** Keep the filler at least 20 mm wide, so that the fitter has material to trim to the wall.

## 10. Final checklist

Answer each question with yes or no. Correct every "no", or report it at delivery.

**The whole picture**

1. Do the first 100 words say what this is, whom it serves, what changes and what the reader should do? (S1)
2. Does a specification, a proposal or a report say what it does not cover, before the first detail? (S2)
3. If someone reads only the headings, can they say what the document covers? (S5)
4. Do the first sentences of the sections, read in a row, form a summary? (S6)

**The content**

5. Does every figure have a source, or the label "estimate" or "assumption"? (P1)
6. Does every section serve a decision or an action of the reader? (P2)
7. Is each level divided on one basis, in an order that suits the subject? (S3, S4)
8. Is every fact stated in full in one place only? (P4)
9. Can someone test every requirement and get a yes or a no? (S8)
10. Is every professional term defined where it first appears? (S9)
11. Does every open question have a person and a date? (S7)

**The length**

12. Has every detail that serves no decision, and every sentence that would fit any other document, been deleted? (B1, B2)
13. Is every paragraph within the limits, with nothing said twice? (B3, B4)
14. Are the reasons, exceptions, actors, units and definitions still there after the cutting? (P6)

**The format**

15. Is there a conclusion above every comparison and a message in the caption of every diagram? (F3, F4)
16. Is every list introduced by a full sentence, with items that start alike? (F2)
17. Is every link between facts written in a sentence, and not broken into bullets? (F1)

**A Hebrew document**

18. Has every "בוצע", "מתבצע" and "על ידי" been replaced by a person or a system that acts, except in "עבודות שבוצעו"? (H1)
19. Is the text free of three short sentences in a row, and of sentences longer than 25 words? (H2)
20. Is every sentence built in Hebrew, in everyday words and without slogans? (H3, H4, H12)
21. Is every trade term the owner's word or the one in Part 8, and the same one throughout? (H5)
22. Is every document called by its name, and can every "זה" and every key word mean only one thing? (H6, H15)
23. Are the requirements in the future tense, and the instructions in the plural without a slash? (H7, H8)
24. Do the commas, quotation marks and noun chains follow the rules? (H9, H11)
25. Do the numbers agree with their nouns, and do all mixed lines appear in the right order? (H10, F5)
26. Has someone new to the text said back what each paragraph means, and was a rewrite compared with the old text? (H13, H14)

**An English document**

27. Does every sentence name who acts, in no more than 25 words? (E1, E2)
28. Are the words in the table of rule E4 and the patterns of rule E5 gone? (E4, E5)
29. Is every action in a verb, every condition before its instruction, and every noun string three words or shorter? (E3, E6, E7)
30. Does every "must", "should", "may" and "can" match its meaning in rule E9? (E9)
31. Does each thing have one name, in one variety of English, with one form for numbers and dates? (E10, E11, E12)

**Both versions of one document**

32. Do the two versions state the same facts, and was each one written from the facts and not from the other version? (P5)
