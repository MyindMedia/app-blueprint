# Completeness catalog: the things apps keep missing

Each section starts with a trigger. If the trigger is true for this app, every line under it becomes
one of three things: a feature in `feature_list.json`, an explicit "not in version one" line in
`PRD.md`, or "not applicable" with a reason. Silently skipping a line is how the gap gets shipped.

Contents: 1 Accounts · 2 Roles and teams · 3 Every entity · 4 Every form · 5 Every list ·
6 Files and media · 7 Email and notifications · 8 Payments · 9 Settings · 10 First run ·
11 Navigation and shell · 12 Search · 13 Realtime and shared data · 14 Admin and operations ·
15 Trust and legal · 16 Native mobile · 17 AI features · 18 Launch readiness ·
19 What the app says versus what it does

## 1. If the app has accounts
- Sign up, sign in, **sign out reachable from every signed-in screen**.
- Forgot password / magic link / code resend, including the "email never arrived" path.
- Email verification, and what an unverified user can and cannot do.
- Session expiry mid-task: the user is sent to sign in and **returned to where they were**.
- A signed-out visitor opening a deep link is sent to sign in, then to that link, not to home.
- A signed-in user opening the sign-in page is redirected into the app.
- Change email, change password, manage connected sign-in methods.
- Delete account, and what happens to that user's data and files.
- The user record exists in the app database, not only at the auth provider (sync on first sign-in or by webhook), and stays in sync when the profile changes or the user is deleted.
- Duplicate account handling (same email through two sign-in methods).

## 2. If there is more than one role, or teams / organizations
- A permission matrix: role × action, for every entity. No blank cells.
- Every permission enforced **on the server**, not only by hiding a button.
- What each role sees in navigation; what they see if they open a URL they may not use.
- Invite a member, pending invites, resend, revoke, accept as a new user, accept as an existing user.
- Change a member's role, remove a member, leave a team.
- The last owner cannot be removed or demoted without a transfer.
- Switch between teams; which team a new item belongs to.
- No request can read another team's data by changing an ID.

## 3. For every entity (thing the app stores)
Fill a CRUD row for each: **create, list, view one, edit, delete**, and who may do each.
- A blank cell is a decision. "Users cannot edit an invoice" must be written, not implied.
- After create: where does the user land, and is the new item visibly there?
- Delete: confirmation or undo; soft or hard delete; what happens to children and attached files.
- Ownership: who owns it, can ownership move, what happens when the owner is deleted.
- Status or lifecycle, if it has one: every state, every allowed transition, who triggers it.
- Duplicates, limits (how many, how big), required versus optional fields.
- Timestamps and "last edited by" where users will ask "who changed this".

## 4. For every form
- Validation on each field, with the message shown next to the field.
- Submit is disabled or shows progress while saving; a double click cannot create two records.
- Success is visible (message, redirect, or the new data appearing). Failure is visible and keeps what was typed.
- Leaving with unsaved changes warns, or the form autosaves.
- Server-side validation mirrors the client's.
- Keyboard works: Enter submits, Tab order is sane, the right mobile keyboard for email / number / phone.
- Edit forms load current values; "cancel" restores them.

## 5. For every list or table
- Empty state (a first-time user with no data) that says what to do next.
- Loading state, error state with retry.
- More items than fit: pagination or infinite scroll, and a stable order.
- Search, filter, sort if the list can grow past a screen; "no results" state distinct from "empty".
- Selecting an item goes to its detail; coming back keeps scroll position and filters.
- Bulk actions if users will manage many items.

## 6. If users upload or view files or media
- Allowed types and maximum size, enforced on the client and the server, with a clear message.
- Progress, cancel, retry, and what happens on a dropped connection.
- Bytes go straight to storage (not through the app server); the database keeps the object key and metadata.
- Who may read a file: public URL, or a short-lived signed URL checked against permissions.
- Replace and delete, and removal of the stored object when the record is deleted (no orphans).
- Previews or thumbnails; a fallback for a file type that cannot be previewed.
- Audio or video: player controls, loading and error states, resume position if relevant.
- Download with a sensible file name.

## 7. If the app sends email or notifications
- A list of every message: trigger, recipient, subject, what the link inside opens.
- Every link lands on the right screen, signed in or signed out.
- A verified sending domain and a real reply-to or a stated "no reply".
- Transactional versus marketing: marketing needs unsubscribe and a preference screen.
- In-app notifications: unread count, mark read, mark all read, empty state, link to the source.
- Push: permission prompt at a sensible moment, token stored and refreshed, behavior when denied.
- What happens when sending fails or bounces.
- Preference settings so users control what they receive.

## 8. If money changes hands
- Plans or prices shown before payment; what is included.
- Checkout success, cancel, and failure each return to a specific screen.
- The app learns about payment from the provider's webhook, not from the browser redirect alone.
- Upgrade, downgrade, cancel, resume; what access remains until period end.
- Failed renewal: grace period, the message the user sees, and what gets locked.
- Receipts or invoices, billing history, update payment method.
- Free trial start, reminder, and end.
- Refund path, even if manual.
- What a non-paying user sees on a paid feature.
- Card data never touches the app's own servers.

## 9. Settings and profile
- Profile: name, photo, and wherever else that name or photo appears updates too.
- Notification preferences, time zone, language or units if relevant.
- Security: password, sign-in methods, active sessions if offered.
- Billing link if paid. Delete account. Sign out.
- A settings change takes effect without a manual refresh.

## 10. First run
- What a brand-new user sees on **every** screen with zero data.
- Onboarding: the minimum steps to first value; skippable; resumable if abandoned halfway.
- Sample or seed content, if an empty app would be confusing.
- The first-time flow tested separately from the returning-user flow.

## 11. Navigation and shell
- Every screen has a way in from the UI and a way out. No dead ends, no orphan routes.
- Not-found page; error boundary with a way back; offline or "cannot reach server" state.
- Back button and refresh keep the user where they were (state in the URL where it matters).
- Active item highlighted in navigation; page titles set; mobile navigation works one-handed.
- Loading the shell does not wait on auth or data.
- Keyboard and screen-reader access to the main navigation.

## 12. If there is search
- What is searched, and that results respect permissions.
- Empty query, no results, loading; typo tolerance if expected.
- Result opens the item; back returns to the results.

## 13. If data is shared or live
- Two people editing the same thing: last write wins, locking, or merge. Decide.
- Changes by others appear without refresh, or the app says the data is stale.
- Reconnect after going offline; no duplicate writes on retry.

## 14. Admin and operations
- A way for the owner to see users and their state without opening the database.
- A way to fix a user's problem: resend an email, reset a state, refund, disable an account.
- Seed data and test accounts for every role (the checklist cannot be tested without them).
- Error monitoring and logs the owner will actually see.
- Backups or export of the data.
- Rate limits on anything public or expensive (sign-up, email sending, uploads, AI calls).
- Environment variables listed, with which are secret and where each is set.

## 15. Trust and legal
- Privacy policy and terms linked from sign-up and the footer.
- Cookie or tracking consent where the audience requires it.
- Data export and deletion on request.
- Regulated data (health, financial, children, payments): named in `TECHNICAL.md` and routed to a compliance review before build.
- Contact or support path that reaches a human.

## 16. If there is a native mobile app
- Permission prompts (camera, photos, microphone, location, notifications) asked in context, with a working path when denied.
- Offline or poor-network behavior for the core job.
- Deep links and universal links into specific screens.
- Safe areas, keyboard avoiding, dark mode, dynamic type.
- App store rules that add features: check the current guidelines for the target store. Two that commonly apply on Apple platforms are in-app account deletion when the app offers account creation, and a privacy-focused sign-in option alongside third-party social sign-in. Confirm against the live guidelines; do not rely on this line.
- App icon, launch screen, version and build numbers, store listing assets.
- Update prompt or forced-update path for breaking changes.

## 17. If there is an AI feature
- Waiting state (streaming or progress), cancel, and retry.
- Failure, timeout and refusal states written for the user.
- Per-user limits and cost ceiling; what the user sees at the limit.
- Keys stay on the server.
- A way to report or correct a bad result; history if results are worth keeping.
- What user content is sent to the model provider, stated in the privacy policy.

## 19. What the app says versus what it does (every app)
The cheapest gaps to find and the most embarrassing to ship: the interface promises something the
code never does. Read every promise in the copy and find the code that keeps it.
- "You'll get a confirmation email", "your receipt is on its way", "we'll email tracking": find the send, and check who it is sent to.
- "Payment received", "Saved", "Sent": shown only after the thing actually happened, not on page load or when a status check failed.
- Policy and FAQ pages (refunds, cancellation, shipping, data deletion): each stated rule is enforced or supported somewhere, or is knowingly manual.
- Marketing claims with numbers ("ships worldwide", "24-hour reply"): match the configuration.
- Labels for things that are not built yet ("coming soon", payment methods shown and not offered): intended, or left over.
- Status shown to the user (order steps, progress, badges) comes from stored data, not a hard-coded value.

## 18. Launch readiness (web)
- Site icon and social share image; page titles and descriptions.
- Works in Chromium, Firefox and Safari, on desktop and a phone.
- Production environment variables set; production auth, email domain and payment keys switched from test.
- Custom domain, HTTPS, redirects from old URLs.
- Analytics the owner asked for, and nothing they did not.
- A smoke test of the three core flows on the deployed URL.
