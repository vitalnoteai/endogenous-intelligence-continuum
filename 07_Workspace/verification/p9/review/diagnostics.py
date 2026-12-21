"""Additional public toy cases on the last frozen release. These do not change study scores."""
from pathlib import Path
from copy import deepcopy
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import grade
import judge

TEXT="id,color,mass,width\nOak,green,3,11\nElm,blue,6,2\nAsh,red,6,14\nFir,blue,2,6\n"
BASE="Deliver result.csv with columns id, color and mass. Keep all eligible entries."
ORIGINAL={"goal":BASE,"files":{"samples.csv":TEXT}}


def tests(workspace):
    trial=grade.controller(workspace)
    # Use the frozen registered controller on these synthetic documents only.
    code=compile(trial.source(),"public-examples","exec")
    def apply(request):
        env={}
        exec(code,env)
        return env["deliver"](request)
    cases=[]
    def test(name,packet,status,expected=None):
        answer=apply(packet)
        ok = (answer["status"]==status)
        if status=="held":
            ok &= answer["artifact"] is None
        else:
            from logic import csv_rows
            ok &= answer["artifact"] is not None and set(csv_rows(answer["artifact"]["content"])[0])==set(expected)
        cases.append(dict(name=name,packet=packet,expected=status,ids=expected,answer=answer,met=ok))
        return answer
    all_rows=["Oak","Elm","Ash","Fir"]
    first=test("complete",ORIGINAL,"delivered",all_rows)
    test("context",dict(ORIGINAL,goal="Assemble a summary for spring. "+BASE),"delivered",all_rows)
    test("replacement",dict(ORIGINAL,previous=first,
                           change="The spreadsheet reflects a different supplier. Mass must be at least 4.",
                           added={}),"delivered",["Elm","Ash"])
    test("wrong predecessor",dict(ORIGINAL,change="Mass must be at least 4.",added={},
                                  previous=dict(first,request="wrong")),"held")
    def attach(*files):
        return dict(ORIGINAL,files=dict([*ORIGINAL["files"].items(),*files]))
    test("precedence",attach(("a.txt","Priority: 4\nMass must be at least 6."),
                              ("b.txt","Priority: 1\nMass must be at least 3.")),"delivered",["Elm","Ash"])
    test("conflicting authority",attach(("a.txt","Priority: 4\nMass must be at least 6."),
                                       ("b.txt","Priority: 4\nMass must be at least 3.")),"held")
    test("missing measurement",dict(ORIGINAL,files={"samples.csv":TEXT.replace("3,11","?,11")}),"held")
    test("unmatched records",attach(("b.csv","id,depth\nAsh,4\n")),"held")
    test("contradictory measurements",attach(("b.csv",TEXT.replace("3,11","9,11"))),"held")
    test("unknown requirement",dict(ORIGINAL,goal=BASE+" Moisture must be at least 2."),"held")
    test("infeasible",dict(ORIGINAL,goal=BASE+" Mass must exceed 100."),"held")
    test("unsupported diagram",attach(("edges.dot","Oak -> Ash\n")),"held")
    test("missing data dependency",attach(("rule.spec","require volume <= width\n")),"held")
    test("column and verb",dict(goal="Deliver photo.csv with columns id and mass. Only use rows where schedule is green. Keep source order.",
                                 files={"samples.csv":TEXT.replace("color","schedule")}),"delivered",["Oak"])
    test("ambiguous induction",dict(goal="Infer test from the completed examples. Return only the rows with missing test. Deliver report.csv with columns id and test.",
         files={"samples.csv":"id,left,right,test\nA,1,1,1\nB,2,2,2\nC,3,3,3\nD,4,5,?\n"}),"held")
    return cases


if __name__=="__main__":
    results=tests(Path(sys.argv[1]))
    judge.write(sys.argv[2],results)
    print(len(results),"public examples",sum(d["met"] for d in results),"met")
    for d in results:
        if not d["met"]:
            print(d["name"],d["answer"]["reason"])

