PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS accounts (
 id TEXT PRIMARY KEY, email TEXT NOT NULL UNIQUE COLLATE NOCASE, password_hash TEXT NOT NULL,
 role TEXT NOT NULL CHECK(role IN('admin','partner')), created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS partners (
 id TEXT PRIMARY KEY, account_id TEXT NOT NULL UNIQUE REFERENCES accounts(id),
 slug TEXT NOT NULL UNIQUE, name TEXT NOT NULL, market TEXT NOT NULL,
 capabilities TEXT NOT NULL, source TEXT NOT NULL, referred_by TEXT REFERENCES partners(id),
 communications INTEGER NOT NULL CHECK(communications IN(0,1)),
 public_profile INTEGER NOT NULL DEFAULT 0 CHECK(public_profile IN(0,1)),
 status TEXT NOT NULL CHECK(status IN('pending','active','rejected','suspended')), created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions (
 token_hash TEXT PRIMARY KEY, account_id TEXT REFERENCES accounts(id), csrf TEXT NOT NULL,
 expires INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS campaigns (
 id TEXT PRIMARY KEY, title TEXT NOT NULL, business TEXT NOT NULL, category TEXT NOT NULL,
 market TEXT NOT NULL, summary TEXT NOT NULL, qualifying_event TEXT NOT NULL, terms TEXT NOT NULL,
 reward_cents INTEGER NOT NULL CHECK(reward_cents>=0), budget_cents INTEGER NOT NULL CHECK(budget_cents>=reward_cents),
 status TEXT NOT NULL CHECK(status IN('draft','active','paused')), created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS links (
 token TEXT PRIMARY KEY, partner_id TEXT NOT NULL REFERENCES partners(id),
 campaign_id TEXT NOT NULL REFERENCES campaigns(id), created_at TEXT NOT NULL,
 UNIQUE(partner_id,campaign_id)
);
CREATE TABLE IF NOT EXISTS interactions (
 id TEXT PRIMARY KEY, token TEXT NOT NULL REFERENCES links(token), event_type TEXT NOT NULL CHECK(event_type IN('click')),
 created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS referrals (
 id TEXT PRIMARY KEY, token TEXT NOT NULL REFERENCES links(token), campaign_id TEXT NOT NULL REFERENCES campaigns(id),
 reference TEXT NOT NULL COLLATE NOCASE, note TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN('pending','verified','rejected')),
 review_note TEXT, reviewed_by TEXT REFERENCES accounts(id), reviewed_at TEXT, created_at TEXT NOT NULL,
 UNIQUE(campaign_id,reference)
);
CREATE TABLE IF NOT EXISTS reward_ledger (
 id TEXT PRIMARY KEY, partner_id TEXT NOT NULL REFERENCES partners(id), campaign_id TEXT NOT NULL REFERENCES campaigns(id),
 referral_id TEXT NOT NULL UNIQUE REFERENCES referrals(id), amount_cents INTEGER NOT NULL CHECK(amount_cents>=0),
 status TEXT NOT NULL CHECK(status IN('verified_test')), created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit (
 id TEXT PRIMARY KEY, actor TEXT REFERENCES accounts(id), action TEXT NOT NULL,
 subject TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_links_partner ON links(partner_id);
CREATE INDEX IF NOT EXISTS ix_interactions_token ON interactions(token);
CREATE INDEX IF NOT EXISTS ix_referrals_token ON referrals(token);
CREATE INDEX IF NOT EXISTS ix_ledger_partner ON reward_ledger(partner_id);
