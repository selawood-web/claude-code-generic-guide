# Field traps — mistakes already paid for

Each rule here cost real time in a real project, most of them in more than one. They
are specific on purpose: the general rule ("verify before claiming") was already in
force every time one of these happened.

Read this when the code module wakes, with the code gate, and before the first
commit, push, merge or outward call of a session. A project adds its own traps in its
own conventions file; this one holds only what is true in every project.

---

## Commands

**The exit check is the last thing a command does.** A pipe reports the status of its
last stage, and a `;` discards the status before it. `tests | tail` and
`build; echo done` both report success after a failure. Run the check so that its own
status is what comes back, and read that status rather than the tail of the output.

**Silence is not a pass.** A check that prints nothing, matches no files, or finds no
tests has not run. Require a positive count — files scanned, tests executed, checks
reported — and treat zero as a failure. The same holds for a merge: no checks, or
cancelled checks, are not green.

**Source goes in a file, not a heredoc.** Backslashes, quotes, `$` and non-ASCII text
are rewritten on the way through a shell heredoc, and the damaged script often still
runs. Write the script or document with the file tool, then execute it by path.

**A scripted edit states how many replacements it expects.** `sed` and regex
replacements fail quietly on a delimiter, a word boundary or an apostrophe. Assert the
exact count afterwards; a count of zero is an edit that did not happen.

---

## Git and pull requests

**Stage by name.** `git add -- <paths>`, never the whole tree. The tree can hold
another session's work, a private file, or a generated artifact, and a blanket add
publishes all of it with the next push.

**Fetch before claiming.** Before any statement about what the code does, what is
merged, or what a branch holds — and before acting on a plan made earlier in the
session — fetch and re-read the branch, its remote and the pull request. State from
an hour ago is a guess.

**Check who you are.** Before the first push, pull-request call or cloud command of a
session, read which account and which project the tool is signed in to. A machine
with two identities will use the wrong one without an error.

**Stacked pull requests.** Retarget every child to the default branch before the base
is merged or its branch deleted; deleting a base closes its children for good. After
the merge, confirm the code is on the default branch — a squashed base can strand the
child's commits.

**Read the diff you are about to merge.** The files and the diff, on the current
head, for the pull request number you opened. Not the title, and not a neighbour's
number.

**A shared tree is shared.** When other sessions may be working in the same checkout:
no stash, commits by explicit path, scratch files with unique names, and a worktree
for anything longer than a single commit. Before starting, look at open pull requests
and running sessions for the same work. Removing a worktree can delete more than the
worktree — look at what it links to first.

---

## Checks and tests

**Every new check fails once on purpose.** Break the thing it guards and watch it go
red before trusting its green. A check that cannot fail, or that skips when its
database or service is missing, is not a check; make a missing dependency a failure.

**A clean local run proves the local machine.** Line endings, a database with old
rows, path casing and the shell in use all differ from a fresh clone and from CI. For
anything that reads file contents or stored state, run it from a fresh clone against a
fresh database before calling it green.

**Fixtures as untidy as production.** Empty tables, several roles, existing user
files, long and right-to-left text, values at the edge of their precision. A fixture
too clean to fail hides exactly the defects users meet first.

**Look at the screen.** A user-facing change is checked in the rendered product at
phone width and at desktop width. Unit tests and a passing build cannot see layout,
overflow or direction.

---

## Evidence

**A second-hand claim is a lead.** A ticket, a review comment, a memory note or
another agent's summary says where to look. It enters a brief, a plan or a report
only after the code or the running product confirms it.

**Sent is not delivered, merged is not deployed.** A log line that says a message was
sent does not show that anyone could receive it; a merged pull request does not show
that the live build changed. Check the far end: the recipient, the deployed version,
the stored record.

**A batch is verified one item at a time.** Read every line of the evidence, including
the ones that say "not proven", and every screenshot. A summary count of passes is not
a verification.
