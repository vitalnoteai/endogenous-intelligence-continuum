"""Atomic compare-and-swap for repair, dependency invalidation and late event deduplication."""
from ..kit.engine import digest, need
from .methods import Ledger


class Repairs(Ledger):
    def __init__(self,path):
        super().__init__(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS arrivals(token TEXT PRIMARY KEY, payload TEXT, receipt TEXT)")

    def receive(self,version,token,body,*,supersedes=None):
        need(type(token) is str and 1<=len(token)<=100,"Missing event token.")
        previous=self.db.execute("SELECT payload,receipt FROM arrivals WHERE token=?",(token,)).fetchone()
        stamp=digest([body,supersedes])
        if previous:
            need(previous[0]==stamp,"Conflicting duplicate.")
            self.get(previous[1])
            return previous[1]
        if supersedes:
            need(self.get(supersedes)["kind"]=="observation","Invalid correction.")
        return self.commit(version,"observation",body,withdraw=[supersedes] if supersedes else [],
                           reason="later evidence",arrival=(token,stamp))[0]

    def install(self,version,uid,proposal,proof):
        previous=self.get(uid)
        need(previous["kind"] in {"method","patch"} and type(proof) is dict and type(proposal) is dict and
             set(proof)=={"proposal","before","after","siblings","reversed","untouched","independent"}
             and proof["proposal"]==digest(proposal) and proof["before"]==uid
             and proposal.get("status")=="repair" and type(proposal.get("predicted")) is int
             and type(proof["after"]) is int and proof["after"] in (0,1)
             and proposal["predicted"]==proof["after"]
             and type(proof["siblings"]) is int and proof["siblings"]>=2 and
             all(proof[k] is True for k in ("reversed","untouched","independent")),
             "Incomplete receipt or failed obligation.")
        body=dict(proposal=proposal,proof=proof,replaces=uid)
        return self.commit(version,"patch",body,previous["parents"],withdraw=[uid],reason="verified reassessment")

    def rollback(self,version,patch):
        record=self.get(patch)
        need(record["kind"]=="patch","No reversible installation.")
        original=self.get(record["body"]["replaces"],True)
        need(not original["active"] and original["parents"]==record["parents"],"Different authority.")
        return self.commit(version,original["kind"],original["body"],original["parents"],
                           withdraw=[patch],reason="rollback "+patch)

    def close_obligations(self,version,patch,replays):
        entry=self.get(patch)
        need(entry["kind"]=="patch","Expected installed patch.")
        import json
        old=entry["body"]["replaces"]
        lost=set(json.loads(self.db.execute("SELECT affected FROM changes WHERE rev=?",
                                            (entry["revision"],)).fetchone()[0]))-{old}
        need(set(replays)==lost and len(set(replays.values()))==len(lost),"Incomplete dependency replay.")
        for prior,now in replays.items():
            result=self.get(now)
            need(result["kind"]=="replay" and patch in result["parents"]
                 and result["body"].get("supersedes")==prior and result["body"].get("valid") is True,
                 "Invalid replay.")
        return self.commit(version,"closure",dict(P008="supported",replays=replays),[patch,*replays.values()])[0]
