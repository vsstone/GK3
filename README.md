# GK3 V6 — Marketing & Intelligence

This static release has five real pages, shared styling and scripts, and local image assets. No dependency installation or build step is required.

## GitHub Pages deployment

1. Back up your current repository or create a branch in `vsstone/GK3`.
2. Extract this ZIP. Upload the **contents** of the extracted folder to the repository's GitHub Pages publishing root, replacing the old `index.html`. Keep all folders in their original structure.
3. **Preserve your existing `CNAME` file** and GitHub Pages settings; this ZIP deliberately does not include a CNAME or modify DNS.
4. Commit and verify the five routes on your own custom domain: `/`, `/local/`, `/intelligence/`, `/labs/`, `/partners/`.

To test offline, run `python3 -m http.server 8000` from the extracted directory, and open `http://localhost:8000/` in your browser. (The separately provided one-file preview opens directly without a local server.)

## Stage and functionality

- GK3 Local: Reach, Counter, Engage, Market Domination, sponsor/host interest, and illustrative local rewards. No live coupon redemption or active merchant listings are represented.
- GK3 Intelligence: sample report explicitly labeled illustrative.
- GK3 Labs: filterable agent concepts and detail dialogs, not live agents or subscriptions.
- GK3 Partners: roles and proposed rule-of-thirds framework; sign-in is disabled. No authentication, partner accounting or payouts exist yet.
- Existing inquiry CTA: `https://tally.so/r/m6glkk`. Confirm the form is current and can receive each type of inquiry before deploying. All inquiry links use the same existing form; no submissions were sent during QA.
- The existing approved brand artwork and previous concept campaign photographs are reused. Obtain/confirm permission to publish any third-party sponsor names or other marks visible in the concept imagery, or replace them with brand-neutral concepts before going live. These images are not evidence of active partnerships and were labeled accordingly.

Future work: permission-based merchant/reward directory, customer enrollment and offers, secure partner authentication, product catalog trials/subscriptions, attribution and reporting, and written economics for each partner. Keep secrets server-side; do not put them on GitHub Pages.
