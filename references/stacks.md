# Stacks: layers, presets, and what each choice drags in

## Layers

A stack is one choice per layer. A layer may be "none" or "ask per project".

| Layer | Decides | Common choices |
|---|---|---|
| `platform` | Where it runs | web, iOS, Android, web + iOS |
| `frontend` | UI framework | Next.js, Vite + React, SvelteKit, SwiftUI, Expo / React Native |
| `database` | Rows and queries | Convex, Supabase (Postgres), Firebase Firestore, Postgres + an ORM |
| `storage` | Files and media | Cloudflare R2, S3, Supabase Storage, Firebase Storage |
| `auth` | Sign-in and sessions | Clerk, Supabase Auth, Firebase Auth, Auth.js |
| `email` | Transactional mail | Resend, Postmark, SendGrid |
| `payments` | Money | Stripe, RevenueCat (in-app purchase), none |
| `hosting` | Deploy target | Netlify, Cloudflare Pages, Render, Fly.io, app stores |
| `jobs` | Background and scheduled work | the database's own scheduler, a queue, cron |
| `realtime` | Live updates | built into the database, websockets, none |
| `search` | Text search | database full-text, Algolia, Typesense, none |
| `push` | Push and SMS | APNs / FCM, OneSignal, Twilio, none |
| `monitoring` | Errors and logs | Sentry, the host's logs, none |
| `analytics` | Usage | PostHog, Plausible, none |
| `ai` | Model provider | Anthropic, OpenAI, none |

Presets live in `assets/stack-presets.json`; `stack.py presets` prints them. A user can name any
product for any layer: the list above is a starting point, not a whitelist.

## What each choice implies

These become rows in `TECHNICAL.md` and items in `feature_list.json`. They are requirements, not
implementation recipes: check the provider's current docs before writing code, because SDKs change.

### Auth provider separate from the database (Clerk, Auth.js, Firebase Auth with another DB)
- The app database needs its own user record. Decide how it is created and kept current (on first
  authenticated request, or by the provider's webhook), and what happens on profile change and deletion.
- Every server function that returns or changes user data checks identity itself.
- Sign-in, sign-up, verification and reset screens are the provider's or yours: decide, and style either.
- Roles and organizations: stored at the provider, in your database, or both. Pick one source of truth.
- Separate development and production instances, each with its own keys and allowed URLs.

### Object storage (R2, S3)
- Upload by presigned URL so bytes skip the app server; the database stores the object key, size, type and owner.
- Private files are read through short-lived signed URLs issued after a permission check.
- Public files are served from a bucket behind a CDN domain.
- Deleting a record deletes its object. Abandoned uploads are cleaned up.
- CORS on the bucket for browser uploads. Size and type limits enforced when the URL is issued.

### Document or reactive database (Convex, Firestore)
- Indexes are declared for every query pattern; lists are paginated.
- Access rules or per-function checks cover every table. A table with no rule is an open table.
- Schema changes need a migration plan for existing rows.
- Scheduled and background work uses the platform's scheduler; list each job and its trigger.

### Postgres-backed platform (Supabase)
- Row-level security policies on every table, tested as each role.
- Migrations checked in. Storage buckets have their own policies.

### Email provider
- Sending domain verified (SPF, DKIM) before launch; a from-address and reply-to chosen.
- A template per message in the email list. Bounce and complaint handling.
- Marketing mail needs unsubscribe; transactional mail does not, but must be genuinely transactional.
- Sends happen on the server, triggered by an event, and a failed send is logged.

### Payments
- Product and price objects created in the provider; test and live modes kept separate.
- A webhook endpoint that verifies signatures and is safe to receive the same event twice.
- The app's "is this user paid" comes from data written by the webhook.
- A customer portal or your own billing screen for card updates, invoices and cancel.
- In-app purchase rules apply to digital goods sold inside native apps; check the store's current policy.

### Hosting
- Environment variables per environment; secrets never in the client bundle or the repository.
- Preview deploys for branches if the host offers them; production deploy only from the main branch.
- Redirects and headers (caching, security) declared in the host's config file.

### Native app in the mix
- One backend, two clients: every server rule is enforced on the server because the second client
  will not share the first one's UI checks.
- Auth tokens stored in the platform keychain. Push tokens registered per device.
- A build and release path (CI, signing, store review) is part of the plan, not an afterthought.
