"""Content-addressed local methods and a durable, versioned entitlement graph."""
from pathlib import Path
import json
import sqlite3
import zlib

from ..kit.engine import digest, js, need
from .procedures import prepare, syntax
from .construction import choose

P4 = Path(__file__).resolve().parents[2]/"verification"/"p4"


def origin_library(rebuild=False):
    """Choose diverse bodies by a stable order on P4 lineages. No P5 cases enter the choice."""
    records, originals, cases = [], {}, {}
    for letter in "ABC":
        path = P4/"results"/letter/"full-fit.zlib"
        data = json.loads(zlib.decompress(path.read_bytes()))
        for i,row in enumerate(data):
            originals[digest([letter,i])] = (letter,i,row)
    seen = set()
    for uid,(letter,i,row) in sorted(originals.items()):
        p = row["program"]
        syntax(p)
        family = (p["hop"],p["op"],p["reduce"])
        if family in seen:
            continue
        seen.add(family)
        if rebuild:
            if letter not in cases:
                cases[letter] = json.loads((P4/"author"/letter/"input.json").read_bytes())
            g = cases[letter][i]
            h = prepare(g["sources"])
            fitted = choose(g["target"],[],h["rule"])
            need(fitted == row["evidence"],"Failed to reproduce source learning.")
        records.append(dict(id=digest(p), body=p, lineage=[letter,i], proof=digest(row["evidence"]),
                            input="paired transitions", output="preferred index", authority="offline"))
        if len(records) == 12:
            break
    return records


class Ledger:
    """An invalidated child never comes back to life. Reassessment issues a new identity."""
    def __init__(self, path):
        self.db = sqlite3.connect(path, isolation_level=None)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS entries(
        id TEXT PRIMARY KEY, kind TEXT, body TEXT, active INTEGER, parents TEXT, rev INTEGER);
        CREATE TABLE IF NOT EXISTS changes(
        rev INTEGER PRIMARY KEY, operation TEXT, affected TEXT, reason TEXT);
        """)

    def close(self):
        self.db.close()

    def version(self):
        return self.db.execute("SELECT coalesce(max(rev),0) FROM changes").fetchone()[0]

    def get(self, uid, historical=False):
        row = self.db.execute("SELECT kind,body,active,parents,rev FROM entries WHERE id=?",(uid,)).fetchone()
        need(row and (historical or row[2]),"Missing or withdrawn dependency.")
        kind,body,active,parents,v = row
        need(uid == digest([kind,json.loads(body),json.loads(parents),v]),"Changed evidence.")
        return dict(kind=kind,body=json.loads(body),active=bool(active),parents=json.loads(parents),revision=v)

    def commit(self,version,kind,body,parents=(),*,withdraw=(),reason="",arrival=None):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            need(type(version) is int and version == self.version(),"Stale worker.")
            need(type(kind) is str and kind and len(set(parents)) == len(parents),"Invalid record.")
            invalid = set(withdraw)
            for key in invalid:
                self.get(key)
            if invalid:
                need(reason and type(reason) is str,"A withdrawal requires evidence.")
                for uid,links in self.db.execute("SELECT id,parents FROM entries WHERE active=1 ORDER BY rev"):
                    if invalid.intersection(json.loads(links)):
                        invalid.add(uid)
                self.db.executemany("UPDATE entries SET active=0 WHERE id=?",[(x,) for x in invalid])
            for key in parents:
                self.get(key)
            uid = digest([kind,body,parents,version+1])
            self.db.execute("INSERT INTO entries VALUES(?,?,?,1,?,?)",
                            (uid,kind,js(body),js(parents),version+1))
            self.db.execute("INSERT INTO changes VALUES(?,?,?,?)",(version+1,kind,js(sorted(invalid)),reason))
            if arrival is not None:
                self.db.execute("INSERT INTO arrivals VALUES(?,?,?)",(*arrival,uid))
            self.db.commit()
            return uid, sorted(invalid)
        except BaseException:
            self.db.rollback()
            raise

    def restore(self,version,uid,proof):
        old = self.get(uid,True)
        need(not old["active"] and type(proof) is dict and set(proof)=={"record","evidence","replay"}
             and proof["record"] == uid and proof["evidence"] == digest(old["body"]) and
             proof["replay"] is True,"Unverified restoration.")
        need(old["kind"]=="mapping","Source withdrawal requires a fresh source.")
        from .mapping import bind
        item = old["body"]
        records = [self.get(p) for p in old["parents"]]
        need(len(records) == 3 and [r["kind"] for r in records]==["source","source","target"],
             "Incomplete mapping lineage.")
        replay = bind(item["profile"],records[2]["body"],[r["body"] for r in records[:2]])
        need(replay["trusted"] and replay["programs"] == item["programs"] and replay["flip"] == item["flip"],
             "Mapping did not survive a fresh functional test.")
        return self.commit(version,"mapping",item,old["parents"],reason="rechecked "+uid)[0]
