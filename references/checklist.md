# feature_list.json

The checklist is the contract between the plan and the build. An agent builds one item, runs its
test steps, records evidence, and only then marks it passing. It is JSON because agents tidy, merge
and quietly drop markdown bullets far more readily than JSON objects.

## Format

A JSON array at the repo root. One object per feature.

```json
[
  {
    "id": "AUTH-004",
    "area": "auth",
    "kind": "implied",
    "priority": 1,
    "risk": "high",
    "platform": "web",
    "role": "any",
    "flow": "F-01",
    "description": "A signed-out visitor who opens a deep link is sent to sign in and then returned to that link.",
    "test_steps": [
      "Sign out.",
      "Open /projects/<seeded project id> directly.",
      "Expect a redirect to the sign-in screen.",
      "Sign in as member@test.local.",
      "Expect to land on /projects/<that id>, not on the home screen."
    ],
    "source": "catalog",
    "passes": false,
    "status": "untested",
    "evidence": ""
  }
]
```

| Field | Values | Notes |
|---|---|---|
| `id` | `AREA-NNN` | Unique. Never reused, never renumbered |
| `area` | auth, team, `<entity>`, files, mail, billing, settings, onboarding, nav, admin, legal, launch | Groups the summary |
| `kind` | core, implied, edge, launch | core = the user asked for it; implied = a core feature needs it; edge = unhappy path; launch = needed to ship |
| `priority` | 1, 2, 3 | 1 = the app is not usable without it; 2 = version one; 3 = can follow |
| `risk` | low, medium, high | high = money, lockout, data loss, or seeing someone else's data |
| `platform` | web, ios, android, all | |
| `role` | a role name, or any | Who performs the test |
| `flow` | `F-NN` or `""` | The flow in `PRD.md` this belongs to |
| `description` | one sentence | States behavior a user could observe, not an implementation |
| `test_steps` | array of strings | See below |
| `source` | interview, meeting, founder, market, ux, ui, dev, catalog, product-type, industry, blind-pass, audit | Where the item came from |
| `origin` | `REQ-NNN`, or a list of them | Items that came from a meeting: the discussion-log entries behind them. Leave it out otherwise. `checklist.py link` uses it to fill the log |
| `supersedes` | a checklist ID | When a later decision replaces an approved item: the new item names the old one, and the old one drops to priority 3 |
| `passes` | true / false | true only with evidence |
| `status` | untested, pass, missing, stub, unwired, broken, partial, unchecked | Set in check and validate mode; see `validate.md` |
| `severity` | blocker, major, minor | Validate mode, on items with a gap. Leave it out otherwise |
| `evidence` | string | Command + output, screenshot path, snapshot, test name, or `file:line` for static findings |

`id`, `priority`, `description`, `test_steps` and `passes` are the fields other build harnesses
commonly read; keep them present and keep their meaning.

## Writing items

- **One capability per item, sized like something a person would name.** "User can manage projects"
  is five items (create, list, view, edit, delete). But "create a project" is one item whose steps
  cover the form, its validation and where you land; it is not one item per field or per message.
- **Keep the list finishable.** A small app lands between roughly 80 and 200 items. Each is a
  build-and-test unit worked one at a time; a list of 600 does not get finished, which defeats the
  point. Fold low-risk states and variants into the parent item's steps. `checklist.py validate`
  warns past 300.
- **Describe behavior, not code.** "Deleting a project asks for confirmation and removes its files"
  not "call `deleteProject` mutation".
- **The commonly missed small functions always get their own item**, because a step buried in a
  bigger item is the step that gets skipped: account recovery, sign-out, return to the intended
  page after sign-in, the first-time empty state of the main screens, delete confirmation,
  double-submit protection, stored-file cleanup, payment confirmed by webhook, another user's data
  refused. Everything else that is small (a loading state, one validation message, a disabled
  button) is a **step** in its parent item. That is the whole rule for what to fold and what to keep.
- **Unhappy paths that behave differently are items.** At least one `edge` item per flow.
- **Behavior with no screen** (a webhook delivered twice, a scheduled job, a signed link refused)
  still gets an item. Its steps may call the endpoint or use a development tool, as long as each
  check lands on something observable: a row, a status on screen, a response code. Name the tool
  in `TECHNICAL.md` under Test fixtures so the step can be run.
- **Priority 1 should be short.** If more than about a third of the list is priority 1, the cut
  line has not been drawn.

## Writing test steps

Written for an agent that has never seen the app and will follow them literally.

- Start from a known state: "Sign in as owner@test.local" or "Sign out", never "from the dashboard".
  In an app with no accounts the known state is "Open the site in a fresh browser profile".
- Use the seeded test accounts and data named in `TECHNICAL.md` under Test fixtures.
- One action per step. Every check starts with "Expect".
- Name what is on screen: the button label, the route, the message text.
- End on something observable. If the last step is an action, the test proves nothing.
- Include the negative when the risk is high: "Sign in as other@test.local, open the same URL,
  expect a not-found or no-access screen".
- Three to ten steps. Longer means the item should be split; one or two means it is probably a
  step of something else.

## Rules after approval

- **Append-only.** `description` and `test_steps` of an approved item do not change. If the
  requirement changed, add a new item and set the old one's `status` note in the gap report.
- **`passes: true` requires `evidence`.** `checklist.py validate` rejects a passing item with none.
- **Nothing is deleted.** A feature cut from scope gets `priority: 3` and a line in `PRD.md`.

## Tools

```bash
python3 <skill>/scripts/checklist.py validate feature_list.json     # schema, duplicate IDs, weak steps
python3 <skill>/scripts/checklist.py summary feature_list.json      # counts by area, kind, priority, status
python3 <skill>/scripts/checklist.py coverage feature_list.json     # per area: how many are there, partly there, or absent
python3 <skill>/scripts/checklist.py trace feature_list.json docs/blueprint/discussion-log.json   # fails if a meeting requirement is on no item and not closed
python3 <skill>/scripts/checklist.py guard old.json feature_list.json   # fails if an approved item was altered or removed
python3 <skill>/scripts/checklist.py merge feature_list.json additions.json   # append new items, assign free IDs
```

Before changing an approved list, copy it (`cp feature_list.json /tmp/feature_list.before.json`) and
run `guard` afterwards.
