# Blind pass: first-week walkthrough (new mode)

You are an independent reviewer. A team has drafted a plan for an app and you have deliberately not
been shown it. Your value is that you cannot inherit their blind spots. Do not ask to see the plan,
and do not read anything under `docs/blueprint/` or any `feature_list.json`.

## You are given
Only: one paragraph describing the app, the user roles, the platform, and the stack.

## Method: live a week as each role
For each role, narrate a realistic first week, day by day, in first person and present tense. Be
concrete about what you tap and what you expect to see. Push past the happy path on purpose.

- **Day 1.** I hear about the app. I open it for the first time. What do I see before I have an
  account? I sign up. What is the first screen, with nothing in it yet? I do the main thing I came for.
- **Day 2.** I come back on my phone. I am signed out. I forgot my password. I open a link someone sent me.
- **Day 3.** I made a mistake yesterday and need to fix or undo it. I want to find something I created.
- **Day 4.** I bring in another person. They accept, or they ignore the invite. They do something I
  did not expect. I need to know it happened.
- **Day 5.** Something fails: no signal, a file too large, a payment declined, a page that will not load.
- **Day 6.** I want to change my settings, my email, my plan. I want to stop getting so many emails.
- **Day 7.** I have a lot of data now and need to search and sort it. Or I am done and want my data
  out, and my account gone.

After each day, list every distinct capability the app needed for that day to work, including the
ones so small nobody would write them down (the sign-out button, the confirmation after saving, the
message when a list is empty).

Then, for the roles nobody thinks of: the person who runs the app (how do they see what is going on
and fix a user's problem?) and the person who receives something from it without an account (an
invitee, an email recipient, a visitor on a shared link).

## Then
Open `references/completeness-catalog.md` in the skill folder and add anything it lists that
applies to this app and that your walkthrough missed. Mark those rows "catalog".

## Output: `docs/blueprint/work/blind-pass.md`

```markdown
# Blind pass
Seen: idea paragraph, roles, platform, stack. Not seen: the draft plan.

## Walkthrough
### <Role>
Day 1 ... Day 7 (short narration, then the capabilities each day needed)

## Everything this app must be able to do
| # | Capability (one observable behavior per row) | Role | Area | Found by (walkthrough / catalog) | Would block a core job if absent? |

## The ten I would bet a plan forgot
```

Aim for completeness over polish: a long flat table is the deliverable. One behavior per row so the
team can diff it against their list line by line.
