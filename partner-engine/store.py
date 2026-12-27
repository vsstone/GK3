"""V0.1 local persistence and domain logic. No external services."""
import hashlib
import hmac
import secrets
import sqlite3
import time
import uuid
import re
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")
CAPABILITIES = ("Business development", "Digital distribution", "Local commerce", "Media creation", "Technology / development", "Physical nodes / sponsors", "Talent / bounties")
CATEGORIES = ("Software referral", "Spotlight campaign", "Local offer", "Sponsorship", "Media / service", "Technology / bounty")
class Validation(Exception):
    pass

def uid():
    return str(uuid.uuid4())

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()

def hash_password(password):
    salt = secrets.token_hex(16)
    result = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 310_000).hex()
    return salt + ":" + result

def check_password(password, stored):
    try:
        salt, expected = stored.split(":")
        v = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 310_000).hex()
        return hmac.compare_digest(v, expected)
    except (ValueError, AttributeError):
        return False

def connect(path):
    con = sqlite3.connect(str(path), timeout=10)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    return con

def init(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with connect(path) as c:
        c.executescript(SCHEMA.read_text())
    try:
        path.chmod(0o600)
    except OSError:
        pass

def req(data, key, length=120):
    value = data.get(key, "").strip()
    if not value or len(value)>length:
        raise Validation(f"{key.replace('_',' ').capitalize()} is required (maximum {length} characters).")
    return value

def optional(data,key,length=500):
    value = data.get(key,"").strip()
    if len(value)>length:
        raise Validation(f"{key.replace('_',' ').capitalize()} is too long.")
    return value

def dollars(value):
    try:
        d=Decimal(value)
        if not d.is_finite() or d<0 or d>100000 or d!=d.quantize(Decimal("0.01")):
            raise ValueError
        return int(d*100)
    except (InvalidOperation, ValueError):
        raise Validation("Use a dollar amount between 0 and 100,000 with at most two decimals.")

def email_address(value):
    email = value.strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or len(email)>254:
        raise Validation("Enter a valid test email address.")
    return email

def audit(c, actor, action, subject):
    c.execute("INSERT INTO audit VALUES (?,?,?,?,?)",(uid(),actor,action,subject,now()))

def session(c, account_id=None):
    token=secrets.token_urlsafe(32); csrf=secrets.token_urlsafe(32)
    c.execute("DELETE FROM sessions WHERE expires<=?",(int(time.time()),))
    c.execute("INSERT INTO sessions VALUES (?,?,?,?)",(digest(token),account_id,csrf,int(time.time())+8*3600))
    return token,csrf

def session_info(c, token):
    if not token: return None
    return c.execute("""SELECT s.*,a.role,a.email,p.id AS partner_id,p.name,p.slug,p.status AS partner_status
     FROM sessions s LEFT JOIN accounts a ON s.account_id=a.id LEFT JOIN partners p ON p.account_id=a.id
     WHERE token_hash=? AND expires>?""",(digest(token),int(time.time()))).fetchone()

def create_account(c, email, password, role):
    if role not in ("admin","partner"): raise Validation("Invalid role.")
    email=email_address(email)
    if len(password)<12 or len(password)>128: raise Validation("Password must be 12–128 characters.")
    aid=uid()
    try:
        c.execute("INSERT INTO accounts VALUES (?,?,?,?,?)",(aid,email,hash_password(password),role,now()))
    except sqlite3.IntegrityError:
        raise Validation("That email is already registered.")
    return aid

def apply(c,data):
    name=req(data,"name",80); market=req(data,"market",100); email=email_address(req(data,"email",254))
    password=req(data,"password",128)
    selected=data.get("capabilities",[])
    if isinstance(selected,str): selected=[selected]
    if not selected or not set(selected)<=set(CAPABILITIES): raise Validation("Choose one or more valid capabilities.")
    source=req(data,"source",80)
    parent=None
    if data.get("referred_by"):
        row=c.execute("SELECT id FROM partners WHERE slug=? AND status='active'",(data["referred_by"].strip().lower(),)).fetchone()
        if not row: raise Validation("Referring GoldKey slug not found; remove it or check the spelling.")
        parent=row["id"]
    aid=create_account(c,email,password,"partner")
    slug=re.sub(r"[^a-z0-9]+","-",name.lower()).strip("-")[:40] or "partner"
    slug += "-" + secrets.token_hex(3)
    pid=uid()
    c.execute("INSERT INTO partners VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
              (pid,aid,slug,name,market,", ".join(sorted(set(selected))),source,parent,int(data.get("communications")=="yes"),0,"pending",now()))
    audit(c,aid,"application.submitted",pid)
    return pid

def login(c,email,password):
    a=c.execute("SELECT * FROM accounts WHERE email=?",(email.strip().lower(),)).fetchone()
    if not a or not check_password(password,a["password_hash"]):
        raise Validation("Incorrect email or password.")
    return a["id"]

def partner_status(c,actor,pid,action):
    p=c.execute("SELECT * FROM partners WHERE id=?",(pid,)).fetchone()
    allowed={"pending":{"active","rejected"},"active":{"suspended"},"suspended":{"active"},"rejected":set()}
    if not p or action not in allowed[p["status"]]:
        raise Validation("That partner status change is not allowed.")
    c.execute("UPDATE partners SET status=? WHERE id=?",(action,pid))
    audit(c,actor,"partner."+action,pid)

def save_profile(c,pid,data):
    p=c.execute("SELECT * FROM partners WHERE id=? AND status='active'",(pid,)).fetchone()
    if not p: raise Validation("An active partner is required.")
    slug=req(data,"slug",48).lower()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",slug): raise Validation("Use lowercase letters, digits and single hyphens.")
    collision=c.execute("SELECT id FROM partners WHERE slug=? AND id<>?",(slug,pid)).fetchone()
    if collision: raise Validation("That GoldKey URL is already taken.")
    c.execute("UPDATE partners SET slug=?,public_profile=?,communications=? WHERE id=?",
              (slug,int(data.get("public_profile")=="yes"),int(data.get("communications")=="yes"),pid))
    audit(c,p["account_id"],"partner.profile_updated",pid)

def new_campaign(c,actor,data):
    cid=uid(); category=req(data,"category")
    if category not in CATEGORIES: raise Validation("Unknown campaign category.")
    reward=dollars(req(data,"reward")); budget=dollars(req(data,"budget"))
    if budget<reward: raise Validation("Budget must cover at least one reward.")
    c.execute("INSERT INTO campaigns VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
              (cid,req(data,"title",100),req(data,"business",100),category,req(data,"market",100),req(data,"summary",500),req(data,"qualifying_event",200),req(data,"terms",1500),reward,budget,"draft",now()))
    audit(c,actor,"campaign.created",cid)
    return cid

def set_campaign(c,actor,cid,state):
    row=c.execute("SELECT status FROM campaigns WHERE id=?",(cid,)).fetchone()
    if not row or (row["status"],state) not in (("draft","active"),("active","paused"),("paused","active")):
        raise Validation("Invalid campaign transition.")
    c.execute("UPDATE campaigns SET status=? WHERE id=?",(state,cid))
    audit(c,actor,"campaign."+state,cid)

def choose_campaign(c,pid,cid):
    p=c.execute("SELECT * FROM partners WHERE id=? AND status='active'",(pid,)).fetchone()
    campaign=c.execute("SELECT * FROM campaigns WHERE id=? AND status='active'",(cid,)).fetchone()
    if not p or not campaign: raise Validation("Campaign or partner is not active.")
    row=c.execute("SELECT token FROM links WHERE partner_id=? AND campaign_id=?",(pid,cid)).fetchone()
    if row:return row["token"]
    token=secrets.token_urlsafe(12)
    c.execute("INSERT INTO links VALUES (?,?,?,?)",(token,pid,cid,now()))
    audit(c,p["account_id"],"link.created",token)
    return token

def link_record(c,token):
    return c.execute("""SELECT l.*, p.name AS partner_name,p.slug,c.title,c.business,c.summary,c.qualifying_event,c.terms,c.reward_cents,c.market
      FROM links l JOIN partners p ON l.partner_id=p.id JOIN campaigns c ON l.campaign_id=c.id
      WHERE l.token=? AND p.status='active' AND c.status='active'""",(token,)).fetchone()

def click(c,token):
    if not link_record(c,token): raise Validation("This link is unavailable.")
    c.execute("INSERT INTO interactions VALUES (?,?,?,?)",(uid(),token,"click",now()))

def submit_referral(c,token,data):
    row=link_record(c,token)
    if not row:raise Validation("This campaign is no longer active.")
    ref=req(data,"reference",100)
    if not re.fullmatch(r"TEST-[a-zA-Z0-9_-]{1,90}",ref):
        raise Validation("Use a fictional reference beginning with TEST-; do not enter personal information.")
    rid=uid()
    try:
        c.execute("INSERT INTO referrals VALUES (?,?,?,?,?,?,?,?,?,?)",
                  (rid,token,row["campaign_id"],ref,optional(data,"note",250),"pending",None,None,None,now()))
    except sqlite3.IntegrityError:
        raise Validation("This reference has already been submitted for this campaign.")
    return rid

def review(c,actor,rid,state,note):
    if state not in ("verified","rejected"):raise Validation("Invalid review state.")
    if not note or len(note)>240:raise Validation("Add a brief verification/rejection note (maximum 240 characters).")
    # Explicit immediate transaction serializes reward cap and duplicate checks.
    c.execute("BEGIN IMMEDIATE")
    row=c.execute("""SELECT r.*,l.partner_id,p.status AS partner_status,c.reward_cents,c.budget_cents
     FROM referrals r JOIN links l ON r.token=l.token JOIN partners p ON l.partner_id=p.id JOIN campaigns c ON r.campaign_id=c.id WHERE r.id=?""",(rid,)).fetchone()
    if not row or row["status"]!="pending":raise Validation("Referral has already been reviewed or does not exist.")
    if state=="verified":
        if row["partner_status"]!="active":raise Validation("Only active partners may receive a test reward.")
        total=c.execute("SELECT COALESCE(SUM(amount_cents),0) FROM reward_ledger WHERE campaign_id=?",(row["campaign_id"],)).fetchone()[0]
        if total+row["reward_cents"]>row["budget_cents"]:raise Validation("The test campaign reward budget is exhausted.")
        c.execute("INSERT INTO reward_ledger VALUES (?,?,?,?,?,?,?)",(uid(),row["partner_id"],row["campaign_id"],rid,row["reward_cents"],"verified_test",now()))
    c.execute("UPDATE referrals SET status=?,review_note=?,reviewed_by=?,reviewed_at=? WHERE id=?",(state,note,actor,now(),rid))
    audit(c,actor,"referral."+state,rid)

def seed(c):
    """Only in an explicitly requested demo database."""
    if c.execute("SELECT 1 FROM accounts LIMIT 1").fetchone():return
    admin=create_account(c,"admin@example.test","DemoAdmin!2026","admin")
    pid=apply(c,{"name":"Scott Stoneburner (demo)","email":"scott@example.test","password":"DemoPartner!2026","market":"Charleston, SC","capabilities":["Business development","Digital distribution","Media creation"],"source":"Demo seed","communications":"yes"})
    partner_status(c,admin,pid,"active")
    save_profile(c,pid,{"slug":"scott","public_profile":"yes","communications":"yes"})
    for title,business,category,summary,goal,reward,budget in [
        ("Contractor software introduction","Example software partner","Software referral","Introduce a fictional contractor interested in customer growth technology.","Example: a confirmed eligible paid subscription", "25","250"),
        ("Home service Spotlight","Example HVAC business","Spotlight campaign","Share a fictional seasonal tune-up offer with your local audience.","Example: a verified qualifying completed service", "50","500"),
        ("Neighborhood dining offer","Example neighborhood restaurant","Local offer","Share a fictional dining offer with your community.","Example: a merchant-confirmed qualifying coupon redemption", "5","50")]:
        cid=new_campaign(c,admin,{"title":title,"business":business,"category":category,"market":"Charleston, SC","summary":summary,"qualifying_event":goal,"terms":"SIMULATION ONLY. No real offer, subscription, reward or payment. Test references only.","reward":reward,"budget":budget})
        set_campaign(c,admin,cid,"active")
