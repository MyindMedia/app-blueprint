# Fix mode: review, fix, re-check, automatically

Every other mode stops at a report. Fix mode takes the problems a report found and works through
them: fix one, have someone else verify it, move to the next, and stop with a written account of
what is fixed and what is not. It runs only when the owner asks for it (`/app-blueprint fix`, or
"validate and fix", "review and fix it", "auto-fix what you found").

It exists because a list of forty gaps is its own kind of failure: nobody works through it. But a
checker that edits code is only safe if the thing that verifies a fix is not the thing that wrote
it. The whole loop is built around that.

## What it fixes

The open items in the most recent report for this project:
- `docs/blueprint/gap-report.md` (validate) and the `feature_list.json` items whose `status` is
  missing, stub, unwired, broken or partial;
- `docs/blueprint/reviews/<latest>.md` (review): missed from discussions, partly done, small
  functions missing;
- `docs/blueprint/coverage.md` (check): the absent and partial items the owner picks.

No report yet: run validate (or review) first. Fix mode never invents its own list of problems;
it works from findings that have evidence.

## Before the first edit

1. **A safe place to work.** The project must be a git repository with a clean working tree. Create
   a branch (`fix/blueprint-<date>`); never work on the default branch. If the tree is not clean,
   stop and ask: do not stash or discard someone's work. When the findings are about a teammate's
   branch, branch off theirs; never commit to their branch.
2. **The app must be checkable.** Find how to run lint, type-check, tests and the app itself. If
   none of those run, say so: every fix will be verified by reading only, and the report says that.
3. **Sort every finding into one of three piles** and show the owner the piles in one message:

   | Pile | What goes in it | What happens |
   |---|---|---|
   | **Auto** | The fix is clear from the finding, and the risk is low or medium: a missing state, an unwired control, a stub handler, a missing confirmation, a limit not enforced, a copy promise with an obvious intent | Fixed without asking |
   | **Needs a yes** | Anything touching sign-in, permissions, payments, deleting or migrating data, deploy configuration or secrets; anything that changes what is stored or sent to users (a new customer email); and anything where the fix is a product decision ("built differently than decided", a missing feature nobody designed) | One question listing them; fixed only after the owner agrees, item by item if they prefer |
   | **Not from here** | Needs a dashboard, a DNS record, a secret, a store listing, a human decision outside the code | Listed with the exact step someone must take |

   Group findings that share a root cause and fix the cause once ("four order bugs, one cause: the
   browser's copy is treated as the record"). A root-cause fix that crosses into the second pile
   takes the whole group with it.

## The loop

One finding (or one root-cause group) at a time, highest severity first.

1. **Fix.** Spawn `agents/fixer.md` with the finding, its evidence, the checklist item and its
   test steps, and the class of problem. It makes the smallest change that satisfies the test
   steps, fixes every instance of the same class it can see, runs lint, type-check and the tests,
   and commits with the item ID in the message. It reports what it changed and what it did not.
2. **Verify.** Spawn `agents/fix-verifier.md` with the checklist item, the diff of that commit, and
   the list of existing checklist items whose files the commit touched. It does **not** get the
   fixer's summary. It runs the item's test steps (in the running app when the app runs, by reading
   when it does not), re-checks the touched items, and returns a verdict with evidence.
3. **Record.** Verdict fixed: set the item's `status` (`pass` only with live evidence; otherwise
   `untested` with the `file:line` evidence) and move on. Verdict not fixed or regression: send the
   verifier's finding back to a fresh fixer.
4. **Give up on time.** Two failed attempts on one finding: stop trying, revert that finding's
   commits, mark it "needs a person" with what was tried, and move on. A fix that keeps failing
   usually means the finding is really a design question.

Without subagents, do each fix and then verify it yourself from the test steps before looking at
your own summary, and say in the report that verification was not independent.

If the session has a build harness with its own builder, verifier and reviewer loop, hand it the
fix list and let it run its loop; these rules still hold.

## Rules the loop never breaks

- **Never change a test to make it pass.** `description` and `test_steps` of checklist items stay
  as they are (`checklist.py guard`), and project tests are not deleted, skipped or loosened. If a
  test step is wrong, that is a finding for the owner, not something to edit.
- **Nothing is `pass` without evidence**, same as everywhere else in this skill.
- **Smallest change.** No refactors, no upgrades, no "while I was here". Unrelated problems noticed
  along the way go in the report.
- **One finding per commit**, so any fix can be reverted on its own.
- **Stay inside the project.** No pushing, merging, deploying, or changing remote settings. No
  messages to anyone. The branch is left for the owner to review.
- **Stop when it is getting worse.** If a round ends with more failing checks than it started
  with, or after five rounds over the whole list, stop and report.

## When the loop ends

1. Run the full check again: `scan.py`, the project's lint, type-check and tests, and
   `checklist.py validate`, `guard` and (if there is a discussion log) `trace`.
2. Re-run validate's flow walk on every item that changed and every priority 1 item, if the app runs.
3. Write `docs/blueprint/fix-report.md`:

```markdown
# Fix report: <app> (<date>)
Branch: <name>, <n> commits. Verified: <live | by reading>. Independent verification: <yes | no>.
Started with <n> findings. Fixed <n> · Needs your yes <n> · Needs a person <n> · Not from here <n>.

## Fixed
| ID | What was wrong | What changed | Commit | Evidence it works |
## Needs your yes
| ID | What the fix would change | Why it needs you |
## Tried and not fixed
| ID | What was tried | Why it failed | Suggested next step |
## Not fixable from here
| ID | The step someone must take |
## Regressions found and handled
## Noticed along the way (not fixed)
```

4. Lead the reply with the counts and the branch name, and how to look at it
   (`git diff <base>...<branch>`). Do not merge it.

## Review and fix in one go

"Review and fix" is the two modes back to back: run review (or validate), show the three piles,
start on the Auto pile at once, and ask the one question about the Needs-a-yes pile while the Auto
pile is being worked. The owner gets one report at the end instead of a list to chase.
