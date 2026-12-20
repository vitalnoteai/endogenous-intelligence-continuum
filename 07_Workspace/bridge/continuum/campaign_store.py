"""Durable, single-owner EIC research queue and reversible local releases."""
import gzip
import json
import os
from pathlib import Path
import sqlite3

from ..kit.engine import js, digest, need


def durable(path,value):
    """One exclusive write. A partial or corrupt receipt must stop a restart."""
    body=js(value).encode()+b"\n"
    if path.suffix==".gz":
        body=gzip.compress(body,compresslevel=6,mtime=0)
    with path.open("xb") as fh:
        fh.write(body)
        fh.flush()
        os.fsync(fh.fileno())


def load_record(path):
    raw=path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix==".gz" else raw)


class ResearchQueue:
    """Committed requests are replayable. Never silently retry an uncertain call.

    The custodian is the only writer. Its process creates a durable claim
    before launching an isolated learner. A crash between launch and commit
    leaves an open claim that must be investigated by the custodian.
    """
    def __init__(self,folder,origin,*,resume=False):
        self.folder=Path(folder)
        self.folder.mkdir(exist_ok=resume)
        self.head=digest(origin)
        self.entries=[]
        self.receipts=[]
        self.saved=0
        self.resume=resume
        if resume:
            self.saved=len(list(self.folder.glob("*.claim")))
            expected={f"{i:04d}.{ext}" for i in range(self.saved) for ext in ("claim","json.gz")}
            need({p.name for p in self.folder.iterdir()}==expected,"Uncertain or unexpected work. Hold queue.")

    def call(self,stage,jobs,worker):
        i=len(self.entries)
        claim=dict(sequence=i,stage=stage,jobs=digest(jobs),previous=self.head)
        where=self.folder/f"{i:04d}.claim"
        receipt=self.folder/f"{i:04d}.json.gz"
        if i<self.saved:
            need(digest(load_record(where))==digest(claim),"Input or predecessor changed.")
            record=load_record(receipt)
            need(set(record)=={"ticket","data","meter","check"} and
                 record["ticket"]==digest(claim) and
                 record["check"]==digest([record["ticket"],record["data"],record["meter"]]),
                 "Saved result or charge changed.")
        else:
            durable(where,claim)
            meters=[]
            data=worker(stage,jobs,meters)
            need(len(meters)==1,"Missing or duplicate measurement.")
            ticket=digest(claim)
            record=dict(ticket=ticket,data=data,meter=meters[0],check=digest([ticket,data,meters[0]]))
            durable(receipt,record)
        need(record["meter"]["response"]==digest(record["data"]) and
             record["meter"]["stage"]==stage and len(record["data"])==len(jobs),"Worker result changed.")
        self.entries.append(dict(claim,receipt=record["check"]))
        self.receipts.append(record["meter"])
        self.head=digest(self.entries[-1])
        return record["data"]

    def checkpoint(self):
        need(self.saved<=len(self.entries),"Resume skipped an earlier job.")
        return dict(head=self.head,committed=len(self.entries))


class Versions:
    """Single active version and immutable approval log on an operator-owned database.

    Votes and already verified evidence digests come from the release process.
    Neither that database nor these methods are available to isolated workers.
    """
    def __init__(self,path):
        self.db=sqlite3.connect(path,isolation_level=None)
        self.db.executescript("""
            PRAGMA synchronous=FULL;
            CREATE TABLE IF NOT EXISTS versions(id TEXT PRIMARY KEY, parent TEXT, body TEXT, approval TEXT);
            CREATE TABLE IF NOT EXISTS events(n INTEGER PRIMARY KEY, operation TEXT, before TEXT, after TEXT);
        """)

    def close(self):
        self.db.close()

    def current(self):
        row=self.db.execute("SELECT after FROM events ORDER BY n DESC LIMIT 1").fetchone()
        return row[0] if row else None

    def restore(self,key):
        row=self.db.execute("SELECT body FROM versions WHERE id=?",(key,)).fetchone()
        need(row and digest(json.loads(row[0]))==key,"Missing or corrupted version.")
        return json.loads(row[0])

    def _move(self,action,expected,version=None,decision=None):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            need(self.current()==expected,"Another worker already advanced this release.")
            if action=="publish":
                key=digest(version)
                need(type(decision) is dict and set(decision)=={"version","parent","custody","review"}
                     and decision["parent"]==expected and decision["version"]==key and
                     decision["custody"] is True and decision["review"] is True,
                     "Missing independent release approvals.")
                self.db.execute("INSERT INTO versions VALUES(?,?,?,?)",(key,expected,js(version),js(decision)))
            elif action=="rollback":
                self.restore(expected)
                key=self.db.execute("SELECT parent FROM versions WHERE id=?",(expected,)).fetchone()[0]
                if key is not None:
                    self.restore(key)
            else:
                need(action=="reinstate","Invalid release operation.")
                key=version
                self.restore(key)
                owner,approval=self.db.execute("SELECT parent,approval FROM versions WHERE id=?",(key,)).fetchone()
                need(owner==expected and digest(json.loads(approval))==
                     digest(dict(version=key,parent=expected,custody=True,review=True)),
                     "No verified direct successor.")
            self.db.execute("INSERT INTO events(operation,before,after) VALUES(?,?,?)",(action,expected,key))
            self.db.commit()
            return key
        except BaseException:
            self.db.rollback()
            raise

    def publish(self,expected,version,decision):
        return self._move("publish",expected,version,decision)

    def rollback(self,expected):
        return self._move("rollback",expected)

    def reinstate(self,expected,key):
        return self._move("reinstate",expected,key)
