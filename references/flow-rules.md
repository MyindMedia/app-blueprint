# Flow rules

A flow is one user job from the moment they decide to do it until it is done and they know it is done.
"The flow doesn't work great" almost always means one of the ten rules below was broken. Check each
flow against all ten, when writing it and when walking it.

## How to write a flow

```
F-03  Invite a teammate            Role: Owner
Start:    Team screen (reached from Settings > Team)
Trigger:  Owner wants a colleague to have access
Steps:
  1. Tap "Invite"                      -> invite sheet opens, email field focused
  2. Enter email, pick role, Send      -> button shows progress; sheet closes; row appears as "Pending"
  3. Invitee opens the email link      -> signed out: sign-up prefilled with that email, then lands in the team
                                          signed in as that email: joins, lands on team home
                                          signed in as another email: told which account the invite is for
End:      Invitee is on team home; owner sees them as "Active"
Unhappy:  invalid email; already a member; already invited (offer resend); invite expired; seat limit reached
Features: TEAM-004, TEAM-005, TEAM-006, MAIL-003
```

Every step names what the user does **and what the app visibly does in response**. A step with no
visible response is a bug waiting to be built.

## The ten rules

1. **Way in, way out.** Every screen is reachable from the interface (not only by typing a URL) and
   has an exit. Draw the navigation map; a node with no inbound edge is an orphan, a node with no
   outbound edge is a dead end.
2. **Every action answers.** Each tap or submit produces a visible result: in progress, succeeded,
   or failed with a reason. Silent success is indistinguishable from failure.
3. **Create lands somewhere.** After making something, the user is taken to it, or to a list where
   it is visibly present. Never back to an unchanged screen.
4. **Sign-in remembers the destination.** Interrupted by sign-in, sign-up, verification, payment or
   onboarding, the user returns to what they were doing.
5. **Destructive actions are recoverable or confirmed.** Undo where possible, confirmation where not.
6. **Every flow has its unhappy paths written.** Bad input, no network, no permission, expired
   session, limit reached, the item was deleted by someone else.
7. **Handoffs line up.** An email, notification or share link opens the exact screen it refers to,
   signed in or out, on desktop or phone.
8. **Zero data is designed.** Each screen in the flow has been considered for a user with nothing yet.
9. **State survives.** Refresh, back, and switching tabs do not lose work or position.
10. **Each role can finish its jobs and only its jobs.** Walk every flow once per role that may use
    it, and once as a role that may not.

## Cross-flow check

After all flows are written, list them and ask for each pair that touches the same entity: does the
end state of one work as the start state of the other? (An item archived in one flow must be handled
by every flow that lists items.) Most "it works alone but not together" bugs live here.
