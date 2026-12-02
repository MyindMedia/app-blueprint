# Check mode and validate mode

## Check mode

"Point it at a project and tell me what is there." A static read, done in minutes, that answers
which checklist features exist. It does not run the app and does not judge whether things work.

1. `mkdir -p <project>/docs/blueprint/work`, run `scan.py <project>`, save it there as `scan.md`.
   The scan's coverage table is a head start on about forty items, not the checklist itself.
2. Choose the checklist: the project's `feature_list.json`; else every applicable line of the
   completeness catalog plus the **expected** items for the product type and industry you infer
   (`product-types.md`). No industry evident: write "none".
3. Confirm every item by opening the code. States:

   | State | Meaning |
   |---|---|
   | present | Complete for what it is: both halves connected where it has two, or the single piece where it has one (a webhook signature check, a sitemap, a cart kept in the browser by design) |
   | partial | Some of it exists, or a required state is absent (no empty state, no error path) |
   | stub | On screen but does nothing real |
   | unwired | One half exists without the other |
   | absent | No trace; list the searches run. Includes things the app only talks about in copy |
   | n/a | Does not apply to this app, with a one-line reason. Left out of the totals |

4. Write `docs/blueprint/coverage.md`:

```markdown
# Coverage: <app> (<date>)
Product type inferred: <type>. Industry: <industry | none>. Correct me if that is wrong.
Checklist used: <feature_list.json | catalog + expected items for the product type>.
Present <n> · Partial <n> · Stub <n> · Unwired <n> · Absent <n> · (n/a <n>, not counted)
Static read; nothing was run. Confirmed by hand: <all | the areas reached>.

## Most important gaps (max 5; anything not present, ranked by how much it hurts the core job)
## By area
Catalog items and the product type's expected items.
| Area | Item | State | Evidence |
## Recommended for this kind of product
Recommended and optional items only. Suggestions, not gaps; not in the totals.
| Recommendation | Tier (recommended / optional) | Already there? | Why |
## Not applicable
| Item | Why |
## Could not determine
```

5. If the project has a `feature_list.json`, write `status` and `evidence` onto its items
   (present → `untested`, absent → `missing`; never set `passes`), then
   `checklist.py coverage feature_list.json`.

"Present" is the strongest claim check mode can make. Whether it works is validate mode's job.

## Validate mode

The job: establish what the app was meant to do, establish what it actually does without letting the
first contaminate the second, and report the difference with evidence. Change no app code.

**Order matters.** Scan, start the blind audit, and write down intent *while the audit runs and
before you read it*. The auditor must not see intent, and your statement of intent must not be
shaped by what the audit found, or the diff between them means nothing.

**Where to write.** Normally the project's own `docs/blueprint/` and `feature_list.json`. If the
project must stay untouched (a read-only review, someone else's repo), write the same tree under
another folder, say where, and give that folder to every agent as the output root.

## 1. Static scan

```bash
mkdir -p docs/blueprint/work
python3 <skill>/scripts/scan.py <repo> > docs/blueprint/work/scan.md
```

It reports: routes found; internal links pointing at routes that do not exist; routes nothing links
to; backend functions no client code references; stub markers (TODO, "coming soon", empty handlers,
`href="#"`, hard-coded mock data). It understands Next.js (app and pages routers), React Router
`path=` routes, and Convex functions; on anything else it still reports stub markers and says what it
could not map. It skips dev-tooling folders at the repo root (`tools/`, `scripts/`, `docs/`, `tests/`)
so their strings do not show up as app links. Every line is a lead. A function flagged as unreferenced may be called by a webhook or
a scheduler; read before reporting.

## 2. Blind audit (static)

Spawn `agents/blind-auditor.md` with the repo path, the path of `scan.md`, and the output path for
`audit.md`. Its prompt must not contain the PRD, the feature list, or your summary of what the app
is for beyond one neutral line ("a web app in this folder"). It writes `audit.md`: every screen,
every control that changes something and what it is wired to, every backend function and who calls
it, the CRUD matrix as built, the promises in the copy, and where state lives.

Without subagents, do the audit yourself now, before step 3, and say it was not independent.

## 3. Intent (written before you read the audit)

| Found | Intent is |
|---|---|
| `docs/blueprint/` + `feature_list.json` | Those. Copy the list to a temp file first so `guard` can check it afterwards |
| A PRD, spec, `Grilled.md` or `founder/` folder, but no checklist | Those documents (for `founder/`, read `founder.py digest` and `references/viability.md` "In validate mode"); generate `feature_list.json` from them with `agents/qa-checklist.md` |
| Nothing | The short interview in `interview.md`, then a minimal `PRD.md`, then the checklist |

- **The owner's current words outrank an old document.** If what they say now conflicts with a
  `Grilled.md` or spec, use what they say now and list the conflict under Questions for the owner.
- **Owner not available:** work from what is written, put every guess under Assumptions, and head
  the report "Intent unconfirmed". Do not stall.
- **The minimal `PRD.md`** has: roles, jobs, flows, and a **Test fixtures** section (the accounts
  and data the test steps start from). For an app with no accounts the known starting state is
  "a fresh browser profile with empty storage", and the fixtures are the sample inputs.
- **The checklist is generated here, from intent,** by `agents/qa-checklist.md` working from
  whatever documents exist (it does not need a full TECHNICAL or DESIGN document). Then sweep
  `completeness-catalog.md` and the product type's expected items so intent includes what the
  original plan forgot. Mark those `source: catalog` or `product-type`, so the report can separate
  "you asked for this and it is missing" from "nobody asked for this and you need it".

## 4. Flow walk (live)

Only if the app runs locally. Start it the way the repo documents (`init.sh`, `npm run dev`, the
project's run skill). Spawn `agents/flow-walker.md` with the checklist, the test fixtures, and the
local URL. It follows `test_steps` for priority 1 and 2 items, plus one unscripted first-time-user
pass per role, and records evidence for each.

Signing in: seeded test accounts on a local or test host only. If the app has no test accounts, that
is itself a finding (catalog section 14), and the walk covers the signed-out surface only.

Three ways this step can go, and the report header says which:
- **Ran:** statuses come from what happened.
- **Could not run** (missing env, broken build): the exact error is the first finding; continue static-only.
- **Not attempted** (the owner asked for a static audit, or there is no safe place to run it): say so; static-only.

Static-only means no item is `pass`. A code reading can still prove a failure: see `broken` below.

## 5. Statuses

| Status | Meaning | Evidence required |
|---|---|---|
| `pass` | Exercised in the running app and behaved as the steps expect | Snapshot, screenshot path, or command output |
| `untested` | Code appears complete and connected, but it was not exercised | `file:line` of the UI entry point and the handler |
| `partial` | Some steps pass, some fail, or a required state is absent (no empty state, no error state) | Which step failed, and what was seen |
| `broken` | Present and reachable, and gives the wrong result. Live: it failed when used. By reading: only when the code path is deterministic and you can cite the lines that produce the wrong result (a success message shown in the failure branch). Write "by reading" in the evidence | The step and the error, or the `file:line` chain |
| `unwired` | One half exists without the other: a backend function nothing calls, or a screen nothing links to | `file:line` of the half that exists, and the search that found no caller |
| `stub` | The control is on screen but does nothing real: empty handler, placeholder, mock data, or it keeps in the browser what should be saved on the server | `file:line` |
| `missing` | No trace in the code or the interface | The searches run |
| `unchecked` | Could not be judged from here: needs a deploy, a third-party dashboard, a secret, or a real device | What would be needed to check it |

`unwired` and `stub` are the two that code review and "it compiles" both miss, and the two this
skill is most useful for. Look for them deliberately.

When several gaps share one cause (four order bugs that all come from treating the browser's copy
as the record), say so in the report's fix-first list. One root fix is worth more to the owner than
four separate tickets.

## 6. Diff

Three lists:
1. **Required, not delivered:** checklist items with status missing, stub, unwired, broken, partial.
2. **Delivered, not required:** things in the audit with no checklist item. Either the plan was
   incomplete (add an item, `source: audit`) or the feature is scope creep (ask the user).
3. **Flow breaks:** any of the ten flow rules violated, even when every individual feature works.

## 7. Severity

| Severity | Test |
|---|---|
| Blocker | A role cannot finish a core job; or money, lockout, data loss, or exposure of another user's data |
| Major | A version-one feature is missing or broken, and there is a workaround or it is not on a core path |
| Minor | A state, message, or polish item; the job still completes |

## 8. The report

Write `docs/blueprint/gap-report.md` in exactly this shape:

```markdown
# Gap report: <app> (<date>)

Scope: <static only | static + live walk>. App: <ran | could not run: error | not attempted: reason>.
Roles walked: <list | none>. Intent: <confirmed by the owner | unconfirmed>. Blind audit: <independent | not independent>.

## Fix first (max 5)
1. <ID> <one line>. Severity. Evidence: <...>

## Summary
| Status | Count |   | Severity | Count |
Checklist: <n> items, <n> pass, <n> untested, <n> with gaps.

## Required, not delivered
| ID | Feature | Status | Severity | Evidence | Suggested fix |

## Flow breaks
| Flow | Rule broken | What happened | Evidence |

## Delivered, not required
| What | Where | Add to checklist or question for the owner |

## Recommended for this kind of product
Product type: <type>. Industry: <industry>. These are suggestions, not gaps.
| Recommendation | Tier (expected / recommended / optional) | Already there? | Why |

## Could not check
<what was not verified and why>

## Questions for the owner
```

"Suggested fix" is one line naming the class of problem ("no server-side role check on any team
mutation"), so the fix covers every instance and not just the row.

## 9. Update the checklist, then stop

- Set `status` and `evidence` on every item, and `severity` (blocker, major, minor) on every item
  with a gap. `passes: true` only where status is `pass`.
- Requirements the audit uncovered: if the list existed before this run, append them with
  `checklist.py merge` and run `checklist.py guard <copy from step 3> feature_list.json`. If the
  list was created in this run, add them directly; there is nothing to guard yet.
- Run `checklist.py validate`.
- Tell the user the fix-first five and the counts, and ask which to fix. Fixing happens in the
  user's build process, one item at a time, each re-tested against its own steps.

## Re-running

A later validate run is cheaper: walk only items not yet `pass`, plus priority 1 items as a
regression check. Report what changed since the last report (newly passing, newly broken).
