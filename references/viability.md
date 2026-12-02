# Viability gate: grill the idea and the features before planning them

A complete plan for an app nobody wants is still a waste. Before the specialists spend effort on
flows and data models, the idea and its feature list get challenged, and the owner answers for them.
This runs in new mode after interview round 2 (roles and jobs), and again in miniature whenever a
feature set is added to an existing app.

Skip it only when the owner says the idea is not in question: a client build with a signed brief,
an internal tool replacing a known process, a rebuild of something already selling. Say that you
skipped it and why.

**When it runs.** Part A (the idea) comes after interview round 2 and before the stack question.
Part B (the features) comes after the idea-validation specialist has drawn its cut line.

**If the owner is not available,** do not stall. Part A runs in its owner-away form (below): the board
and the competitor map run on their own, because they only write files and cost little; the buyer panel
waits, because it spawns many agents and needs approvals. Mark the review "unconfirmed by the owner",
record part B's cut line as proposed, and carry on. New mode ends at an approval stop anyway, so
nothing is built on an unconfirmed review.

## Two parts

**A. Is the business idea viable?** (the founder pack, when it is installed)
**B. Is each feature viable?** (always)

## A. The idea: the Founder pack

The Founder pack (`github.com/Jakeschincariol/founder-skill`, MIT, by Jake Schincariol) is eleven
skills that test a business before it is launched: a three-lens board vote, a competitor map from
public sources, a panel of simulated buyers, pricing, the offer, unit economics, marketing, brand,
operations, a launch plan, and a compiled business plan with a computed verdict. They write into
`<project>/founder/`. They run real structured processes, so use them instead of improvising.

### 0. See what is there
```bash
python3 <skill>/scripts/founder.py status <project>     # installed? what has run? what is next?
python3 <skill>/scripts/founder.py digest <project>     # the same, with the headline results, as JSON
```
- **Results already in `founder/`:** read them (`digest`) and use them. Do not run a skill again
  unless the owner changed the idea or the price since it ran.
- **Pack not installed:** offer to install it ("the Founder skills are not installed; they test the
  idea before we plan it. Install them from their repo?"). On a yes, run
  `python3 <skill>/scripts/founder.py install`; it fetches the repo above, copies the eleven skills
  into the skills folder, and never overwrites one that differs. Installing needs the owner's yes,
  because it downloads code. On a no, or with no one to ask, use the built-in version at the end of
  this section and say the idea review was lighter than it could have been.
- **Skills installed as a plugin** appear under the plugin's namespace
  (`founder-skill:founder-board`); invoke them under that name.

### 1. Hand over what you already know
The founder skills read `founder/idea.md`. Write it from the interview record (what it is, who it
is for, what it sells and at what price, where and how, budget and constraints) so the owner is not
asked the same things twice. If the price or the customer is not known yet, ask for those now; the
board and the buyer panel need them. Do not invent a budget, a market size or a competitor.

### 2. Choose the depth

**Owner present.** One question, recommended first:

| Depth | Runs | Use when |
|---|---|---|
| Quick | `founder-board` | A small build, a quick read |
| **Standard** (recommended for anything that will be sold) | board, `founder-competitors`, `founder-consumer --quick` | A new product with paying customers |
| Full | Standard + `founder-pricing`, `founder-offer`, `founder-cfo` | Price, offer or unit economics is the open question |
| Launch-ready | Full + `founder-ops`, `founder-launch` | The app will run a real operation (they feed admin tools and launch items) |
| Everything | Launch-ready + `founder-marketing`, `founder-brand`, `founder-plan` | A business plan with a computed verdict is wanted too |
| Skip | nothing | The idea is not in question (a client brief, an internal tool, a rebuild of something already selling) |

The buyer panel is 20 subagents with `--quick` and 100 without, each writing a file, so say so
first and suggest accept-edits mode for the run. Start with `--quick`.

**Owner away.** Run `founder-board`, then `founder-competitors` (if web tools are available).
Run nothing else: not the buyer panel, `pricing`, `offer` or `cfo` (they build on the panel, and
the panel is the expensive one), and not `marketing`, `brand`, `ops`, `launch` or `plan` (they build
on those). List every skill you did not run under Open questions as "worth running when the owner
is back".
- **Never answer a skill's own questions for the owner.** `founder-board` asks for a missing
  name, customer, product or price. With the owner away, write "not stated" for that field in
  `founder/idea.md`, tell the skill it must not ask, and let it name the gap as an open question.
- **Blocked sources.** Review and pricing sites often refuse automated fetches. Do not retry a
  blocked site or work around it. Use what search results show, label it "from search snippets",
  and let the thin section say it is thin.

### 3. Run them
Invoke each skill through the Skill tool and let it run its own process and write its own files.
Do not paraphrase their method or imitate their output. Order is the pack's: board, competitors,
consumer, pricing, offer, cfo, marketing, brand, ops, launch, plan. Each one's last line names the
next, and `founder.py status` shows what is left.

### 4. Read the results back into the blueprint

| Founder output | Feeds |
|---|---|
| `board.md` (vote, risks, conditions) | `PRD.md` section 2 "The bet" and the Viability review table. Each condition becomes a feature, a constraint, or an open question |
| `competitors.md` | The market-research specialist starts from it; table stakes and the gaps competitors leave go to the feature list |
| `panel/results.md` (why buyers pass, what would flip a no) | Idea validation: each repeated objection becomes a feature, an onboarding step, a preview or copy; features no buyer wanted are cut candidates. Call it "panel evidence", never "customers said" |
| `pricing.md`, `pricing-curve.md` | Plans and gating in the checklist; the Payments section of `TECHNICAL.md` |
| `offer.md` | What each tier includes; promises the app's onboarding must keep |
| `numbers.json`, `cfo.md` (unit economics, break-even) | Per-user cost ceilings and plan limits in `TECHNICAL.md` (storage, email, AI calls); billing items; the metric the admin dashboard must show |
| `ops.md` (how it runs on day one: who does what, routines) | The **Admin and operations** section of the catalog: every routine a person must do becomes an admin screen or a notification, or is named as manual |
| `launch.md` (the first test, the countdown) | Launch readiness (catalog section 18); a waitlist, pre-sale or landing page is a feature if the launch plan depends on it |
| `marketing.md`, `brand.md` | `DESIGN.md` direction (positioning line, voice, name); share-image copy; analytics events the channels need |
| `summary.md`, `business-plan.md` (verdict: Profitable, Not yet, Incomplete) | The top of the approval summary. A verdict of Not yet is shown, not softened |

**Choosing between feature, constraint and open question for a board condition:**
a condition that names something a user would see or do ("script the first five minutes") is a
**feature or flow**; a condition that limits scope, cost or approach ("treat it as an internal
tool", "cap build cost") is a **constraint** in `PRD.md` or `TECHNICAL.md`; a condition that needs a
number, a name or a decision only the owner has is an **open question** with your default answer
beside it. When a condition could be two, record both.

### 5. A PASS, a weak vote, or "Not yet"
A **weak result** is anything that is not a clear fund: a board vote of PASS, a vote where every
member says "fund if" with an average under 5 of 10, or a plan verdict of Not yet.

With the owner present, a weak result stops the run until they decide: change the idea, answer the
objections, or go ahead anyway. That is their call and it is recorded under Decisions. With the
owner away, record it as the first line of `PRD.md` and the first thing in the approval summary
("Board: 3 fund if, average 4.3 of 10: the idea has conditions the owner has not answered"), and
carry on to the approval stop. A weak result is information, never a reason to quietly change the
plan.

### 6. The limits, said once
The buyer panel is simulated: good at surfacing objections and wording, bad at predicting real
conversion, and agreeable by nature, so its buy rate is an upper bound. Confirm the big calls with
real people (a waitlist, a pre-sale, a landing page with a price) before committing money. Never
present panel quotes as customer testimonials.

### Built-in version (pack not installed, or declined)
Do part A yourself in one round: state the bet in one sentence, name the riskiest assumption, name
what people use today instead, and ask the owner the three questions whose answers would most change
the plan (owner away: put them in Open questions with your default answer). Say plainly that a fuller
idea review is available if the Founder skills are installed.

## B. The features: grill the list (always)

Runs after the idea-validation specialist has produced its feature-to-job table. The specialist
proposes; the owner decides. Put the decisions to the owner with the question tool, in at most two
rounds:

1. **The cut line.** Show version one as the validator drew it, and the features it moved to
   "next" or "cut", each with its one-line reason. Options: accept the line (recommended) / move
   specific features back / cut further. Features with no job attached are listed first.
2. **The hard questions.** The three to four questions from the validator's "Questions only the
   owner can answer" that most change the build. Typical ones:
   - Which single job, if it worked perfectly and nothing else did, would make someone pay or come back?
   - This feature serves no job you named. Who asked for it?
   - These two jobs conflict (speed for one role, control for another). Which role wins?
   - What must be true on day one that you do not have yet (content, suppliers, the other side of a marketplace)?
   - If you could only ship half of version one, which half?

Rules for the grilling:
- Ask about viability, not preference. "Do you want dark mode" is not a viability question.
- Give your recommendation with each question. The owner can overrule it.
- Record every answer in `docs/blueprint/work/interview.md` and every cut under "Not doing" in
  `PRD.md` with the reason. A cut that is not written down comes back as scope creep.
- Do not relitigate. Once the owner has decided, the specialists build on that decision.

## In validate mode

If `founder/` exists in the project, run `founder.py digest <project>` and read it as part of
intent. The buyer objections, the "what would flip a no" answers and the board's conditions are
requirements the audit checks for ("the panel said they would not pay without a free preview: is
there one?"), added to the checklist with `source: founder`. `ops.md` routines are checked against
the admin tools that exist; `launch.md` against the launch-readiness items. Do not run the founder
skills during an audit or a review unless the owner asks, and say when a result predates a big
change to the product.
