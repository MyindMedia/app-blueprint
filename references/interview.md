# Interview

The goal is the least number of questions that still leaves nothing important guessed. People get
tired after about five rounds, and tired answers are worse than no answers.

## How to ask

- Use the question tool. Up to four related questions per round, each multiple choice with your
  recommended option first and a free-text escape. Propose, do not interrogate: "Two roles, Owner and
  Member (recommended)" gets a better answer than "What roles are there?".
- Read the folder first. Do not ask what a brief, mockup, or existing code already answers.
- Infer what a sensible builder would infer and record it under **Assumptions**. The user reviews
  that list at the end, which is cheaper for them than answering each one.
- Ask only when the answer changes what gets built. "Which shade of blue" does not. "Can a member
  delete another member's work" does.
- Each question must stand alone: say what you found if the question depends on it.
- Keep a running record in `docs/blueprint/work/interview.md`: question, answer, and what it decided.

## Rounds (new mode)

**Round 1: the idea.** What problem, for whom, and what they use today instead. What does success
look like in one sentence (the outcome, not a feature). Is this a new product, an internal tool, or
a client build. **Product type and industry:** propose the closest type from
`product-types.md` ("this reads as a booking app for the music industry: right?") and let the owner
correct it; every later recommendation hangs off this answer. If a `founder/idea.md` exists, read
it and skip what it already answers.

After round 2, run the viability gate (`viability.md`) before going further: there is no point
choosing a stack for an idea the owner is about to change.

**Round 2: roles and jobs.** Propose the roles you inferred. For each role, propose its three to
five jobs ("a coach comes here to: assign a plan, review check-ins, message a client"). Jobs are
what every later feature must trace back to, so get these right. Ask what is explicitly out of
scope for version one.

**Round 3: platform and stack.** Web, iOS, Android, or a combination, and which comes first.
Then the stack: run `stack.py show`, present the saved default as one option ("Use my default:
Convex, R2, Resend, Clerk, Netlify") with "change a layer" and "pick a different preset" as the
others. If no default is saved, show `stack.py presets` and save the choice. Ask about any layer the
default leaves as "ask per project" only if this app needs it (payments, push, search, AI).

**Round 4: data, money, and sensitivity.** The main things the app stores, in the user's words.
Who can see whose data. Does money change hands, and how (one-time, subscription, marketplace).
Any health, financial, children's, or other regulated data. Which emails or notifications matter.

**Round 5: shape and constraints.** Design direction (an existing brand, a reference app or site,
or "you choose"). Deadline or launch event. Anything that must integrate. Anything that must not happen.

Skip a round the folder already answers. Stop early if the app is small. Never exceed five interview
rounds; remaining unknowns go to **Open questions** in `PRD.md` with your default answer next to each.
The viability gate and the feature cut line add up to three more rounds later in the run, so the
owner answers about eight in total. If you are heading past that, combine questions or assume.

## Short interview (validate mode, no blueprint yet)

Two rounds. Round 1: what is this app for and who uses it; propose the roles and jobs you read from
the code and ask for corrections. Round 2: what did you expect to work that you are not sure works;
anything you already know is unfinished (so the report can separate known gaps from surprises).

## Signals that change the plan

| The user says | Do |
|---|---|
| Health, patients, payments, lending, minors | Flag regulated data in `TECHNICAL.md`; point to compliance review before build |
| "Like <existing app>" | Give market research that name; do not copy its name, branding or assets |
| "Just a simple app" | Still run the completeness catalog. Simple apps skip the same small things |
| Two or more platforms | One checklist, with a `platform` field per item, not two lists |
| "I'll figure out payments later" | Record payments as out of scope, and add the non-paying-user states anyway |
