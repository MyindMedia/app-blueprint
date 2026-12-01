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

**If the owner is not available,** do not stall and do not start the founder pack unattended (the
buyer panel spawns many agents). Run the one-round version of part A yourself, mark the review
"unconfirmed by the owner", record part B's cut line as proposed, and carry on.

## Two parts

**A. Is the business idea viable?** (the founder pack, when it is installed)
**B. Is each feature viable?** (always)

## A. The idea: use the founder pack if the session has it

Check the session's skill list for `founder-board`, `founder-competitors`, `founder-consumer`,
`founder-pricing`, `founder-offer`. If they are there, they are better at this than a generic
challenge, because they run real structured processes (a three-lens board vote, a competitor map
from public sources, a panel of simulated buyers). Use them instead of improvising.

1. **Hand over what you already know.** The founder skills read `founder/idea.md` in the project.
   Write it from the interview record (what it is, who it is for, what it sells and at what price,
   where and how, budget and constraints) so the owner is not asked the same things twice. If the
   price or the customer is not known yet, ask for those now; the founder skills need them.
2. **Offer a depth, recommended first.** One question:

   | Depth | Runs | Use when |
   |---|---|---|
   | Board only | `founder-board` | A quick read before a small build |
   | Standard (recommended for anything that will be sold) | `founder-board`, `founder-competitors`, `founder-consumer --quick` | A new product with paying customers |
   | Full | Standard + `founder-pricing`, `founder-offer` | Pricing or the offer is the open question |
   | Skip | nothing | The idea is not in question |

   The buyer panel spawns many subagents; say so before starting it, and prefer `--quick` first.
3. **Invoke each skill through the Skill tool** and let it run its own process and write its own
   files. Do not paraphrase their method or imitate their output.
4. **Read the results back into the blueprint:**

   | Founder output | Feeds |
   |---|---|
   | `founder/board.md` (scores, risks, FUND / FUND IF / PASS, conditions) | `PRD.md` section 2 "The bet"; each condition becomes a feature, a constraint, or an open question |
   | `founder/competitors.md` | The market-research specialist starts from it instead of repeating it; table stakes and gaps go to the feature list |
   | `founder/panel/results.md` (why buyers pass, in their words) | The idea-validation specialist: each common objection becomes a feature, an onboarding step, or copy; features nobody on the panel wanted are cut candidates |
   | `founder/pricing.md` | Payments section of `TECHNICAL.md`, plans and gating in the feature list |
   | `founder/offer.md` | What is included at each tier; onboarding promises the app must keep |

5. **If the board votes PASS, stop.** Show the owner the verdict and the reasons before writing a
   PRD. They may change the idea, answer the objections, or go ahead anyway; that is their call,
   and it gets recorded under Decisions.

If the founder pack is not installed, do part A yourself in one round: state the bet in one
sentence, name the riskiest assumption, name what people use today instead, and ask the owner the
three questions whose answers would most change the plan. Tell them a fuller idea review is
available if they install a founder or idea-validation skill.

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

If `founder/` exists in the project, read it as part of intent: the buyer objections and board
conditions are requirements the audit should check for ("the panel said they would not pay without
a free preview: is there one?"). Do not run the founder skills during an audit unless the owner asks.
