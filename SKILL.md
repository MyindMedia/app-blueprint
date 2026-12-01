---
name: app-blueprint
description: Plan a new app or audit an existing one so no feature, small function or flow step gets missed. NEW mode interviews the user, grills the idea and the feature list for viability (using the founder-pack skills when installed), lets them reuse or change a saved default stack (database, file storage, auth, email, payments, hosting), runs specialist passes (market research, idea and feature validation, UX flows, UI design, dev architecture), recommends features by product type and industry, and writes a product + technical + design PRD plus a feature_list.json checklist an AI agent builds from and tests against. CHECK mode is pointed at any project folder and reports which checklist features are already there, with file and line. VALIDATE mode takes a blind pass over an existing app (the code and the running app), walks every flow, and reports what is missing, stubbed, unwired or broken. Use this whenever the user wants to start, plan, scope or spec an app, asks for a PRD, technical spec, design spec, feature list or build checklist, asks "what are we missing", "what features does this project have", "is this app complete", "audit / validate / QA / check this app", "check the flows", "is this idea viable", "what should an app like this have", says features or small functions keep getting missed, or starts work on an app that has no blueprint yet, even if they never say "PRD".
---

# App Blueprint

Apps built with AI agents rarely fail on the headline features. They fail on the small things nobody
wrote down: the password reset, the empty state, what happens after you press Save, the delete button
that has no confirmation, the backend function no screen ever calls. This skill exists to write those
things down before the build, and to find them after it.

It does three jobs with the same checklist:

| Mode | When | Result |
|---|---|---|
| **new** | No app code yet, or an idea to scope | PRD (product, technical, design) + `feature_list.json`, then stop for approval |
| **check** | "Point it at a project": a fast read of what is already there | `docs/blueprint/coverage.md`: every checklist item marked present, partial or absent, with file and line. Minutes, no interview |
| **validate** | App code exists and the owner wants the full audit | Gap report with evidence + updated `feature_list.json`, then stop and ask what to fix |

Pick the mode from the request and the folder: no app code means **new**; "what does it have",
"what's there", "check this project" means **check**; "audit", "validate", "is it complete", "do the
flows work" means **validate**. Say which one you picked in one line. A named mode wins:
`/app-blueprint new`, `/app-blueprint check <path>`, `/app-blueprint validate <path>`.

**Pointing at a project.** `check` and `validate` take a path. With a path, that folder is the
project: read it there, and write only under its `docs/blueprint/` (plus `feature_list.json` in
validate mode). If the session's rules require moving into a project folder before working in it,
do that first. Without a path, the current folder is the project.

**Adding a feature set to an app that already has a blueprint** is new mode in miniature: interview
only about the addition, run the specialists on that scope, sweep the catalog for what the addition
drags in, and append the items with `checklist.py merge`. Existing items stay untouched. Check the
cross-flow rule in `references/flow-rules.md` hardest here, because new features break old flows.

**This skill plans and audits. It does not build.** New mode ends at an approved blueprint; validate
mode ends at a gap report. That boundary is the point: the blueprint is only useful as a check if the
thing that wrote it is not also grading its own code.

## Files it writes (in the project)

```
docs/blueprint/PRD.md            product: problem, users, jobs, scope, features, flows
docs/blueprint/TECHNICAL.md      stack, data model, CRUD and permission matrices, storage, auth, email, env, test fixtures
docs/blueprint/DESIGN.md         screen inventory, states per screen, navigation map, design direction
docs/blueprint/work/*.md         each specialist's raw output (kept so decisions are traceable)
docs/blueprint/coverage.md       check mode only: what is already there
docs/blueprint/gap-report.md     validate mode only
feature_list.json                the checklist (repo root)
founder/                         written by the founder-pack skills, if the viability gate runs them
```

Templates for the three documents are in `assets/templates/`. Fill them; do not leave a heading empty,
write "None" or "Not applicable: <reason>" so a reader can tell a decision from an omission.

## The stack default

The user keeps one saved default stack and confirms or changes it per project, so the stack question
is one click instead of eight.

```bash
python3 <skill>/scripts/stack.py show          # the saved default, or "no default saved"
python3 <skill>/scripts/stack.py presets       # the presets that ship with the skill
python3 <skill>/scripts/stack.py use convex    # save a preset as the default
python3 <skill>/scripts/stack.py set email=Resend payments=Stripe
```

The default lives in `~/.config/app-blueprint/stack.json`, outside the skill folder, so updating the
skill never wipes it. First run with no default: show the presets, ask the user to pick one or name
their own layers, and save it. Later runs: show the default and ask "use this, or change a layer?".
A per-project change does not overwrite the default unless the user says to.

Every stack choice drags features in with it (an auth provider means a user-sync path, file storage
means orphan cleanup, an email provider means a verified sending domain). Read `references/stacks.md`
for the layer list and what each choice implies, and carry those into the checklist.

## New mode

### 1. Read before asking
Read whatever exists: notes, a brief, a mockup, a `Grilled.md`, an older spec. Never ask a question
the folder already answers.

### 2. Interview
Follow `references/interview.md`. Ask in short rounds of related multiple-choice questions (the
question tool, recommended option first), five rounds at most. Infer what you reasonably can and put
it in an **Assumptions** list instead of asking; the user approves the list at the end. People answer
a concrete proposal faster and more accurately than an open question.

The interview must settle: the problem and who has it, the **product type and industry**, each user
role, the three to five jobs each role comes to do, what is out of scope, the platform (web, iOS,
Android, more than one), the stack (the saved default), whether money changes hands, what is private
or regulated, and any deadline.

### 3. Viability gate: grill the idea and the features
Follow `references/viability.md`. Two parts:

- **The idea.** If the session has the founder pack (`founder-board`, `founder-competitors`,
  `founder-consumer`, `founder-pricing`, `founder-offer`), write `founder/idea.md` from the interview
  so nothing is asked twice, offer the owner a depth (board only / standard / full / skip), and run
  those skills through the Skill tool. Their results feed the specialists: the competitor map goes to
  market research, buyer objections go to idea validation, board conditions become features or open
  questions. A board vote of PASS stops the run until the owner decides. Without the founder pack,
  do the one-round version in `viability.md`.
- **The features.** After the idea-validation specialist (step 4) has traced every feature to a job,
  put its cut line and its hardest questions to the owner, at most two rounds. The specialist
  proposes; the owner decides; every cut is written under "Not doing" with its reason.

Skip the gate only when the owner says the idea is not in question (a client brief, an internal
tool), and say that you skipped it.

### 4. Specialist passes
Each specialist is a brief in `agents/`. Run them as subagents in parallel where the session can
spawn subagents: give each one its brief, the interview record, and the stack. Each saves its output
to `docs/blueprint/work/<name>.md`. Do not pass a model unless the user asked for one.

| Brief | Specialty | Produces |
|---|---|---|
| `agents/market-research.md` | Market research | Competitors, what users already expect as standard, pricing norms, where to differ |
| `agents/idea-validation.md` | Idea and feature validation | Riskiest assumption, every feature traced to a user job, the cut line for version one |
| `agents/ux-flows.md` | UX | Every flow start to finish with its unhappy paths, the navigation map, dead-end check |
| `agents/ui-design.md` | UI | Screen inventory, every state of every screen, design direction, components |
| `agents/dev-architect.md` | Dev | Data model, CRUD and permission matrices, storage, auth, email, jobs, env, security |

Order matters a little: market research and idea validation can run first and feed the other three,
or all five run together and you reconcile after. For a small app run them together.

If the session cannot spawn subagents, work through each brief yourself, one at a time, writing each
output file before starting the next so each pass starts from a written record instead of memory.

### 5. Draft the blueprint
Merge the five outputs into `PRD.md`, `TECHNICAL.md` and `DESIGN.md`. Where two specialists disagree
(UX wants a step the idea validator cut), decide, and record it under **Decisions** with the reason.

Then sweep `references/completeness-catalog.md` against the draft. It is the list of things apps keep
missing, organized by trigger ("if the app has accounts, it needs..."). Every catalog item that
applies becomes a feature or an explicit "not in version one" line. This sweep is the main reason
the skill exists; do not skim it.

Then open `references/product-types.md` at the product type and industry from the interview. It
lists what users of **that kind** of product assume is there, tiered expected / recommended /
optional. Put the expected and recommended items to the owner in one round; accepted ones join the
checklist (`source: product-type` or `industry`), declined ones go under "Not doing" with the
reason. Recommend, never silently add: the owner's product is theirs to scope.

### 6. Blind pass
Spawn `agents/blind-completeness.md` with **only** the one-paragraph idea, the roles, the platform
and the stack. It must not see the draft. It independently works out everything the app has to do by
living a first week as each role. Because it never saw your draft, it cannot inherit your blind spots.

Diff its list against yours. Anything it has that you do not is a candidate miss: add it, or cut it
on purpose and say so. Anything you have that it does not is fine. Report the count: "blind pass
added 9 features, 3 cut deliberately".

Without subagents this step loses its independence. Do the first-week walkthrough yourself anyway and
tell the user the pass was not independent.

### 7. Write the checklist
Spawn `agents/qa-checklist.md` (or follow it yourself) to turn the blueprint into `feature_list.json`.
Format and rules are in `references/checklist.md`. Then run:

```bash
python3 <skill>/scripts/checklist.py validate feature_list.json
python3 <skill>/scripts/checklist.py summary feature_list.json
```

Fix whatever `validate` reports before showing anything to the user.

### 8. Stop for approval
Show the user: the summary counts, the three documents, the **Assumptions** list, the **Decisions**
you made on your own, and the **Open questions**. Wait for approval. Build nothing.

After approval, hand off to whatever build process the user has (see "Fitting in" below).

## Check mode: what does this project already have?

The fast answer to "point it at a project and tell me what is there". No interview, no running the
app, nothing changed but one report. Details in `references/validate.md` under "Check mode".

1. **Scan.** `mkdir -p <project>/docs/blueprint/work`, then
   `python3 <skill>/scripts/scan.py <project> > <project>/docs/blueprint/work/scan.md`.
   Its "Checklist coverage" table is a head start: about forty catalog items a pattern can look for,
   each detected, mentioned only, or not found, with file and line. It skips sections the app has no
   use for (no payments, no AI). It does not cover the whole catalog or anything product-specific.
2. **Pick the checklist.** The project's `feature_list.json` if it has one. If not: every
   completeness-catalog line that applies, plus the **expected** items for the product type and
   industry you infer from the code (`references/product-types.md`). Say what you inferred in the
   report's first line so the owner can correct it; there is no interview in check mode.
3. **Confirm each item by reading.** The scan is regex; a hit can be prose and a miss can be a
   different name. For scanned items, open the cited line and follow it one hop (the control to its
   handler, the handler to the server function). For the rest, search. Mark each item:

   | State | Meaning |
   |---|---|
   | present | Complete for what it is: both halves connected where it has two (screen and server), or the one piece where it only has one (a webhook check, a sitemap) |
   | partial | Some of it exists, or a required state is absent |
   | stub | On screen, does nothing real |
   | unwired | One half exists without the other |
   | absent | No trace; list the searches run |
   | n/a | Does not apply to this app; one-line reason. Not counted in the totals |

   Each with `file:line`. A feature the app only talks about (a refund policy page with no refund
   code) is absent or partial, not present.
4. **Write `docs/blueprint/coverage.md`** from the template in `references/validate.md`. Catalog and
   **expected** items go in the "By area" table and count in the totals. **Recommended** and
   **optional** items go in the separate recommendations table and do not.
5. **Lead your reply** with the totals and the five most important gaps. A gap is anything not
   present; a stub or unwired item on a core path outranks an absent nice-to-have.
6. **Offer the next step.** `validate` runs the app and tests the flows; check mode only reads.
   Nothing in a check report is "working", only "present".

How deep to go: a small app (about a hundred source files) takes five to ten minutes and means
reading most of it. On a large one, confirm in this order and say where you stopped: accounts and
permissions, payments, files, the core entity's CRUD, then everything else.

With an existing `feature_list.json`, set `status` and `evidence` on its items (never `passes`),
and run `checklist.py coverage feature_list.json` for the per-area table.

## Validate mode

Full procedure, statuses and the report template are in `references/validate.md`. The shape:

1. **Static scan.** `python3 <skill>/scripts/scan.py <repo>` lists routes, backend functions that no
   client code calls, links that point at routes that do not exist, routes nothing links to, stub
   markers, and catalog coverage. It is heuristic: every hit is a lead to confirm by reading.
2. **Blind audit.** Spawn `agents/blind-auditor.md` with the repo path and the scan output and
   **nothing about intent**: no PRD, no feature list, no README feature claims. It records what the
   app actually has: every control that changes something, every server function, the promises the
   copy makes, and where state lives. An auditor who has read the plan sees the plan.
3. **Intent, while the audit runs and before you read it.** Existing `docs/blueprint/`,
   `feature_list.json`, a spec, `Grilled.md` or `founder/` folder is the intent; with none, run the
   short interview (two rounds) and write a minimal `PRD.md`. What the owner says now outranks an
   old document. If the owner is not available, work from what is written and mark the report
   "intent unconfirmed". Without intent you can list what exists but not what is missing.
4. **Flow walk.** If the app can run locally, spawn `agents/flow-walker.md` to drive it in a browser
   or simulator as a first-time user of each role, following `test_steps`. If it cannot run, or the
   owner asked for a static audit, say which, and nothing gets marked `pass` on code reading alone.
5. **Diff.** Compare intent with the audit in both directions, plus the completeness catalog:
   required and absent, present and broken, built and never specified. Then add recommendations
   for the product type and industry (`references/product-types.md`) as their own section: a
   feature nobody asked for is a suggestion, not a gap.
6. **Report and stop.** Write `docs/blueprint/gap-report.md`, update `feature_list.json` (append new
   items, set `status` and `evidence`; never rewrite an existing description or its test steps),
   lead with the five gaps to fix first, and ask the user what to fix. Change no app code.

## Rules that keep it honest

- **Evidence or it did not happen.** A feature is `pass` only with evidence someone else could check:
  a command and its output, a screenshot path, a browser snapshot, a test name. "The code looks
  right" is `untested`. The classic miss is a function that exists and is never reachable, and code
  reading does not catch it.
- **Blind means blind.** The blind agents get less context on purpose. Do not "help" them by pasting
  the draft or the feature list into their prompt.
- **The checklist is append-only.** Once the user approves it, a feature's `description` and
  `test_steps` do not change, because an agent that can edit its own test will eventually make the
  test easier instead of the code better. Add a new item or record the change request in the gap
  report. `checklist.py guard old.json new.json` fails when an approved item was altered.
- **Say what you assumed.** Every choice made without asking goes in Assumptions or Decisions.
- **Test accounts only.** The flow walk signs in with seeded test users from the project's own seed
  or fixture files, on a local or test host. Never a real person's password, never production.
- **Research is cited.** Market claims carry a source link, or are labeled "unverified".

## Fitting in

This skill is the front door, not the whole house. After it finishes, defer to what the user already has:

- **Build process.** If a skill such as `long-build-harness` or `verified-build` is in the session,
  hand off to it: `feature_list.json` already uses the fields they read (`id`, `priority`,
  `description`, `test_steps`, `passes`). Otherwise tell the user the checklist is ready and that the
  safest build loop is one feature at a time, tested against its steps before the next begins.
- **Idea validation.** If the founder-pack skills are in the session, the viability gate runs them
  instead of imitating them, and reads their `founder/` files back into the blueprint. If a
  `founder/` folder already exists, read it before the interview: those questions are answered.
- **Alignment record.** If the user's instructions mention a `Grilled.md` gate, also write
  `Grilled.md` in the repo root (goal, scope, target users, stack, constraints, non-goals, open
  questions) from the PRD, so that gate is satisfied by this interview instead of a second one.
- **Design rules.** If the session has house design skills or the user's instructions set design
  rules, the UI specialist follows them; `DESIGN.md` records the app-specific decisions on top.
- **Regulated data and security.** If the interview shows health, financial, children's or payment
  data, flag it in `TECHNICAL.md` and point at the user's compliance and security review process
  before any build. This skill is not legal advice and does not certify anything.
- **Per-feature specs.** The blueprint is the map of the whole app. Detailed specs for one feature
  still belong to whatever spec process the user runs.

## Reference files

| File | Read it when |
|---|---|
| `references/interview.md` | Starting a new-mode interview, or the short intent interview in validate mode |
| `references/stacks.md` | Confirming the stack, and when writing `TECHNICAL.md` |
| `references/viability.md` | Step 3 of new mode: grilling the idea (founder pack) and the feature list |
| `references/completeness-catalog.md` | Drafting in new mode, check mode, and the diff in validate mode. The core of the skill |
| `references/product-types.md` | Recommending features by product type and industry, in every mode |
| `references/flow-rules.md` | Writing or checking any flow |
| `references/checklist.md` | Writing or updating `feature_list.json` |
| `references/validate.md` | Any check-mode or validate-mode run (report templates and statuses for both) |
