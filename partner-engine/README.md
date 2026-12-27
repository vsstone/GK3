# GK3 Partner Engine V0.1 — local development module

**December 27, 2026 · Zero-subscription working prototype**

This is an additive module for the existing GK3 website repository. It implements the core Partner Engine workflow with real local SQLite persistence and server-enforced account/role checks. It uses the existing GK3 logo and navy/gold identity. No third-party Python dependencies, cloud services, API keys, npm, paid database or paid hosting are required.

## Quick start (Mac, Windows or Linux)

1. Extract the ZIP. Copy the complete `partner-engine/` directory into the root of the GK3 repository, alongside its existing `local/`, `partners/` and `labs/` directories. Do not replace existing files.
2. In Terminal, from the GK3 repository root, run:

   ```sh
   python3 partner-engine/app.py --demo
   ```

   On Windows, use `py -3 partner-engine/app.py --demo` if needed. Python **3.9 or newer** is required. The module uses only the standard library.
3. Open **http://127.0.0.1:8787** in your own browser.
4. To stop the app, press Ctrl+C in Terminal. The local database is retained for your next session.

For easier startup you can run `./partner-engine/run-demo.command` on a Mac/Linux terminal. If you prefer a fresh, separately stored test database and/or a different port, use:

```sh
python3 partner-engine/app.py --demo --db ~/.gk3-partner-engine/another-demo.sqlite3 --port 8788
```

The default data file is `~/.gk3-partner-engine/v01-demo.sqlite3`, outside the Git repo. The app seeds example records only when that specific database has no accounts. Never add local database files or real contact records to Git.

## Demo credentials

These are deliberately fictional, published **test-only** credentials. Do not reuse them on any hosted or production system.

| Role | Email | Password |
|---|---|---|
| GK3 administrator | admin@example.test | DemoAdmin!2026 |
| Founding GoldKey Partner (Scott demo) | scott@example.test | DemoPartner!2026 |

## Test the complete business workflow

1. Sign in as the demo partner. Inspect your workspace, choose a fictional campaign in the marketplace and select **Get my referral link**.
2. Copy/open the unique local tracking link. It records a click and opens the test offer.
3. Submit a fictional inquiry using a reference such as `TEST-DEMO-001` (unique per campaign). Do not enter real customer data.
4. Sign out and sign in with the separate admin account. In referral verification, enter fictional evidence and choose **Verify & credit**.
5. Return to the partner account. Your test referral is now verified and its simulated reward appears in the earnings ledger. These amounts are not payable cash.
6. Publish the demo partner's public test profile using the workspace settings. Its local URL will look like `http://127.0.0.1:8787/key/scott`; chosen active campaigns populate it. Public contact details are not exposed.
7. Separately apply as a new fictional partner, see pending status, sign out, approve that user as admin, then sign in as the new partner and generate a campaign link.
8. As admin, create a draft campaign with a simulated fixed reward, total budget, qualifying outcome and terms; publish/pause it. Review pending referrals, export the test partner registry and inspect audit history.

The tracking links are local URLs; they are not accessible to the public or suitable for real social media distribution. QR generation is deferred until a public origin is chosen.

## What works vs. what is not connected

**Works locally:** application with password; pending review; administrator approval/rejection/suspension; sign-in/out; multiple capabilities; source/referred-by record; opt-in preference; unique partner ID; optional public profile; admin campaign draft/publish/pause; idempotent partner/campaign tracking link; click recording; fictional inquiry submission; case-insensitive duplicate reference prevention per campaign; admin verification/rejection; simulated credit with budget enforcement; private ledger and export; local database persistence; audit log.

**Intentionally deferred:** email verification and invitations, email sends/marketing, real consumer or contractor enquiries, file/media uploads, QR code rendering, single-use coupon redemption, external RepeatACE integration, real payment/fee collection, real payouts, ledger reversals, campaign expiration/market eligibility enforcement, fully fledged business records, delegated market managers, self-service merchants, remote hosting and production security hardening. Campaign terms and reward budgets in the prototype are test settings only. A test referral reference and admin note are not proof of a commercial transaction.

**Important:** V0.1 binds to loopback (127.0.0.1) only, uses synthetic records only, and is not hardened for Internet traffic. It has PBKDF2 password hashing, random hashed session tokens, role checks, CSRF validation, HTML escaping, parameterized SQL, origin checks, private-by-default profiles and restricted exports. These are useful prototype controls, not production security certification. No rate limiting/MFA, email ownership verification, HTTPS, monitoring, production backups, fraud review or egress/abuse controls have been implemented. Do not deploy this server on the public Internet or process real personal data, even on localhost.

## Working with the existing GK3 repository

This overlay adds a single `partner-engine/` directory. It does not alter existing GK3 pages or the live site. Source comparison used the December 21 repository snapshot (B0); confirm the latest repository/branch before merging. A Python backend does not run on GitHub Pages. Keep this module as development source; do not activate the existing public partner sign-in until the production application and auth are ready.

Suggested branch workflow (after reviewing the files and testing locally):

```sh
git switch -c feature/partner-engine-v01
# Copy the complete partner-engine/ folder into the root of the repo.
git add partner-engine/
git diff --cached --stat
git status
# After review, commit locally:
git commit -m "Add local GK3 Partner Engine V0.1 prototype"
```

Before committing, ensure no .sqlite3, .env, customer records, external credentials, or cache files are present. The supplied ZIP contains none. For a GitHub repository that publishes all files from its root, remember that source under this folder may also be exposed as static files. Prefer a development branch initially and later move internal app code into an appropriate separate non-Pages service or configure a deliberate public build root. There is no public-facing navigation link to this local demo.

## Run automated tests

```sh
cd partner-engine
python3 -m unittest discover -s tests -v
```

Tests use temporary SQLite databases, real HTTP requests and isolated cookie sessions. They do not touch your default demo database or the live website.

## Files

- `app.py`: localhost HTTP routing, form validation, sessions/access control and public/private endpoints.
- `store.py`: identifiers, input validation, password/session hashing, persistence, campaign/referral domain logic and simulated rewards.
- `schema.sql`: local SQLite relational schema.
- `views.py`, `static/`: server-rendered interface, styling and existing GK3 logo.
- `tests/test_engine.py`: workflow, access, attribution, validation, persistence tests.
- `MILESTONES.md`: what has been implemented and how to build forward.
- `run-demo.command`: Terminal convenience launcher.
