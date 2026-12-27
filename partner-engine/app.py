#!/usr/bin/env python3
"""GK3 Partner Engine V0.1: loopback-only, zero-dependency development app."""
import argparse
import csv
import io
import hmac
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import sqlite3
from urllib.parse import urlparse, parse_qs, quote
import store
import views

ROOT=Path(__file__).resolve().parent
COOKIE="gk3_dev_session"

class Handler(BaseHTTPRequestHandler):
    server_version="GK3Dev/0.1"
    def log_message(self,*args):
        pass # Do not log personal fields or referral tokens.

    def send(self,body,status=200,ctype="text/html; charset=utf-8",extra=None):
        if isinstance(body,str): body=body.encode()
        self.send_response(status)
        self.send_header("Content-Type",ctype)
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Content-Security-Policy","default-src 'none'; style-src 'self'; img-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")
        if self.set_cookie:
            self.send_header("Set-Cookie",f"{COOKIE}={self.set_cookie}; Path=/; HttpOnly; SameSite=Strict; Max-Age=28800")
        if extra:
            for k,v in extra.items():self.send_header(k,v)
        self.end_headers()
        self.wfile.write(body)

    def redirect(self,path):
        self.send("",303,extra={"Location":path})

    def start(self):
        self.set_cookie=None
        self.current=None
        host=self.headers.get("Host","")
        if host not in (f"127.0.0.1:{self.server.server_port}",f"localhost:{self.server.server_port}"):
            self.send("Localhost only.",403,"text/plain")
            return False
        self.base="http://"+host
        self.url=urlparse(self.path)
        if self.url.scheme or self.url.netloc:
            self.send("Invalid request.",400,"text/plain")
            return False
        self.query=parse_qs(self.url.query)
        return True

    def get_session(self,c,create):
        cookies=SimpleCookie()
        try:cookies.load(self.headers.get("Cookie",""))
        except Exception:pass
        value=cookies.get(COOKIE)
        token=value.value if value else ""
        s=store.session_info(c,token)
        if s is None and create:
            token,_=store.session(c)
            self.set_cookie=token
            s=store.session_info(c,token)
        self.raw_token=token
        self.current=s
        return s

    def require(self,role=None,active=False):
        s=self.current
        if not s or not s["account_id"]:
            self.redirect("/login")
            return False
        if (role and s["role"]!=role) or (active and s["partner_status"]!="active"):
            self.send(views.page("Access denied",views.section("Access denied","<p>Your account does not have access to this action.</p>"),s),403)
            return False
        return True

    def flash(self):
        key=self.query.get("notice",[""])[0]
        return {"applied":"Your test application has been submitted for review.",
                "saved":"Profile saved.","selected":"Your campaign link is ready.",
                "reviewed":"Review recorded.","published":"Campaign status updated.",
                "created":"Test campaign draft created.","status":"Partner status updated.",
                "submitted":"Test inquiry submitted. Awaiting GK3 verification."}.get(key)

    def error(self,c,message,status=400):
        s=self.current;path=self.url.path
        if path=="/login":self.send(views.login_page(s,message),status)
        elif path=="/apply":self.send(views.application(s,message),status)
        elif path=="/refer":
            row=store.link_record(c,getattr(self,"data",{}).get("token",""))
            if row:self.send(views.public_offer(s,row,error=message),status)
            else:self.send(views.page("Error",views.section("Unable to submit","<p>"+views.e(message)+"</p>"),s),status)
        elif s and s["role"]=="admin":
            self.send(views.admin_dashboard(c,s,error=message),status)
        elif s and s["role"]=="partner":
            self.send(views.partner_dashboard(c,s,error=message,base=self.base),status)
        else:self.send(views.page("Error",views.section("Unable to complete request","<p>"+views.e(message)+"</p>"),s),status)

    def do_GET(self):
        if not self.start():return
        path=self.url.path
        static={"/static/style.css":("style.css","text/css; charset=utf-8"),"/static/gk3-logo.webp":("gk3-logo.webp","image/webp")}
        if path in static:
            file,ctype=static[path]
            self.send((ROOT/"static"/file).read_bytes(),ctype=ctype)
            return
        c=store.connect(self.server.db)
        try:
            with c:
                s=self.get_session(c,True)
                if path=="/":
                    self.send(views.home(s))
                elif path=="/login":
                    if s["account_id"]:self.redirect("/admin" if s["role"]=="admin" else "/dashboard")
                    else:self.send(views.login_page(s))
                elif path=="/apply":
                    if s["account_id"]:self.redirect("/admin" if s["role"]=="admin" else "/dashboard")
                    else:self.send(views.application(s,referred=self.query.get("ref",[""])[0]))
                elif path=="/dashboard":
                    if self.require("partner"):self.send(views.partner_dashboard(c,s,self.flash(),base=self.base))
                elif path=="/campaigns":
                    if self.require("partner",True):self.send(views.campaign_market(c,s,self.base,self.flash()))
                elif path=="/admin":
                    if self.require("admin"):self.send(views.admin_dashboard(c,s,self.flash()))
                elif path=="/export-partners":
                    if not self.require("admin"):return
                    out=io.StringIO()
                    w=csv.writer(out)
                    w.writerow(["partner_id","name","test_email","market","capabilities","source","status","notifications","slug","created_at"])
                    def safe(v):
                        v=str(v)
                        return "'"+v if v and v.lstrip()[:1] in ("=","+","-","@") else v
                    for row in c.execute("SELECT p.id,p.name,a.email,p.market,p.capabilities,p.source,p.status,p.communications,p.slug,p.created_at FROM partners p JOIN accounts a ON a.id=p.account_id ORDER BY p.created_at"):
                        w.writerow([safe(v) for v in row])
                    self.send(out.getvalue(),ctype="text/csv; charset=utf-8",extra={"Content-Disposition":'attachment; filename="gk3-test-partners.csv"'})
                elif path.startswith("/key/"):
                    body=views.public_profile(c,s,path.removeprefix("/key/"))
                    if body:self.send(body)
                    else:self.notfound(s)
                elif path.startswith("/r/"):
                    token=path.removeprefix("/r/")
                    if not store.link_record(c,token):self.notfound(s)
                    else:
                        store.click(c,token)
                        self.redirect("/offer/"+quote(token,safe=""))
                elif path.startswith("/offer/"):
                    row=store.link_record(c,path.removeprefix("/offer/"))
                    if row:self.send(views.public_offer(s,row,message=self.flash()))
                    else:self.notfound(s)
                else:self.notfound(s)
        finally:c.close()

    def notfound(self,s):
        self.send(views.page("Not found",views.section("Page or campaign unavailable","<p>This link does not exist or is no longer active.</p>"+views.link("/","Return home")),s),404)

    def do_POST(self):
        if not self.start():return
        origin=self.headers.get("Origin")
        if origin and origin!=self.base:
            self.send("Cross-origin request refused.",403,"text/plain")
            return
        if self.headers.get_content_type()!="application/x-www-form-urlencoded":
            self.send("Unsupported request.",415,"text/plain")
            return
        try:
            size=int(self.headers.get("Content-Length","0"))
            if size<1 or size>32768:raise ValueError
            fields=parse_qs(self.rfile.read(size).decode("utf-8"),keep_blank_values=True,max_num_fields=80)
            self.data={k:(v if k=="capabilities" else v[0]) for k,v in fields.items()}
        except (ValueError,UnicodeError):
            self.send("Invalid request.",400,"text/plain")
            return
        d=self.data
        c=store.connect(self.server.db)
        try:
            s=self.get_session(c,False)
            if not s or not hmac.compare_digest(s["csrf"],d.get("csrf","")):
                self.send("Invalid or expired form. Reload the page and try again.",403,"text/plain")
                return
            path=self.url.path
            try:
                with c:
                    if path in ("/apply","/login"):
                        if s["account_id"]:
                            self.send("Sign out before switching accounts.",403,"text/plain")
                            return
                        if path=="/apply":
                            pid=store.apply(c,d)
                            aid=c.execute("SELECT account_id FROM partners WHERE id=?",(pid,)).fetchone()[0]
                        else:aid=store.login(c,d.get("email",""),d.get("password",""))
                        role=c.execute("SELECT role FROM accounts WHERE id=?",(aid,)).fetchone()[0]
                        c.execute("DELETE FROM sessions WHERE token_hash=?",(store.digest(self.raw_token),))
                        token,_=store.session(c,aid)
                        self.set_cookie=token
                        c.commit()
                        self.redirect("/admin" if role=="admin" else "/dashboard"+("?notice=applied" if path=="/apply" else ""))
                    elif path=="/logout":
                        c.execute("DELETE FROM sessions WHERE token_hash=?",(store.digest(self.raw_token),))
                        self.set_cookie,_=store.session(c)
                        c.commit();self.redirect("/")
                    elif path in ("/profile","/select-campaign"):
                        if not self.require("partner",True):return
                        if path=="/profile":
                            store.save_profile(c,s["partner_id"],d)
                            dest="/dashboard?notice=saved"
                        else:
                            store.choose_campaign(c,s["partner_id"],d.get("campaign_id",""))
                            dest="/campaigns?notice=selected"
                        c.commit();self.redirect(dest)
                    elif path=="/refer":
                        store.submit_referral(c,d.get("token",""),d)
                        c.commit();self.redirect("/offer/"+quote(d["token"],safe="")+"?notice=submitted")
                    elif path in ("/partner-status","/create-campaign","/campaign-status","/review-referral"):
                        if not self.require("admin"):return
                        actor=s["account_id"]
                        if path=="/partner-status":
                            store.partner_status(c,actor,d.get("partner_id",""),d.get("status",""));notice="status"
                        elif path=="/create-campaign":
                            store.new_campaign(c,actor,d);notice="created"
                        elif path=="/campaign-status":
                            store.set_campaign(c,actor,d.get("campaign_id",""),d.get("status",""));notice="published"
                        else:
                            store.review(c,actor,d.get("referral_id",""),d.get("status",""),d.get("review_note","").strip());notice="reviewed"
                        c.commit();self.redirect("/admin?notice="+notice)
                    else:self.notfound(s)
            except store.Validation as ex:
                c.rollback();self.error(c,str(ex))
            except sqlite3.IntegrityError:
                c.rollback();self.error(c,"Record conflict. Review the current state and try again.")
        finally:c.close()

def make_server(db,port=8787):
    return _server(db,port)

def _server(db,port):
    server=HTTPServer(("127.0.0.1",port),Handler)
    server.db=Path(db)
    return server

def main():
    parser=argparse.ArgumentParser(description="Local-only GK3 Partner Engine V0.1; fictional data only.")
    parser.add_argument("--demo",action="store_true",required=True,help="Explicitly acknowledge this is a test environment")
    parser.add_argument("--db",type=Path,default=Path.home()/".gk3-partner-engine"/"v01-demo.sqlite3")
    parser.add_argument("--port",type=int,default=8787)
    args=parser.parse_args()
    store.init(args.db)
    with store.connect(args.db) as c:store.seed(c)
    server=make_server(args.db,args.port)
    print(f"GK3 Partner Engine V0.1 · http://127.0.0.1:{server.server_port}",flush=True)
    print(f"LOCAL DEMO ONLY. Data: {args.db.resolve()}. Ctrl+C to stop.",flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()

if __name__=="__main__":main()
