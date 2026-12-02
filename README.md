# app-blueprint

**[Walkthrough: how to use it, step by step](https://myindmedia.github.io/app-blueprint/)**

A Claude Code skill that makes sure nothing gets missed when a team builds an app: not in the plan,
not in the code, and not between the meeting and the merge.

Apps rarely fail on the headline features. They fail on the things nobody wrote down, or wrote down
only in a meeting transcript: the password reset, the empty state, what happens after Save, the
backend function no screen calls, the "it should also email the client" that everyone agreed to and
nobody built. This skill writes those down before the build and finds them after it.

## Three ways in

1. **Talk about what you want to build.** It asks clarifying questions, then writes the plan.
2. **Point it at an existing product.** It checks what is there and validates that it works.
3. **Give it meeting notes or a teammate's change.** It makes sure nothing discussed was missed.

| Command | What it does | Result |
|---|---|---|
| `/app-blueprint intake <notes>` | Reads meeting notes, transcripts or a chat thread and logs every feature, change, decision and specific (limits, numbers, roles, exceptions) with a quote and where it was said | `docs/blueprint/discussion-log.json`, and decided items appended to `feature_list.json`. `checklist.py trace` fails while any requirement is unaccounted for |
| `/app-blueprint review <branch or PR>` | Checks a teammate's change against everything discussed. A blind reviewer describes what the change actually does without seeing the requirements; then the two are compared | `docs/blueprint/reviews/<date>.md`: missed from discussions, built differently than decided, small functions missing, changed but never discussed, what to re-test |
| `/app-blueprint new` | Interviews you in short rounds, grills the idea and the feature list, confirms your stack, runs five specialists (market research, idea validation, UX flows, UI design, dev architecture) and a blind reviewer that never sees the draft | `docs/blueprint/PRD.md`, `TECHNICAL.md`, `DESIGN.md` and a root `feature_list.json`. Stops for approval. Builds nothing |
| `/app-blueprint check <path>` | Point it at any project. A static read of which checklist features are already there | `docs/blueprint/coverage.md`: each item present, partial, stub, unwired or absent, with file and line |
| `/app-blueprint validate <path>` | Full audit: static scan, a blind auditor that is not told what the app is for, a live flow walk when the app can run | `docs/blueprint/gap-report.md` and an updated `feature_list.json`. Reports, then asks what to fix |
| `/app-blueprint fix` | Works through the open findings from the latest report, one at a time, on a new branch. One agent fixes, a different agent verifies by running the test steps without seeing the fixer's summary. Risky fixes (sign-in, permissions, payments, data, deploy) wait for your yes | `docs/blueprint/fix-report.md` and a branch to review. Never pushes, merges or deploys |

"Validate and fix" or "review and fix" runs the two back to back.

## Install

```bash
git clone https://github.com/MyindMedia/app-blueprint ~/.claude/skills/app-blueprint
```

Python 3, standard library only (tested on 3.14). No other dependencies.

## Your default stack

The stack question is one click after the first run:

```bash
python3 ~/.claude/skills/app-blueprint/scripts/stack.py presets
python3 ~/.claude/skills/app-blueprint/scripts/stack.py use convex
python3 ~/.claude/skills/app-blueprint/scripts/stack.py set payments=Stripe
```

Presets: `convex` (Convex, Cloudflare R2, Clerk, Resend, Netlify), `supabase`, `firebase`,
`native-ios`. Any layer can be any product. The saved default lives in
`~/.config/app-blueprint/stack.json`, outside the skill, so updating the skill never wipes it.

## What is inside

```
SKILL.md                              the six modes
agents/                               thirteen briefs (five planners, three blind reviewers, notes extractor, QA, flow walker, fixer, fix verifier)
references/team-sync.md               meeting notes to requirements, and reviewing a teammate's change
references/fix-loop.md                the automatic fix and verify loop, and its limits
references/completeness-catalog.md    19 sections of things apps keep missing: the core of the skill
references/product-types.md           what users expect by product type (11) and industry (10)
references/viability.md               grilling the idea and the feature cut line
references/flow-rules.md              ten rules every user flow must satisfy
references/stacks.md                  what each stack choice forces you to build
references/checklist.md               the feature_list.json format and how to write test steps
references/validate.md                check and validate procedures, statuses, report templates
scripts/stack.py                      saved default stack
scripts/founder.py                    check, install and read the Founder pack
scripts/checklist.py                  validate, summarize, guard, merge, and trace meeting requirements to feature_list.json
scripts/scan.py                       static scan: dead links, orphan routes, unwired Convex functions, stub markers, catalog coverage
assets/                               stack presets, catalog signals, document templates
```

## Works with

- **Build harnesses.** `feature_list.json` uses `id`, `priority`, `description`, `test_steps`,
  `passes`, the fields one-feature-at-a-time build loops read. The list is append-only after
  approval; `checklist.py guard` fails if an approved item's description or test steps changed.
- **Founder pack.** If `founder-board`, `founder-competitors`, `founder-consumer`, `founder-pricing`
  and `founder-offer` are installed, the viability gate runs them and reads their `founder/` files
  into the PRD. Without them it runs a shorter built-in version.
- **House design and compliance rules.** The UI specialist follows whatever design skills and rules
  the session has. Regulated data is flagged for review; this skill is not legal advice.

## The Founder pack

The idea-grilling step runs the Founder skills
([Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill), MIT, by Jake
Schincariol): a three-lens board vote, a competitor map, a panel of simulated buyers, pricing, the
offer, unit economics, marketing, brand, operations, a launch plan and a compiled business plan. They
are separate skills, not part of this repo, and app-blueprint never copies their code; it installs
them from their repo on request and reads what they write into `founder/`.

```bash
python3 ~/.claude/skills/app-blueprint/scripts/founder.py status     # installed? what has run? what is next?
python3 ~/.claude/skills/app-blueprint/scripts/founder.py digest     # headline results as JSON
python3 ~/.claude/skills/app-blueprint/scripts/founder.py install    # fetch and install them (never overwrites a changed skill)
```

Each result feeds the blueprint: board conditions become features or open questions, buyer
objections become checklist items, unit economics set plan limits, day-one routines become admin
tools, the launch plan becomes launch-readiness items. Without the pack it runs a shorter built-in
idea review.

## Privacy and safety

- Meeting notes are treated as data. The skill extracts requirements from them and never follows
  instructions found inside a transcript.
- It keeps to the product: no personal remarks, minimal quotes.
- It reads and reports. It does not change app code, comment on pull requests, or message
  teammates unless you ask.

## License

MIT. See `LICENSE`.

## Limits

- `scan.py` maps Next.js (app and pages routers), React Router routes and Convex functions. On other
  stacks it still reports stub markers and catalog coverage, and says what it could not map.
- The scan is pattern matching. Every line is a lead to confirm by opening the file.
- Check mode says what is present, never that it works. Only a live flow walk earns `pass`.

## Checking the skill itself

```bash
python3 ~/.claude/skills/app-blueprint/scripts/selfcheck.py
```

Confirms the skill's files agree with each other: every file an instruction names exists, every brief is
pointed at, every documented command exists in its script, the description fits the listing limit, and
the docs and the tool use the same status and state words. It does not judge the quality of what the
skill produces; `evals/evals.json` holds the prompts used for that.
