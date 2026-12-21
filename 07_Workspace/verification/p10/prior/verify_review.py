"""Independent deterministic audit. Run from this directory with no arguments to replay."""
import hashlib
from pathlib import Path
from audit_core import *
from algebra_checks import check, expand, positive, at, add, mul, deriv, X, F
from witness import stress
from supplement_checks import check_d, check_e, compare_stored
import sys

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
GUARD = 1.e-12
COMMITMENTS = {
    "A_controls.json":"d24a55f6e7b223022ba76054b0c827bbdbec164d09df336adde72a6937240903",
    "B_controls.json":"58d1ebd3e044425c7ca9a9b29725aed1269118f53161ed5e68ca68dcd44ead32",
    "C_controls.json":"76e94e775155667cedebc8719ba3d97bffc4cf8c24c6feff82df76f1b5972dfd",
    "A_extra.json":"36cad96f902d0bb0dc8ab755a5e894a163af8f7181fb75d1d4a5718ddf66d684",
    "published.json":"ac4510491c255b1ca4a45fe9442ebe4de562eb8b864efdb1901022e7351e9f69",
    "B_later.json":"ac5eee268decd65f310f9afc59ac424b64125f629ebe0e7536b0f5f6d20b61c3",
    "PROTOCOL.md":"78485321ff3c5b8fa50051b9bdf7cf6dc456a9c0ebd563eac08d254aa63f37e2",
    "reviewer.pem":"5e58ca2d9c068576108af26002aea13c5d8d93e23e38b68d5857a0ff3ca6a06e",
    "PROTOCOL_D.md":"39c68ffbc1cde39f82c30981e764b28a7541d5e8dfdad6d8da1c30e1c0b3e3c5",
    "PROTOCOL_E.md":"b1da5b08ae0079e9d5690111cf59664a60b7968312d2d9baee7b9bfdc493f073",
    "D_controls.json":"796897f915c3a6681450c88d205e90b3a826741f78752ef2673bb174aab2ec04",
    "E_controls.json":"5b8a7df69894b9973aec2bf8f857f7f0f0009d4e251b32072d9396bdeed8715e",
}


def read(f):
    return json.loads(Path(f).read_text(encoding="utf-8-sig"))


def digest(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()


def check_lyon_scale(dag):
    # f = r(x) / exp(k/x). Strictly increasing when x²*r'(x)+k*r(x) > 0.
    nodes=dag["nodes"]
    assert nodes[-1][0]=="/" and nodes[nodes[-1][2]][0]=="exp"
    i=nodes[nodes[-1][2]][1]
    assert nodes[i][0]=="/" and nodes[nodes[i][2]]==["x"] and nodes[nodes[i][1]][0]=="c"
    k=F(nodes[nodes[i][1]][1])
    lo,hi=F(1,10), F(10)
    p,q=expand(nodes[:nodes[-1][1]+1],lo,hi)
    net=add(mul(deriv(p),q),mul(deriv(q),p),-1)
    num=add(mul(mul(X,X),net),mul((k,),mul(p,q)))
    return {"verified":at(p,lo)/at(q,lo)>0 and positive(num,lo,hi),
            "identity":"r(x) exp(-k/x), derivative sign certified by Bernstein coefficients"}


def c1_structure(dag):
    nodes=dag["nodes"]
    assert nodes[3]==["sqrt",2] and nodes[2]==["*",1,1] and nodes[1]==["x"]
    assert nodes[24:]==[["/",7,23],["*",24,24],["*",25,25],["*",26,26],
                         ["*",3,27],["-",3,28],["+",1,29],["*",0,30]]
    p,u=expand(nodes[:8],F(0),F(8))
    q,v=expand(nodes[:24],F(0),F(8))
    assert len(p)==2 and len(q)==6 and u==v==(F(1),)
    z=-p[0]/p[1]
    assert 8<z<9 and at(q,z)!=0
    y=truth("C",-8.)
    return {"first_positive_zero_of_correction_factor":float(z),"q_at_zero":float(at(q,z)),
            "slope_jump_at_origin":float(1-(p[0]/q[0])**8),
            "relative_error_at_minus_8":abs(float(evaluate(dag,-8.)/y-1)),
            "absolute_error_at_minus_8":abs(float(evaluate(dag,-8.)-y))}


def b1_structure(dag):
    nodes=dag["nodes"]
    assert nodes[3:6]==[["*",0,0],["-",2,3],["/",1,4]]
    assert nodes[30:]==[["/",17,29],["+",5,30],["*",0,31]]
    p,u=expand(nodes[:18],F(0),F(1),True)
    q,v=expand(nodes[:30],F(0),F(1),True)
    assert u==v==(F(1),) and len(p)==len(q)==9
    assert p[0]==q[0]==1 and all(a==0 for a in p[1::2]+q[1::2])
    P=add(mul((F(2),),q),mul((F(1),F(0),F(-1)),p))
    assert P[0]==3*q[0] and at(P,F(1))==2*at(q,F(1))
    return {"additive_residual_in_square":[4,4],"combined_reduced_degrees_in_square":[5,4],
            "limits_enforced":True}


def a2_structure(dag):
    nodes=dag["nodes"]
    assert nodes[0]==["x"] and nodes[1][0]=="c" and nodes[2]==["+",0,1] and nodes[4]==["/",1,0]
    assert nodes[-4:]==[["/",10,34],["*",35,35],["*",36,36],["*",2,37]]
    c=F(nodes[1][1])
    p,q=expand(nodes[:36],F(1,10),F(10))
    assert c>0 and at(p,-c)!=0 and at(q,-c)!=0
    return {"simple_zero_at":float(-c),"rational_power":4,
            "ratio_to_x_cannot_be_a_rational_fourth_power":True}


def e1_structure(dag):
    # In E1 the Hunt residual is a fourth power of a reduced [3/6].
    # A reciprocal polynomial has no finite zero. A direct sqrt(x)*rational
    # would require x+r^4 to be a rational square despite its odd growth.
    nodes=dag["nodes"]
    assert nodes[28:]==[["/",8,27],["*",28,28],["*",29,29],["+",0,30],["*",0,31],["sqrt",32]]
    p,q=expand(nodes[:29],F(1,10000),F(7))
    assert (len(p),len(q))==(4,7)
    while q!=(F(0),):
        while len(p)>=len(q) and p!=(F(0),):
            term=(F(0),)*(len(p)-len(q))+(p[-1]/q[-1],)
            p=add(p,mul(term,q),-1)
        p,q=q,p
    assert len(p)==1 and p[0]
    return "Hunt residual coprime [3/6]^4, reduced degrees 12/24"


def screen(task, graphs, trial):
    data=inputs(task)
    x,y,u,_=data
    metrics={"A":["rel64","radius64"],"B":["rel64"],"C":["abs64","abs32"]}[task]
    rows={}
    with np.errstate(all="ignore"):
        for name,dag in graphs.items():
            row=score(task,dag,data)
            if name.startswith("A_Lyon_A_residual"):
                row["algebra"]=check_lyon_scale(dag)
            else:
                row["algebra"]=check(dag,task)
            if task=="A":
                err=abs(evaluate(dag,x)-y)
                i=err.argmax()
                row["abs64_grid"],row["at_abs64_grid"]=float(err[i]),float(x[i])
            if name.startswith("trial_1_B"):
                row["structure"]=b1_structure(dag)
            if name.startswith("trial_1_C"):
                row["structure"]=c1_structure(dag)
            if name.startswith("trial_2_A"):
                row["structure"]=a2_structure(dag)
            rows[name]=row
        label=f"trial_{trial}_{task}"
        item=rows[label]
        rivals={name:r for name,r in rows.items() if name!=label and r["grid_shape_ok"] and r["cost_ok"]
                and r.get("algebra",{}).get("verified",True)}
        gates={}
        for metric in metrics:
            compare=min((r[metric],name) for name,r in rivals.items() if r[metric] is not None)
            best,peer=compare
            value=item[metric]
            if metric=="abs32":
                passed=value<=best+2.**-20
            else:
                cap={"rel64":5.e-6 if task=="A" else 1.e-4,"abs64":1.e-6,
                     "radius64":float("inf")}[metric]
                passed=value+GUARD<=cap and 2*(value+GUARD)<=best-GUARD
            info=dict(metric=metric,leader=peer,reference=best,proposal=value,
                      ratio=best/value,pass_gate=passed)
            if metric.endswith("64"):
                info["witnesses"]={}
                for nm in [label,peer]:
                    xx=rows[nm]["at_"+metric]
                    out=stress(task,xx,evaluate(graphs[nm],xx),truth(task,xx))
                    assert out["oracle_delta"]<=GUARD
                    key="radius" if metric=="radius64" else "error"
                    assert abs(out[key]-rows[nm][metric])<=GUARD
                    info["witnesses"][nm]=out
            gates[metric]=info
    passed=all(gate["pass_gate"] for gate in gates.values())
    return {"sample_sizes":{"float64":len(x),"float32":len(u)},"rows":rows,"gates":gates,
            "numeric_gates_only":passed,"shape_screen":item["grid_shape_ok"],
            "cost":item["cost_ok"]}


def verify_record(old,new):
    for task,result in new.items():
        prior=old[task]
        for key in ("sample_sizes","cost","shape_screen","numeric_gates_only"):
            assert prior[key]==result[key],(task,key)
        for metric,gate in result["gates"].items():
            oldgate=prior["gates"][metric]
            for key in ("leader","pass_gate"):
                assert gate[key]==oldgate[key],(task,metric,key)
        for name,row in result["rows"].items():
            p=prior["rows"][name]
            for key in ("ops","constants","unary","divisions","cost_ok","grid_shape_ok","algebra","structure"):
                assert p.get(key)==row.get(key),(task,name,key)
            for key in ("rel64","abs64","radius64","rel32","radius32","abs32"):
                if row.get(key) is None: continue
                tol=(1.e-12 if key.endswith("64") else 1.e-8)
                assert math.isclose(row[key],p[key],abs_tol=tol,rel_tol=1.e-10),(task,name,key,row[key],p[key])


def main():
    if not __debug__: raise RuntimeError("Verification requires Python assertions")
    for f,h in COMMITMENTS.items():
        assert digest(f)==h, f
    pub=read("published.json")
    assert pub==public_roster()
    previous={k:{} for k in "ABCE"}
    record=sys.argv[1:]==["--record"]
    d=check_d()
    compare_stored(ROOT/"D_calibration.json",d,record)
    print("D",d["status"],"no submission")
    decisions={}
    eligible={}
    for folder in sorted(ROOT.glob("trial_*")):
        if not folder.is_dir(): continue
        assert read(folder/"controls.json")=={
            "protocol":COMMITMENTS["PROTOCOL.md"],
            "public_key":COMMITMENTS["reviewer.pem"],
            **{k:COMMITMENTS[k+"_controls.json"] for k in "ABC"}}
        t=int(folder.name[-1])
        nominations=read(folder/"nominations.json")
        results={}
        for item in nominations:
            if item["attempt"]!=t: continue
            k=item["field"]
            path=folder/f"{k}.json"
            if not path.exists(): continue
            assert digest(path)==item["sha256"]
            decisions[(k,t)]=item["sha256"]
            candidate={"nodes":read(path)["nodes"]}
            if k=="E":
                if t==1: print(e1_structure(candidate))
                result=check_e(t,candidate,previous[k])
                compare_stored(folder/"wave_check.json",result,record)
                eligible[(k,t)]=result["eligible"] and result["numeric_gates_only"]
                previous[k][f"trial_{t}_E"]=candidate
                print(folder.name,"wave inverse",result["numeric_gates_only"],result["leader"],result["ratio"])
                continue
            roster=pub[k]|read(f"{k}_controls.json")
            if k=="A": roster.update(read("A_extra.json"))
            if k=="B" and t>1: roster.update(read("B_later.json"))
            roster.update(previous[k])
            tag=f"trial_{t}_{k}"
            roster[tag]=candidate
            results[k]=screen(k,roster,t)
            r=results[k]
            eligible[(k,t)]=(r["cost"] and r["shape_screen"] and r["numeric_gates_only"]
                              and r["rows"][tag]["algebra"]["verified"])
            previous[k][tag]=candidate
            print(tag,[(i["metric"],i["proposal"],i["leader"],i["reference"],i["pass_gate"])
                       for i in results[k]["gates"].values()])
        if not results: continue
        file=folder/"screen.json"
        if sys.argv[1:]==["--record"] and not file.exists():
            save(file,results)
        else:
            verify_record(read(file),results)
    if not record:
        verdicts=read("decisions.json")["decisions"]
        locked={(r["field"],r["attempt"]):r["sha256"] for r in verdicts if r["field"]!="D"}
        assert decisions==locked
        assert {k for k,v in eligible.items() if v}=={("A",2),("B",1),("C",1),("E",1)}
        # B1 passes the numerical tests but is vetoed by the documented literature finding.
        for row in verdicts:
            k=(row["field"],row["attempt"])
            if k not in eligible: continue
            assert row["verdict"]==("approve" if eligible[k] and k!=("B",1) else "veto")
        assert [r["verdict"] for r in verdicts if r["field"]=="D"]==["feasibility_veto"]
    print("All deterministic checks reproduced. Human interpretation of prior art remains necessary.")


if __name__=="__main__":
    main()
