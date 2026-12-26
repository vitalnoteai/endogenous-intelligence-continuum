"""The office server: books, customers, mail and chat over HTTP."""
import json, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock
from urllib.parse import parse_qs, urlparse
F, L = "/srv/state.json", Lock()
DOC = """Office server. Everything is JSON.
GET   /books/invoices?page=1&status=open    invoices, 8 on a page: {"invoices": [...], "next_page": number or null}. status is optional
GET   /books/invoices/<number>              one invoice: number, customer (an id), amount, due (YYYY-MM-DD), status
PATCH /books/invoices/<number>              {"status": "open" | "reminded" | "paid"}
GET   /crm/customers                        all customers: id, name, email
GET   /crm/customers/<id>                   one customer
GET   /chat/channels                        names of the channels
GET   /chat/channels/<name>/messages        messages of a channel, oldest first
GET   /mail/sent                            mails that were sent
POST  /mail/send                            {"to": address, "subject": text, "body": text}
"""
class H(BaseHTTPRequestHandler):
    def say(self, code, what):
        b = (what if isinstance(what, str) else json.dumps(what)).encode(); self.send_response(code); self.send_header("Content-Type", "text/plain" if isinstance(what, str) else "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
    def do(self):
        with L:
            s = json.load(open(F)); u = urlparse(self.path); q = parse_qs(u.query); p = u.path.rstrip("/"); m = self.command
            size = int(self.headers.get("Content-Length") or 0)
            try: d = json.loads(self.rfile.read(size) or "{}") if size else {}
            except ValueError: return self.say(400, {"error": "The body is not JSON."})
            keep = lambda: open(F, "w").write(json.dumps(s, indent=1))
            if m == "GET" and p == "": return self.say(200, DOC)
            if m == "GET" and p == "/books/invoices":
                rows = [i for i in s["invoices"] if q.get("status", [i["status"]])[0] == i["status"]]; n = int(q.get("page", ["1"])[0])
                return self.say(200, {"invoices": rows[8 * n - 8:8 * n], "next_page": n + 1 if len(rows) > 8 * n else None})
            if x := re.fullmatch("/books/invoices/(.+)", p):
                i = next((i for i in s["invoices"] if i["number"] == x[1]), None)
                if not i: return self.say(404, {"error": "There is no such invoice."})
                if m == "PATCH":
                    if d.get("status") not in ("open", "reminded", "paid"): return self.say(400, {"error": "status is open, reminded or paid"})
                    i["status"] = d["status"]; keep()
                return self.say(200, i)
            if m == "GET" and p == "/crm/customers": return self.say(200, s["customers"])
            if m == "GET" and (x := re.fullmatch("/crm/customers/(.+)", p)):
                c = next((c for c in s["customers"] if c["id"] == x[1]), None); return self.say(200, c) if c else self.say(404, {"error": "There is no such customer."})
            if m == "GET" and p == "/chat/channels": return self.say(200, list(s["chat"]))
            if m == "GET" and (x := re.fullmatch("/chat/channels/(.+)/messages", p)): return self.say(200, s["chat"][x[1]]) if x[1] in s["chat"] else self.say(404, {"error": "There is no such channel."})
            if m == "GET" and p == "/mail/sent": return self.say(200, s["sent"])
            if m == "POST" and p == "/mail/send":
                if not all(isinstance(d.get(k), str) and d[k] for k in ("to", "subject", "body")): return self.say(400, {"error": "to, subject and body are needed"})
                s["sent"].append({k: d[k] for k in ("to", "subject", "body")}); keep(); return self.say(201, {"sent": True})
            return self.say(404, {"error": "There is nothing here. GET / says what there is."})
    do_GET = do_POST = do_PATCH = do
ThreadingHTTPServer(("127.0.0.1", 8080), H).serve_forever()
