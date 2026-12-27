# GK3 Partner Engine — execution milestones

**Development baseline:** R1 strategic roadmap (December 27, 2026) and archived GK3 B0 (December 21, 2026). V0.1 implements the first local prototype. It is neither a production system nor a commercial launch.

## Day 1: Build the bones (completed in V0.1)
- [x] Preserve existing website and brand; additive module rather than replacement.
- [x] Partner registry, capability model, application statuses, referrer provenance and contact preference.
- [x] Local account login/logout, approval gate, partner/admin role separation.
- [x] Optional public My Local GoldKey profile with a changeable slug.
- [x] Campaign draft/publish/pause, simulated reward and budget.
- [x] Stable partner/campaign referral link, click tracking and fictional inquiry submission.
- [x] Administrator verification/rejection; one simulated ledger credit for an eligible test outcome, budget cap.
- [x] Persistent local database, CSV registry export, audit history.
- [x] End-to-end HTTP and domain workflow tests.

**Acceptance gate:** run the test suite, then personally follow the seeded demo path in the README. This exercise demonstrates real local request persistence and attribution, not real job verification or income.

## Day 2: User acceptance and workflow refinement (next)
1. Install the module in the current GK3 repository on a development branch. Confirm existing public pages remain unchanged.
2. Run the local demo on your Mac; review desktop and mobile browser layout. Browser-rendering QA was not completed in the execution environment because the Chromium executable was unavailable. Test widths and keyboard navigation on your actual browser.
3. Run four different scenarios using fictional data: partner recruiting a prospective partner, contractor subscription referral, restaurant coupon claim and a funded Spotlight. Document what counts as the qualifying evidence in each case.
4. Choose the real partner application fields, disclosure text, status labels, required profile permissions, contact preferences and admin review workflow. Keep real applications in the existing approved intake/registry, not this test database.
5. Confirm that the current Tally form owner can export fields, and that a private restricted spreadsheet can hold approved real applicant records for future migration. Fix duplicate applications and build an import plan before hosting an operational portal.
6. Define what should make the next phase worth paying to operate: a real approved campaign, consenting partners, a repeatable attribution/verification process and a credible commercial funding source.

## Milestone 2: Make authentication production-capable
- Keep immutable partner IDs separate from email, public slug and authentication provider identity.
- Use managed Auth (candidate: Supabase Auth) with verified email, invitation/claim flow, MFA for administrators, account lifecycle/reset, abuse protection and audited role management.
- Validate current provider APIs, pricing and commercial terms at implementation time. Configure production/staging environments separately and re-verify actual repo/deployment ownership.
- Migrate local schema to Postgres via versioned SQL migrations rather than copying a SQLite file into a public repo. Replace SQLite-specific SQL and transaction primitives; preserve unique constraints and immutable reward IDs. Map authorized real records from the restricted intake registry, not fictional seed data.
- Enforce row-level policies and server-side transaction procedures with tests across every actor/record/action combination. Never ship a service-role key in the browser.
- Move current server-rendered logic into hosting-compatible routes/functions (candidate: Vercel or approved alternative). The public GK3 site can remain on the existing host. Verify the selected production URL strategy; do not put a Python HTTPServer on the public Internet.
- Add authenticated notification/email ownership verification, consent-aware sending, rate bounds, private logs, backup/recovery, retention and export/delete procedures.
- Review production security, account access, documentation, app monitoring and restore/rollback. Run all synthetic tests plus security and operating acceptance gates before inviting actual users.

## Milestone 3: Make digital distribution operational
- Replace fictional test offers with reviewed merchant/vendor agreements, factual content, real authorized business photos, offer rules and expiration.
- Add campaign eligibility, dates/budget versions, content/assets and actual source links. Use an opaque token and stable route; generate real QR codes only after the publicly hosted origin is stable.
- Introduce notification adapters (e.g., Resend transactional email; marketing communications need appropriate permissions and separate treatment). Notifications should not send by default in development.
- Support business/partner introductions and offer submissions without allowing a submitted record to publish itself.
- Add attributed leads, actual consent capture and verified redemption/inquiry states. Design a trusted merchant verification/reconciliation process and protect against duplicate claims and attribution disputes. A click or self-reported inquiry does not equal a verified sale.
- Connect RepeatACE only after authorized terms, referral API/report availability and verification are confirmed; initially use approved manual vendor reconciliation.

## Milestone 4: Commerce ledger and settlement
- Separate consumer savings, vendor/GK3 fee, reward rules, amounts collected, payout eligibility, and accounting references.
- Create versioned reward schedules with immutable ledger entries, authorization, refunds/reversals and approved payout timing. Enforce duplicate and budget constraints transactionally at production scale.
- Start with manual documented settlements of collected eligible fees. Integrate payment/reward providers only if necessary and after approval. The prototype's `verified_test` entries must never be treated as actual payable balances.
- Evaluate integrity, privacy, secure operations and qualified legal/commercial review before reward advertising or regulated categories.

## Milestone 5: Physical and market growth
- Model node/site, host agreement, sponsor costs, placement inventory, channel attribution and written revenue arrangements.
- Add approved Counter, Reach and Engage routes one at a time. Keep CRM processing and access separate from public offers; obtain appropriate consent and merchant permission.
- Appoint city/regional management only when live operating scope justifies it.
- Scale only after partner activation, commercial conversions, collected revenue and cost coverage are supported by real results.

## Design constraints carried forward
| Prototype implementation | Production direction |
|---|---|
| Local SQLite + schema | Managed Postgres with migrations, backups and access isolation |
| Email/password demo auth | Verified managed Auth, explicit approvals, MFA for administrators |
| HTTP form endpoints / store logic | Authenticated API/function routes with server-side domain logic |
| Local token link | Stable publicly hosted resolver, link and QR integration |
| Fictional inquiry reference | Consented real event, merchant/vendor evidence, conflict handling |
| Fixed simulated test credit | Versioned reward rule, verified transaction, auditable payable/paid/reversed ledger |
| Stored notification preference | Consent-aware email adapter and unsubscribe/suppression |
| Local CSV export | Authorized exports/import, retention and migration tools |

The current module is not designed to be a drop-in Supabase runtime. It establishes the domain concepts and workflows; production adapters and migrations require deliberate engineering and verification. Use Git version control with no secrets or data in the repository. Avoid paid hosting and public deployment before commercial need justifies it.
