"""Server-rendered views for the local Partner Engine."""
import html
from store import CAPABILITIES,CATEGORIES

def e(v):
    return html.escape(str(v if v is not None else ""), quote=True)

def cash(cents):
    return f"${cents/100:,.2f}"

def hidden(name,value):
    return f'<input type="hidden" name="{e(name)}" value="{e(value)}">'

def form(path,csrf,body,klass=""):
    return f'<form class="{klass}" method="post" action="{e(path)}">{hidden("csrf",csrf)}{body}</form>'

def field(name,label,placeholder="",kind="text",value="",required=True):
    return f'<label>{e(label)}<input name="{e(name)}" type="{e(kind)}" placeholder="{e(placeholder)}" value="{e(value)}" {"required" if required else ""}></label>'

def area(name,label,placeholder="",required=True):
    return f'<label>{e(label)}<textarea name="{e(name)}" placeholder="{e(placeholder)}" {"required" if required else ""}></textarea></label>'

def select(name,label,items):
    return f'<label>{e(label)}<select name="{e(name)}">{"".join(f"<option>{e(v)}</option>" for v in items)}</select></label>'

def check(name,label,value="yes",checked=False):
    return f'<label class="choice"><input type="checkbox" name="{e(name)}" value="{e(value)}" {"checked" if checked else ""}>{e(label)}</label>'

def button(label,kind="primary"):
    return f'<button class="btn {kind}" type="submit">{e(label)}</button>'

def pill(text):
    return f'<span class="pill {e(text.replace(" ","-"))}">{e(text.replace("_"," ").title())}</span>'

def link(href,label,kind="secondary"):
    return f'<a class="btn {kind}" href="{e(href)}">{e(label)}</a>'

def page(title,body,s=None,message=None,error=None,active=""):
    auth=s and s["account_id"]
    if auth:
        admin=s["role"]=="admin"
        menu=f'<a href="/{"admin" if admin else "dashboard"}">{"Admin workspace" if admin else "My workspace"}</a>'
        if not admin and s["partner_status"]=="active":
            menu+='<a href="/campaigns">Campaign marketplace</a>'
        menu+=form("/logout",s["csrf"],button("Sign out","quiet"),"inline")
    else:
        menu='<a href="/apply">Become a partner</a><a href="/login">Sign in</a>'
    alert=(f'<div class="alert success" role="status">{e(message)}</div>' if message else "")+(f'<div class="alert error" role="alert">{e(error)}</div>' if error else "")
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)} · GK3 Partner Engine</title><link rel="stylesheet" href="/static/style.css"></head>
    <body><a class="skip" href="#main">Skip to content</a><header><div class="top"><a href="/" class="brand"><img alt="GK3 Marketing & Intelligence" src="/static/gk3-logo.webp"><span>Partner Engine</span></a><nav>{menu}</nav></div></header><div class="devbar"><div class="wrap"><strong>LOCAL TEST ENVIRONMENT</strong><span>V0.1 · Synthetic data only · No live offers or real payouts</span></div></div>
    <main class="wrap" id="main">{alert}{body}</main><footer><div class="wrap">GK3 · GoldKey Partners <span>Local development build · Not production-ready</span></div></footer></body></html>'''

def hero(label,title,subtitle,actions=""):
    return f'<section class="hero"><p class="kicker">{e(label)}</p><h1>{e(title)}</h1><p>{e(subtitle)}</p>{actions}</section>'

def section(title,content,description=""):
    return f'<section class="panel"><h2>{e(title)}</h2>{f"<p class=muted>{e(description)}</p>" if description else ""}{content}</section>'

def stat(label,value):
    return f'<div class="stat"><span>{e(label)}</span><strong>{e(value)}</strong></div>'

def empty(msg):
    return f'<p class="empty">{e(msg)}</p>'

def table(headers, rows):
    if not rows:return empty("No records yet.")
    return f'<div class="table-scroll"><table><thead><tr>{"".join(f"<th>{e(h)}</th>" for h in headers)}</tr></thead><tbody>{"".join("<tr>"+"".join(f"<td>{v}</td>" for v in row)+"</tr>" for row in rows)}</tbody></table></div>'

def home(s):
    return page("Home",hero("GoldKey Partners","One network. Many ways to create value.","The local prototype connects business development, digital campaigns, technology and partner rewards.",'<div class="actions">'+link("/apply","Apply as a partner","primary")+link("/login","Open workspace")+'</div>')+
    '<div class="three">'+section("Apply & activate","<p>Join using a fictional test account. GK3 reviews every application before campaigns become available.</p>")+section("Find opportunities","<p>Choose approved test campaigns and get a unique shareable referral link.</p>")+section("Track value","<p>Verify qualifying outcomes through an administrator and see the simulated earnings ledger.</p>")+'</div>'+section("Demo access",'<p>Use the seeded test accounts when started with <code>--demo</code>. These credentials are for this local prototype only.</p><div class="two"><div class="credential"><strong>GK3 administrator</strong><code>admin@example.test</code><code>DemoAdmin!2026</code></div><div class="credential"><strong>Founding partner</strong><code>scott@example.test</code><code>DemoPartner!2026</code></div></div>'+link("/login","Sign in to demo")),s)

def login_page(s,error=None):
    body=hero("GoldKey Partners","Welcome back.","Sign in to your local test workspace.")+section("Sign in",form("/login",s["csrf"],field("email","Test email","name@example.test","email")+field("password","Password",kind="password")+button("Sign in"))+f'<p>New to the network? <a class="textlink" href="/apply">Apply as a partner</a>.</p>')
    return page("Sign in",body,s,error=error)

def application(s,error=None,referred=""):
    body=hero("Partner enrollment","Create your GoldKey.","Apply to contribute to the GK3 network in one or more ways.")+section("Application",form("/apply",s["csrf"],
       '<div class="two">'+field("name","Name","Fictional name")+field("email","Test email","name@example.test","email")+field("market","Market","Charleston, SC")+field("password","Password (12+ characters)",kind="password")+'</div>'+
       '<fieldset><legend>How would you like to contribute?</legend><div class="checks">'+"".join(check("capabilities",cap,cap) for cap in CAPABILITIES)+'</div></fieldset>'+
       '<div class="two">'+select("source","How did you hear about GK3?",["Direct","Craigslist","Social media","Partner introduction","Local event","Other"])+field("referred_by","Referring GoldKey slug (optional)","e.g. scott",value=referred,required=False)+'</div>'+check("communications","I would like to receive relevant campaign notifications (preference only; no email is sent in V0.1).")+
       '<p class="muted">An application is not automatic approval or an employment offer. Do not enter real personal or customer data in this local build.</p>'+button("Submit application")))
    return page("Become a partner",body,s,error=error)

def partner_dashboard(c,s,message=None,error=None,base=""):
    p=c.execute("SELECT * FROM partners WHERE id=?",(s["partner_id"],)).fetchone()
    name=p["name"]; status=p["status"]
    if status!="active":
        return page("My workspace",hero("GoldKey Partners",f"Welcome, {name}.","Your application status is shown below.")+section("Application status",pill(status)+'<p>Only approved active partners can select campaigns and generate referral links. Sign in again after GK3 reviews your application.</p>'),s,message,error)
    links=c.execute("""SELECT l.token,c.title,c.business,c.status, (SELECT COUNT(*) FROM interactions i WHERE i.token=l.token) AS clicks, (SELECT COUNT(*) FROM referrals r WHERE r.token=l.token) AS referrals
      FROM links l JOIN campaigns c ON l.campaign_id=c.id WHERE l.partner_id=? ORDER BY l.created_at DESC""",(p["id"],)).fetchall()
    referrals=c.execute("""SELECT r.reference,r.status,r.review_note,c.title FROM referrals r JOIN links l ON r.token=l.token JOIN campaigns c ON r.campaign_id=c.id WHERE l.partner_id=? ORDER BY r.created_at DESC""",(p["id"],)).fetchall()
    ledger=c.execute("""SELECT g.amount_cents,g.created_at,r.reference,c.title FROM reward_ledger g JOIN referrals r ON r.id=g.referral_id JOIN campaigns c ON c.id=g.campaign_id WHERE g.partner_id=? ORDER BY g.created_at DESC""",(p["id"],)).fetchall()
    title=hero("My GoldKey",f"Welcome, {name}.",f"{p['market']} · {p['capabilities']}",'<div class="actions">'+link("/campaigns","Explore campaigns","primary")+(link("/key/"+p["slug"],"View public GoldKey") if p["public_profile"] else "")+'</div>')
    stats='<div class="metrics">'+stat("Selected campaigns",len(links))+stat("Recorded clicks",sum(l["clicks"] for l in links))+stat("Test referrals",len(referrals))+stat("Verified test rewards",cash(sum(l["amount_cents"] for l in ledger)))+'</div>'
    profile=form("/profile",s["csrf"],field("slug","GoldKey page slug",value=p["slug"])+check("public_profile","Publish my approved test profile",checked=bool(p["public_profile"]))+check("communications","Opt in to relevant campaign notifications (stored only)",checked=bool(p["communications"]))+button("Save profile"))
    if p["public_profile"]:profile+=f'<p class="muted">Local page: <code>{e(base+"/key/"+p["slug"])}</code></p>'
    linkrows=[[e(l["title"])+"<br><small>"+e(l["business"])+"</small>",pill(l["status"]),f'<input class="copy" aria-label="Local tracking URL" readonly value="{e(base+"/r/"+l["token"])}">'+link("/r/"+l["token"],"Test link","small"),str(l["clicks"]),str(l["referrals"])] for l in links]
    activity=table(["Campaign","Test reference","Status","Review"],[[e(r["title"]),e(r["reference"]),pill(r["status"]),e(r["review_note"] or "Pending review")] for r in referrals])
    rewards=table(["Campaign","Reference","Simulated credit"],[[e(r["title"]),e(r["reference"]),cash(r["amount_cents"])] for r in ledger])
    return page("My workspace",title+stats+section("My campaign links",table(["Campaign","State","Shareable local link","Clicks","Referrals"],linkrows),"Select a campaign to create a durable local link. Print-ready QR generation is a later milestone.")+section("My GoldKey profile",profile)+section("Referral activity",activity)+section("Earnings ledger · test only",rewards,"No funds move in V0.1. These are simulated credits for verified test outcomes."),s,message,error)

def campaign_market(c,s,base,message=None,error=None):
    rows=c.execute("""SELECT c.*,l.token FROM campaigns c LEFT JOIN links l ON l.campaign_id=c.id AND l.partner_id=? WHERE c.status='active' ORDER BY c.created_at DESC""",(s["partner_id"],)).fetchall()
    cards=[]
    for r in rows:
        footer=(f'<input class="copy" aria-label="Local campaign link" readonly value="{e(base+"/r/"+r["token"])}">'+link("/r/"+r["token"],"Open tracked link","small") if r["token"] else form("/select-campaign",s["csrf"],hidden("campaign_id",r["id"])+button("Get my referral link")))
        cards.append(f'<article class="campaign"><span class="category">{e(r["category"])}</span><h2>{e(r["title"])}</h2><p class="muted">{e(r["business"])} · {e(r["market"])}</p><p>{e(r["summary"])}</p><dl><dt>Qualifying event</dt><dd>{e(r["qualifying_event"])}</dd><dt>Test reward</dt><dd class="money">{cash(r["reward_cents"])}</dd><dt>Terms</dt><dd>{e(r["terms"])}</dd></dl>{footer}</article>')
    return page("Campaign marketplace",hero("Opportunities","Campaign marketplace","Select campaigns that match your capabilities and audience.",link("/dashboard","Back to workspace"))+('<div class="campaign-grid">'+''.join(cards)+'</div>' if cards else empty("No active campaigns.")),s,message,error)

def admin_dashboard(c,s,message=None,error=None):
    p=c.execute("SELECT p.*,a.email,COALESCE(r.slug,'') AS ref_slug FROM partners p JOIN accounts a ON p.account_id=a.id LEFT JOIN partners r ON p.referred_by=r.id ORDER BY p.created_at DESC").fetchall()
    campaigns=c.execute("""SELECT c.*,COALESCE((SELECT SUM(amount_cents) FROM reward_ledger l WHERE l.campaign_id=c.id),0) AS used FROM campaigns c ORDER BY created_at DESC""").fetchall()
    referrals=c.execute("""SELECT r.*,c.title,p.name AS partner_name,c.reward_cents FROM referrals r JOIN links l ON l.token=r.token JOIN partners p ON p.id=l.partner_id JOIN campaigns c ON c.id=r.campaign_id ORDER BY r.created_at DESC""").fetchall()
    stats='<div class="metrics">'+stat("Pending applications",sum(r["status"]=="pending" for r in p))+stat("Active partners",sum(r["status"]=="active" for r in p))+stat("Active campaigns",sum(r["status"]=="active" for r in campaigns))+stat("Pending test referrals",sum(r["status"]=="pending" for r in referrals))+'</div>'
    rows=[]
    for r in p:
        states={"pending":[("active","Approve"),("rejected","Reject")],"active":[("suspended","Suspend")],"suspended":[("active","Reactivate")],"rejected":[]}[r["status"]]
        controls="".join(form("/partner-status",s["csrf"],hidden("partner_id",r["id"])+hidden("status",state)+button(label,"small"),"inline") for state,label in states)
        rows.append([f'<strong>{e(r["name"])}</strong><br><small>{e(r["email"])}</small>',e(r["market"])+"<br><small>"+e(r["capabilities"])+"</small>",e(r["source"])+(f'<br><small>Via {e(r["ref_slug"])}</small>' if r["ref_slug"] else ""),("Opted in" if r["communications"] else "No"),pill(r["status"]),controls])
    cs=[]
    for r in campaigns:
        next_state="paused" if r["status"]=="active" else "active"
        ctl=form("/campaign-status",s["csrf"],hidden("campaign_id",r["id"])+hidden("status",next_state)+button("Pause" if next_state=="paused" else "Publish test campaign","small"),"inline")
        cs.append([e(r["title"])+"<br><small>"+e(r["business"])+"</small>",e(r["category"]),pill(r["status"]),cash(r["reward_cents"]),f'{cash(r["used"])} / {cash(r["budget_cents"])}',ctl])
    new=form("/create-campaign",s["csrf"],'<div class="two">'+field("title","Campaign name","Example campaign")+field("business","Fictional business","Example business")+select("category","Contribution type",CATEGORIES)+field("market","Market","Charleston, SC")+field("reward","Simulated reward in USD","25")+field("budget","Simulated reward budget in USD","250")+'</div>'+area("summary","Public test offer / summary","Fictional offer details")+field("qualifying_event","Required verified test outcome","e.g. fictional completed job")+area("terms","Rules and terms","Simulation only; specify eligible event, limits and attribution conditions")+button("Create draft"))
    rr=[]
    for r in referrals:
        if r["status"]=="pending":
            ctl=form("/review-referral",s["csrf"],hidden("referral_id",r["id"])+field("review_note","Review evidence (fictional)","TEST confirmation")+ '<div class="actions"><button class="btn small" type="submit" name="status" value="verified">Verify & credit</button><button class="btn small secondary" type="submit" name="status" value="rejected">Reject</button></div>')
        else:ctl=e(r["review_note"])
        rr.append([e(r["title"])+"<br><small>"+e(r["partner_name"])+"</small>",e(r["reference"])+"<br><small>"+e(r["note"])+"</small>",pill(r["status"]),cash(r["reward_cents"]),ctl])
    audit=c.execute("SELECT action,subject,created_at FROM audit ORDER BY rowid DESC LIMIT 12").fetchall()
    body=(hero("GK3 administration","Partner operations","Review applications, publish fictional campaigns and verify simulated commercial outcomes.")+stats+
        section("Partner registry",table(["Partner","Market & capabilities","Source","Notifications","Status","Actions"],rows)+link("/export-partners","Export test registry CSV","small"))+section("Campaign management",table(["Campaign","Type","Status","Reward","Used / budget","Actions"],cs))+
        section("Create a test campaign",new)+section("Test referral verification",table(["Campaign / partner","Reference","Status","Test reward","Review"],rr),"Verify only fictional qualifying evidence. A verified outcome creates one simulated ledger entry; no real payment is made.")+
        section("Recent audit activity",table(["Action","Record ID","Timestamp"],[[e(r["action"]),e(r["subject"]),e(r["created_at"])] for r in audit])))
    return page("Admin workspace",body,s,message,error)

def public_profile(c,s,slug):
    p=c.execute("SELECT * FROM partners WHERE slug=? AND public_profile=1 AND status='active'",(slug,)).fetchone()
    if not p:return None
    rows=c.execute("""SELECT l.token,c.* FROM links l JOIN campaigns c ON l.campaign_id=c.id WHERE l.partner_id=? AND c.status='active'""",(p["id"],)).fetchall()
    cards="".join(f'<article class="campaign"><span class="category">{e(r["category"])}</span><h2>{e(r["title"])}</h2><p class="muted">{e(r["business"])}</p><p>{e(r["summary"])}</p>{link("/r/"+r["token"],"View test offer","primary")}</article>' for r in rows)
    return page("My Local GoldKey",hero("My Local GoldKey",p["name"],p["market"],link("/apply?ref="+p["slug"],"Refer a prospective partner"))+section("Selected local test opportunities",'<div class="campaign-grid">'+cards+'</div>' if cards else empty("No selected campaigns yet."),"Illustrative compensated recommendations. No redeemable offers or real rewards."),s)

def public_offer(s,r,error=None,message=None):
    body=hero(r["business"],r["title"],r["summary"])+section("Test campaign",f'<p><strong>Referred by:</strong> {e(r["partner_name"])}</p><p><strong>Qualifying event:</strong> {e(r["qualifying_event"])}</p><p>{e(r["terms"])}</p>'+form("/refer",s["csrf"],hidden("token",r["token"])+field("reference","Fictional inquiry reference","TEST-001")+area("note","Optional test note (no personal information)","Example inquiry",False)+button("Submit test referral")))
    return page("Campaign offer",body,s,message,error)
