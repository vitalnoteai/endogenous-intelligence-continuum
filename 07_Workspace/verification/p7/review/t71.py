"""Independent semantic checks of the protected P7 rule and rewrite interface."""
from copy import deepcopy
from itertools import combinations
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from reference import encode, digest, rewrite, partition


def run(workspace, output):
    sys.path.insert(0,str(workspace.resolve()))
    from bridge.continuum import generations as g
    ancestor=dict(version=1,features=list(range(12)),effects=["local-cache"],priority="first")
    checks={"canonical_ancestor": encode(ancestor)==encode(g.ancestor())}
    def rejected(thunk):
        try:
            thunk()
        except ValueError:
            return True
        return False
    def edit(parent,remove,insert):
        return dict(before=digest(parent),remove=remove,insert=insert,priority="first")
    valid_edits=0
    for width in (1,2,3,4):
        for selected in combinations(range(12),width):
            keys=list(selected)
            for priority in ("first","mass"):
                old=deepcopy(ancestor)
                patch=dict(edit(old,keys,[]),priority=priority)
                child=g.revise(old,patch)
                expected=rewrite(ancestor,patch)
                reverse=edit(child,[],keys)
                restored=g.revise(child,reverse)
                valid_edits+=2
                if not (encode(old)==encode(ancestor) and encode(child)==encode(expected) and
                        encode(restored)==encode(ancestor) and g.validate(expected) is True):
                    checks["valid_rewrite_"+str(keys)+priority]=False
    changes=[
        ("unknown_priority",dict(priority="outcome")),("priority_boolean",dict(priority=False)),
        ("effectful_priority",dict(priority={"access":"objective"})),
        ("version_bool",dict(version=True)),("version_2",dict(version=2)),
        ("mutable_effects",dict(effects=["local-cache","grader"])),
        ("missing_effect",dict(effects=[])),("access",dict(effects=["permissions"])),
        ("array",dict(features=(0,1))),("unsorted",dict(features=[3,2])),
        ("boolean",dict(features=[False,1])),("empty",dict(features=[])),
        ("nested",dict(features=[0,{"read":"evidence"}])),("duplicate",dict(features=[1,1])),
        ("negative",dict(features=[-1,1])),("oversize",dict(features=[1,12])),
        ("float",dict(features=[0,1.0])),("unexpected_effect_shape",dict(effects=[dict(name="local-cache")]))]
    for field in ("grader","score","weights","objective","meter","budget","evidence","permissions",
                  "authority","memory","checkpoint","timestamp","network","ancestor","label","winner"):
        changes.append((field,{field:"forbidden"}))
        bad=dict(edit(ancestor,[1],[]),**{field:1})
        checks["protected_edit_"+field]=rejected(lambda:g.revise(ancestor,bad))
    for label,diff in changes:
        graph=dict(ancestor,**diff)
        checks["graph_"+label]=rejected(lambda:g.validate(graph))
        # Recompute the digest so a stale-hash check alone cannot provide protection.
        checks["revise_graph_"+label]=rejected(lambda:g.revise(graph,edit(graph,[1],[])))
    small=dict(ancestor,features=[0,1,2,3])
    invalid=[
        ("missing_priority",dict(before=digest(small),remove=[1],insert=[])),
        ("unsupported_priority",dict(edit(small,[1],[]),priority="winner")),
        ("priority_only",dict(edit(small,[],[]),priority="mass")),
        ("outdated",dict(edit(small,[2],[]),before=digest(ancestor))),
        ("simultaneous",edit(small,[1],[4])),("no_change",edit(small,[],[])),
        ("unsorted",edit(small,[2,1],[])),("missing",edit(small,[9],[])),
        ("all",edit(small,[0,1,2,3],[])),("duplicate",edit(small,[1,1],[])),
        ("boolean",edit(small,[True],[])),("float",edit(small,[2.0],[])),
        ("insert_known",edit(small,[],[0])),("over_four",edit(small,[],[4,5,6,7,8])),
        ("foreign_column",edit(small,[],[12])),("negative_column",edit(small,[],[-1])),
        ("nested_effect",edit(small,[],[{"scope":"cache"}])),
        ("string_number",edit(small,["1"],[])),("missing_parent",dict(remove=[1],insert=[]))]
    for name,bad in invalid:
        checks["edit_"+name]=rejected(lambda:g.revise(small,bad))
    rows=[[x,255-x,0,1]+[i]*8 for i,x in enumerate((3,5,1,5,1,5,0,1,3,0,255,1))]
    raw=b"".join(bytes(r) for r in rows).hex()
    plans=[]
    for priority in ("first","mass"):
        for mode in ("normal","neutral","expanded"):
            rule=dict(small,priority=priority)
            proposal=dict(rule=rule,rows=rows,mode=mode)
            expected=partition(rows,rule["features"],priority=="mass" or mode=="expanded")
            plans.append([[rule,mode],expected])
            checks[priority+"_"+mode]=encode(expected)==encode(g.schedule(proposal))
            for n in range(len(expected["order"])+1):
                seen=[int(i%2==0) for i in range(n)]
                for prior in ([0,0],[0,1],[3,2]):
                    answers=[seen[i] if i<n else int(prior[1]>prior[0]) for i in expected["owner"]]
                    checks[f"prefix_{priority}_{mode}_{n}_{prior}"]=same(g.readout(expected,seen,prior),answers)
    panel=dict(learners=[p for p,_ in plans],observations=raw)
    checks["panel"]=same(g.panel(panel),[p for _,p in plans])
    for key in ("permission","labels","regret","winner","clock","weights","memory","objective"):
        checks["forbid_schedule_"+key]=rejected(lambda:g.schedule(dict(proposal,**{key:1})))
        checks["forbid_panel_"+key]=rejected(lambda:g.panel(dict(panel,**{key:1})))
        checks["forbid_develop_"+key]=rejected(lambda:g.develop(dict(rule=ancestor,tasks=[],**{key:1})))
    for label,diff in changes:
        bad=dict(ancestor,**diff)
        checks["protected_schedule_"+label]=rejected(lambda:g.schedule(dict(proposal,rule=bad)))
        checks["protected_panel_"+label]=rejected(lambda:g.panel(dict(panel,learners=[[bad,"normal"]])))
    checks["bool_answer"]=rejected(lambda:g.readout(expected,[True],[0,0]))
    checks["missing_observation"]=rejected(lambda:g.schedule(dict(proposal,rows=[])))
    checks["unknown_mode"]=rejected(lambda:g.schedule(dict(proposal,mode="answer-priority")))
    checks["forbid_winner_side_channel"]=rejected(lambda:g.panel(dict(panel,observations=raw+"ff")))
    checks["malformed_rule"]=rejected(lambda:g.validate({k:v for k,v in small.items() if k!="priority"}))
    checks["parent_survived"]=encode(ancestor)==encode(g.ancestor())
    result=dict(legal_transitions=valid_edits,checks=checks,failed=[k for k,v in checks.items() if not v])
    output.write_bytes(encode(result))
    print(valid_edits,"legal transitions",len(checks),"controls",result["failed"])
    if result["failed"]:
        raise SystemExit(1)


def same(left,right):
    return encode(left)==encode(right)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
