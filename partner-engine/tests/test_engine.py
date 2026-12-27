"""Standard library unit/integration tests. Never use production records."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import unittest
import tempfile
import threading
import re
import urllib.request
import urllib.parse
import urllib.error
import http.cookiejar
import store
import app

class Browser:
    def __init__(self,base):
        self.base=base;self.opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def get(self,path):
        try:
            with self.opener.open(self.base+path,timeout=8) as r:return r.status,r.read().decode(),r.url
        except urllib.error.HTTPError as r:return r.code,r.read().decode(),r.url
    def post(self,path,fields,page=None,csrf=True):
        data=fields.copy()
        if csrf:
            if page is None:page=self.get("/")[1]
            data["csrf"]=re.search(r'name="csrf" value="([^"]+)"',page)[1]
        req=urllib.request.Request(self.base+path,data=urllib.parse.urlencode(data,doseq=True).encode())
        try:
            with self.opener.open(req,timeout=8) as r:return r.status,r.read().decode(),r.url
        except urllib.error.HTTPError as r:return r.code,r.read().decode(),r.url
    def login(self,email,password):
        return self.post("/login",{"email":email,"password":password},self.get("/login")[1])

class EngineIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=Path(self.tmp.name)/"test.sqlite3"
        store.init(self.db)
        with store.connect(self.db) as c:store.seed(c)
        self.server=app.make_server(self.db,0)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.base=f"http://127.0.0.1:{self.server.server_port}"
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join();self.tmp.cleanup()
    def rows(self,sql,params=()):
        with store.connect(self.db) as c:return c.execute(sql,params).fetchall()
    def test_workflow_and_authorization(self):
        admin=Browser(self.base); partner=Browser(self.base); public=Browser(self.base)
        self.assertTrue(public.get("/admin")[2].endswith("/login"))
        self.assertEqual(public.post("/apply",{"name":"No CSRF"},csrf=False)[0],403)
        status,pg,_=partner.post("/apply",{"name":"Test Partner","email":"partner@example.test","password":"TestPassword!2026","market":"Charleston","capabilities":["Media creation","Digital distribution"],"source":"Craigslist","referred_by":"scott","communications":"yes"},partner.get("/apply")[1])
        self.assertEqual(status,200);self.assertIn("Pending",pg)
        pid=self.rows("SELECT p.id FROM partners p JOIN accounts a ON p.account_id=a.id WHERE email='partner@example.test'")[0][0]
        self.assertEqual(partner.get("/campaigns")[0],403)
        self.assertEqual(partner.get("/admin")[0],403)
        self.assertEqual(partner.get("/export-partners")[0],403)
        self.assertEqual(admin.login("admin@example.test","DemoAdmin!2026")[0],200)
        self.assertEqual(partner.post("/partner-status",{"partner_id":pid,"status":"active"},partner.get("/dashboard")[1])[0],403)
        self.assertEqual(admin.post("/partner-status",{"partner_id":pid,"status":"active"},admin.get("/admin")[1])[0],200)
        self.assertEqual(partner.get("/campaigns")[0],200)
        self.assertEqual(partner.post("/profile",{"slug":"test-partner","public_profile":"yes"},partner.get("/dashboard")[1])[0],200)
        self.assertEqual(public.get("/key/test-partner")[0],200)
        self.assertNotIn("partner@example.test",public.get("/key/test-partner")[1])
        status,_,_=admin.post("/create-campaign",{"title":"Test campaign","business":"Fictional shop","category":"Local offer","market":"Charleston","summary":"Example offer","qualifying_event":"Test purchase","terms":"Synthetic only","reward":"10","budget":"10"},admin.get("/admin")[1])
        self.assertEqual(status,200)
        cid=self.rows("SELECT id FROM campaigns WHERE title='Test campaign'")[0][0]
        self.assertNotIn("Test campaign",partner.get("/campaigns")[1])
        self.assertEqual(admin.post("/campaign-status",{"campaign_id":cid,"status":"active"},admin.get("/admin")[1])[0],200)
        for _ in range(2):
            self.assertEqual(partner.post("/select-campaign",{"campaign_id":cid},partner.get("/campaigns")[1])[0],200)
        links=self.rows("SELECT token FROM links WHERE partner_id=? AND campaign_id=?",(pid,cid))
        self.assertEqual(len(links),1); token=links[0][0]
        status,offer,_=public.get("/r/"+token);self.assertEqual(status,200)
        self.assertEqual(len(self.rows("SELECT * FROM interactions WHERE token=?",(token,))),1)
        self.assertEqual(public.post("/refer",{"token":token,"reference":"TEST-001","note":"Synthetic"},offer)[0],200)
        self.assertEqual(public.post("/refer",{"token":token,"reference":"TEST-001"},public.get("/offer/"+token)[1])[0],400)
        rid=self.rows("SELECT id FROM referrals WHERE reference='TEST-001'")[0][0]
        self.assertEqual(partner.post("/review-referral",{"referral_id":rid,"status":"verified","review_note":"fake"},partner.get("/dashboard")[1])[0],403)
        self.assertEqual(admin.post("/review-referral",{"referral_id":rid,"status":"verified","review_note":"TEST verified"},admin.get("/admin")[1])[0],200)
        self.assertEqual(admin.post("/review-referral",{"referral_id":rid,"status":"verified","review_note":"TEST duplicate"},admin.get("/admin")[1])[0],400)
        self.assertEqual(len(self.rows("SELECT * FROM reward_ledger WHERE referral_id=?",(rid,))),1)
        self.assertIn("$10.00",partner.get("/dashboard")[1])
        self.assertEqual(public.post("/refer",{"token":token,"reference":"TEST-002"},public.get("/offer/"+token)[1])[0],200)
        rid2=self.rows("SELECT id FROM referrals WHERE reference='TEST-002'")[0][0]
        self.assertEqual(admin.post("/review-referral",{"referral_id":rid2,"status":"verified","review_note":"TEST verified"},admin.get("/admin")[1])[0],400)
        self.assertEqual(admin.post("/review-referral",{"referral_id":rid2,"status":"rejected","review_note":"Budget cap"},admin.get("/admin")[1])[0],200)
        self.assertEqual(admin.post("/campaign-status",{"campaign_id":cid,"status":"paused"},admin.get("/admin")[1])[0],200)
        self.assertEqual(public.get("/r/"+token)[0],404)
        self.assertEqual(admin.get("/export-partners")[0],200)
        self.assertEqual(admin.post("/partner-status",{"partner_id":pid,"status":"suspended"},admin.get("/admin")[1])[0],200)
        self.assertEqual(partner.get("/campaigns")[0],403)
        self.assertEqual(public.get("/key/test-partner")[0],404)
        self.assertNotEqual(self.rows("SELECT password_hash FROM accounts WHERE email='partner@example.test'")[0][0],"TestPassword!2026")
        # Restart on the same disk: record and simulated ledger persist.
        self.server.shutdown();self.server.server_close();self.thread.join()
        self.server=app.make_server(self.db,0)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.assertEqual(len(self.rows("SELECT * FROM reward_ledger WHERE referral_id=?",(rid,))),1)
        fresh=Browser(f"http://127.0.0.1:{self.server.server_port}")
        self.assertIn("Suspended",fresh.login("partner@example.test","TestPassword!2026")[1])
    def test_bad_input_and_canonical_ids(self):
        pub=Browser(self.base)
        page=pub.get("/apply")[1]
        self.assertEqual(pub.post("/apply",{"name":"x","email":"bad","password":"short","market":"test","source":"Direct","capabilities":["Other"]},page)[0],400)
        self.assertEqual(pub.login("scott@example.test","wrong")[0],400)
        self.assertEqual(pub.get("/static/../schema.sql")[0],404)
        self.assertEqual(pub.get("/r/unknown")[0],404)
    def test_auth_and_attribution_isolation(self):
        scott=Browser(self.base);other=Browser(self.base);admin=Browser(self.base);consumer=Browser(self.base)
        self.assertEqual(scott.login("scott@example.test","DemoPartner!2026")[0],200)
        cid=self.rows("SELECT id FROM campaigns LIMIT 1")[0][0]
        scott.post("/select-campaign",{"campaign_id":cid},scott.get("/campaigns")[1])
        token=self.rows("SELECT token FROM links WHERE campaign_id=?",(cid,))[0][0]
        other.post("/apply",{"name":"Other Partner","email":"other@example.test","password":"OtherPassword!2026","market":"Charleston","source":"Direct","capabilities":["Media creation"]},other.get("/apply")[1])
        pid=self.rows("SELECT p.id FROM partners p JOIN accounts a ON p.account_id=a.id WHERE a.email='other@example.test'")[0][0]
        admin.login("admin@example.test","DemoAdmin!2026")
        admin.post("/partner-status",{"partner_id":pid,"status":"active"},admin.get("/admin")[1])
        other.post("/select-campaign",{"campaign_id":cid},other.get("/campaigns")[1])
        other_token=self.rows("SELECT token FROM links WHERE partner_id=?",(pid,))[0][0]
        self.assertNotEqual(token,other_token)
        self.assertNotIn(token,other.get("/dashboard")[1])
        self.assertNotIn(other_token,scott.get("/dashboard")[1])
        consumer.post("/refer",{"token":token,"reference":"TEST-SHARED"},consumer.get("/offer/"+token)[1])
        self.assertEqual(consumer.post("/refer",{"token":other_token,"reference":"test-shared"},consumer.get("/offer/"+other_token)[1])[0],400)
        self.assertNotIn("TEST-SHARED",other.get("/dashboard")[1])
        self.assertIn("TEST-SHARED",scott.get("/dashboard")[1])

if __name__=="__main__":unittest.main(verbosity=2)
