# Recommendations by product type and industry

The completeness catalog covers what every app needs. This file covers what **this kind** of app
needs: the features a user arriving from any competitor will assume are there, and the ones this
category of product forgets most often.

## How to use it

1. **Classify.** From the interview (new mode), the code and the owner's one-line description
   (validate mode), or the code alone (check mode), pick one product type, plus a second if the app
   is clearly a hybrid, and one industry if one applies ("none" is a valid answer). Say what you
   picked and why in one line; a wrong classification makes every recommendation below it wrong.
   In new and validate mode the owner confirms it. In check mode there is no interview, so state it
   at the top of the report and invite a correction.
2. **Recommend, do not add.** Each recommendation gets a tier and a reason:
   - **expected**: users will assume it. Leaving it out needs a reason.
   - **recommended**: clearly improves the core job; most serious products in the category have it.
   - **optional**: worth knowing about; fine to skip in version one.

   Each type also has an **Often forgotten** line. Those are not a fourth tier: they are the
   edge cases of the expected features. Treat each as **expected** when the app has the feature it
   belongs to (a store that sells stock needs "sold out between cart and payment"), and skip it
   otherwise.
3. **Let the owner choose.** Present expected and recommended items as one multiple-choice round
   (accept all expected / pick / none). Accepted items become checklist entries with
   `source: product-type` or `source: industry`. Declined items go under "Not doing" in `PRD.md`
   with the reason, so the decision is on record.
4. **Check and validate mode:** expected items are part of the checklist and are counted. Recommended
   and optional items go in their own section of the report, never mixed into the gaps. A feature
   nobody asked for is not a defect.
5. This list is general product knowledge, not research on this market. If the market-research
   specialist or a founder-pack competitor map found something different, that evidence wins.

Contents: Product types (1 Marketplace · 2 Team SaaS · 3 Online store · 4 Booking ·
5 Subscription content · 6 Community · 7 Internal tool · 8 Client portal · 9 AI tool ·
10 Field service · 11 Directory) · Industry overlays

## Product types

### 1. Marketplace (two sides: sellers / providers and buyers)
- **Expected:** separate onboarding for each side; listing create, edit, pause, delete; search with
  filters; a listing page; buyer-to-seller contact or checkout; order or request status both sides
  can see; reviews or ratings; seller payouts; a way to report a listing or user.
- **Recommended:** seller verification; saved items; notifications on each status change; dispute
  and refund path; seller dashboard with earnings; featured or sorted results.
- **Often forgotten:** what a buyer sees when there are no listings yet (cold start); what happens
  to open orders when a listing or seller is removed; platform fee shown before checkout; tax and
  payout identity requirements of the payment provider; admin tools to moderate.
- **Ask the owner:** which side do you have already? Who sets the price? Do you hold the money?

### 2. Team SaaS / B2B tool
- **Expected:** workspaces or organizations; invite members; roles; per-seat or per-plan billing;
  settings for the workspace and for the user; data scoped to the workspace everywhere.
- **Recommended:** audit trail of who changed what; export (CSV); activity feed; onboarding
  checklist to first value; usage limits per plan with a clear upgrade prompt; SSO later.
- **Often forgotten:** the last-owner problem; what a removed member's data becomes; switching
  workspaces; plan downgrade when over the lower plan's limits; trial end.
- **Ask the owner:** who pays, the person or the company? What is the unit of billing?

### 3. Online store
- **Expected:** catalog with product pages; variants and stock; cart that survives a refresh;
  guest checkout; shipping and tax shown before payment; order confirmation page and email; order
  lookup; returns and shipping policy pages.
- **Recommended:** discount codes; abandoned-cart email; low-stock and sold-out states; order
  status emails with tracking; search; related products; reviews.
- **Often forgotten:** stock decremented once per paid order even if the webhook repeats; sold out
  between cart and payment; an order admin view to fulfil from; refunds; what the confirmation page
  shows on refresh or to a stranger with the URL; custom or personalized items and their approval.
- **Ask the owner:** who fulfils and how do they learn about an order? Physical, digital, or made to order?

### 4. Booking / scheduling
- **Expected:** availability that the provider controls; time zones handled; booking confirmation
  by email with a calendar file; reschedule and cancel by the customer; reminders; the provider's
  calendar view.
- **Recommended:** deposits or prepayment; buffer time between bookings; cancellation policy
  enforced by the app; waitlist; calendar sync; intake questions at booking.
- **Often forgotten:** two people booking the same slot at the same moment; daylight-saving
  changes; no-shows; a provider blocking time that already has bookings; refunds on cancel; the
  customer who books without an account and needs to manage it later.
- **Ask the owner:** what is the cancellation rule? Who can override availability?

### 5. Subscription content / media (courses, audio, video, newsletters)
- **Expected:** free preview versus paid access; a library; a player with resume position;
  progress tracking; subscription management; access removed when the subscription ends.
- **Recommended:** downloads or offline where licensing allows; search; playlists or saved items;
  new-content notifications; completion certificates for courses; gifting or team plans.
- **Often forgotten:** media served from storage built for streaming, not the app server; signed
  URLs so paid content cannot be shared by link; what a lapsed subscriber sees on a deep link;
  content ordering and drafts for the publisher; captions and transcripts.
- **Ask the owner:** who uploads content and how often? One price or tiers?

### 6. Community / social
- **Expected:** profiles; posting with media; feed; comments and reactions; follow or join;
  notifications; report and block; moderation tools.
- **Recommended:** direct messages; mentions; search for people and posts; email digest;
  community guidelines surfaced at sign-up.
- **Often forgotten:** the empty feed for a new member; deleting an account and its content;
  blocked-user edge cases in every list; rate limits against spam; who is liable for uploaded
  content; age requirements.
- **Ask the owner:** who moderates on day one? Open sign-up or invite only?

### 7. Internal tool / admin / dashboard
- **Expected:** sign-in restricted to the organization; role-based access; tables with search,
  filter, sort and export; create and edit forms with validation; an audit trail.
- **Recommended:** bulk actions; saved filters; a home screen ordered by what needs action;
  keyboard shortcuts or a command palette; data import.
- **Often forgotten:** what happens when two people edit the same record; soft delete and restore;
  who offboards a departed employee's access; reports that match the numbers people already use.
- **Ask the owner:** which spreadsheet or process does this replace? Who must approve what?

### 8. Client portal (service business and its customers)
- **Expected:** each client sees only their own projects, files, invoices and messages; file
  exchange both ways; status of the work; invoices and payment; notifications to both sides.
- **Recommended:** approval or sign-off steps; a message thread per project; e-signature via a
  provider; an activity timeline; staff view across all clients.
- **Often forgotten:** inviting a client who has never had an account; several contacts at one
  client; revoking access when the engagement ends; large file handling; what the client sees
  before any work exists.
- **Ask the owner:** what do clients email you about most today? That list is the feature list.

### 9. AI tool / assistant
- **Expected:** clear input and a visible working state; results the user can copy, edit, save;
  history; usage limits; retry; an honest failure message.
- **Recommended:** streaming output; examples or templates to start from; feedback on results;
  regenerate with changes; export.
- **Often forgotten:** cost per user and a ceiling; abuse limits; what user content is sent to the
  model provider and how that is disclosed; long jobs that outlive the request; saving partial output.
- **Ask the owner:** what does one use cost you, and what does the user pay?

### 10. Field service / on-demand (jobs, dispatch, delivery)
- **Expected:** job creation; assignment; status steps both sides can see; location; photos or
  proof of completion; notifications at each step; payment or invoicing at the end.
- **Recommended:** route or schedule view; offline capture that syncs later; customer rating;
  recurring jobs.
- **Often forgotten:** poor signal in the field; reassigning a job mid-way; cancellations and
  fees; time tracking disputes; the office view of everything in flight.
- **Ask the owner:** who assigns work, a person or a rule?

### 11. Directory / listings
- **Expected:** searchable, filterable listings; a detail page; contact or outbound link; a way
  to submit or claim a listing; admin approval.
- **Recommended:** map view; categories and tags; featured listings; pages that search engines
  can index; saved listings.
- **Often forgotten:** stale listings and how they expire; duplicate submissions; spam; who can
  edit a claimed listing; structured data for search results.
- **Ask the owner:** where does the first hundred listings come from?

## Industry overlays

Add these on top of the product type. The "sensitivity" line names rule sets that **may** apply;
it is a prompt to get a proper compliance review before build, not a determination, and not legal advice.

| Industry | Users expect | Often forgotten | Sensitivity to raise |
|---|---|---|---|
| Health, wellness, fitness | Progress over time; plans or programs; reminders; coach or provider messaging; photos or measurements | Units and time zones; pausing a plan; consent for photos; export of the user's own data | Health information tied to a person may fall under health-privacy law (HIPAA in the US when a covered provider is involved). Keep such data out of analytics, logs and AI prompts until reviewed |
| Finance, lending, payments | Clear statements; document upload; status of an application; secure messaging; e-signature | Audit trail of every change; identity verification through a provider; retention rules; disclosures shown before commitment | Financial-privacy and lending rules; card data stays with the payment provider (PCI); identity checks via a vendor, never stored raw |
| Education, children | Courses or lessons; progress; assignments; teacher and parent views | Parent consent and visibility; classroom rosters changing each term; accessibility | Children's privacy rules (COPPA in the US for under 13), student-record rules (FERPA in the US), school data agreements |
| Music, audio, creative | High-quality upload and playback; waveform or preview; versions; comments at a timestamp; delivery of finals | Large files and resumable upload; originals never overwritten; rights and credits metadata; download gating until paid | Ownership and licensing of uploaded work; splits and credits |
| Real estate, property | Listings with photos and map; inquiry to an agent; saved searches; scheduling a viewing | Listing status changes; duplicate listings; lead routing; fair-housing wording | Fair-housing rules on listing content and filters |
| Legal, professional services | Secure document exchange; matter or case status; billing by time; e-signature | Conflict checks; strict per-client separation; retention and destruction | Confidentiality and privilege; treat every document as sensitive |
| Food, hospitality | Menu; ordering or reservations; hours and location; order status | Sold-out items; modifiers; tips; allergens; peak-time throttling | Allergen information accuracy; alcohol rules where relevant |
| Nonprofit, community programs | Donations (one-time and recurring); receipts; event sign-up; volunteer sign-up; impact reporting | Recurring donation management by the donor; receipts for tax purposes; offline donations | Donor privacy; receipts that meet local tax requirements; minors in programs |
| Events, ticketing | Event pages; ticket types; checkout; ticket delivery with a code; check-in | Sold-out and waitlist; transfers and refunds; capacity races; scanning with poor signal | Refund terms shown before purchase |
| Retail, e-commerce | Clear price including shipping before payment; delivery estimate; order status; easy returns; customer service contact | Tax by region; shipping rules per country; made-to-order lead times stated; what copy promises (tracking emails, receipts) matching what the code sends | Consumer-protection, distance-selling and sales-tax rules by region |

If the industry is not listed, do not improvise a rule set. Ask the owner what their customers and
their regulator (if any) expect, and have market research look at three comparable products.
