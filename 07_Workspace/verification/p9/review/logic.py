"""Independent service laws, with no candidate or generator dependencies."""
import csv
import io
import itertools
import re
from collections import defaultdict


class Violation(ValueError):
    pass


def check(predicate, reason):
    if not predicate:
        raise Violation(reason)


def csv_rows(text, expected=None):
    check(type(text) is str and "\0" not in text,"non-text-delivery")
    try:
        records = list(csv.reader(io.StringIO(text,newline=""),strict=True))
    except csv.Error as problem:
        raise Violation("malformed-csv") from problem
    check(len(records)>=2 and "id" in records[0],"empty-or-missing-id")
    columns = records[0]
    check(columns==expected if expected is not None else len(columns)==len(set(columns)),
          "column-contract")
    check(all(len(row)==len(columns) for row in records[1:]),"column-count")
    rows = [dict(zip(columns,row)) for row in records[1:]]
    ids = [r["id"] for r in rows]
    check(len(set(ids))==len(ids) and all(ids),"duplicate-id")
    return ids,{r["id"]:r for r in rows}


def serialized(columns, rows):
    data = io.StringIO(newline="")
    writer = csv.writer(data,lineterminator="\n")
    writer.writerow(columns)
    writer.writerows([row[c] for c in columns] for row in rows)
    return data.getvalue()


def merged(rule, files):
    ids, items = [],{}
    for table in sorted(rule["tables"]):
        incoming, rows = csv_rows(files[table])
        if not ids:
            ids = incoming
            items = {i:{} for i in ids}
        check(rows.keys()==items.keys(),"join-domain")
        for key in ids:
            record = items[key]
            for k,v in rows[key].items():
                if v not in ("","?"):
                    check(record.get(k,v)==v,"measurement-conflict")
                    record[k]=v
    check(1<=len(ids)<=80,"input-coverage")
    return ids,items


def links(rule, files, ids):
    rows = [s.split("->") for s in files[rule["diagram"]].splitlines() if s.strip()]
    arcs = [tuple(v.strip() for v in row) for row in rows]
    check(arcs and all(len(a)==2 and a[0] in ids and a[1] in ids and a[0]!=a[1] for a in arcs),
          "diagram")
    return arcs


def evidence_rank(text):
    priority = re.search(r"(?mi)^priority:\s*(\d+)",text)
    date = re.search(r"(?mi)^date:\s*(\d{4}-\d{2}-\d{2})",text)
    return int(priority[1]) if priority else 0,date[1] if date else ""


def variations(ids, item, r):
    """Predict all missing targets from the shallowest consistent binary rules."""
    target = r["target"]
    predictors = r["predictors"]
    operations = [lambda x,y:x+y, lambda x,y:x-y, lambda x,y:x*y, min, max, lambda x,y:abs(x-y)]
    raw = {tuple(int(item[i][p]) for i in ids) for p in predictors}
    known = [(j,int(item[i][target])) for j,i in enumerate(ids) if target in item[i]]
    requested = [j for j,i in enumerate(ids) if target not in item[i] and
                 item[i][r["status"]]==r["accepted"]]
    check(known and requested, "inference-support")
    def merge(left, right):
        return {tuple(map(op,x,y)) for x in left for y in right for op in operations}
    by_depth = raw
    for depth in (0,1,2):
        if depth==1:
            by_depth = merge(raw,raw)
        elif depth==2:
            by_depth = merge(raw,by_depth)|merge(by_depth,raw)
        plausible = {tuple(v[j] for j in requested) for v in by_depth
                     if all(v[j]==z for j,z in known)}
        if plausible:
            check(len(plausible)==1,"ambiguous-inference")
            predicted = next(iter(plausible))
            check(all(abs(x)<=10**12 for x in predicted),"unbounded-prediction")
            return dict(zip((ids[j] for j in requested),predicted)),depth
    raise Violation("no-consistent-rule")


def arrangements(ids,edges,values):
    """Enumerate legal extensions without consulting any proposed order."""
    predecessors = {i:set() for i in ids}
    for s,t in edges:
        predecessors[t].add(s)
    def extend(prefix, remaining, burden):
        if not remaining:
            yield burden,prefix
        for v in sorted(remaining):
            if not predecessors[v]&remaining:
                increase = abs(values[prefix[-1]]-values[v]) if prefix else 0
                yield from extend(prefix+(v,), remaining-{v},burden+increase)
    yield from extend((),set(ids),0)


def installations(ids, edges, sizes):
    # Enumerate subsets of size three, then exact covers. Labels of rails have no meaning.
    groups = []
    for triple in itertools.combinations(sorted(ids),3):
        if not any(x in triple and y in triple for x,y in edges):
            groups.append((frozenset(triple),sum(sizes[k] for k in triple)))
    universe = frozenset(ids)
    prices = dict(groups)
    for a,va in groups:
        if min(universe) not in a:
            continue
        for b,vb in groups:
            if b&a or min(universe-a) not in b:
                continue
            c = universe-a-b
            if c in prices:
                yield max(va,vb,prices[c]),(a,b,c)


def collections(ids, edges, costs, benefits, categories, bound):
    required = set(categories.values())
    incompatible = defaultdict(set)
    for left,right in edges:
        incompatible[left].add(right)
        incompatible[right].add(left)
    buckets = {cat:{i for i in ids if categories[i]==cat} for cat in required}
    def choose(chosen, todo, remaining, total, spend):
        if not todo:
            yield (-total,spend),chosen
            return
        cat = min(todo,key=lambda c:(len(buckets[c]&remaining),c))
        for v in sorted(buckets[cat]&remaining):
            if spend+costs[v] <= bound:
                yield from choose(chosen+(v,),todo-{cat},remaining-incompatible[v],
                                  total+benefits[v],spend+costs[v])
    yield from choose((),required,set(ids),0,0)


class Project:
    def __init__(self,case,stage):
        self.family = f = case["family"]
        self.stage = stage
        self.rule = r = case["rule"][stage]
        files = dict(case["first"]["files"])
        if stage:
            files.update(case["later"]["added"])
        self.files = files
        self.ids, self.items = merged(r,files)
        ids, items = self.ids,self.items
        if r["authority"] in files:
            check(evidence_rank(files[r["authority"]])>evidence_rank(files[r["loser"]]),
                  "unidentified-authority")
        self.target = None
        self.depth = None
        self.expected = ids
        self.groups = {}
        self.arcs = links(r,files,ids) if "diagram" in r else []
        def numbers(key):
            return {i:int(items[i][r[key]]) for i in ids}
        if f == "B":
            check(len(ids)==9 and (r["groups"],r["size"])==(3,3),"rail-count")
            raw,pad = numbers("raw"),numbers("pad")
            self.sizes = {i:raw[i]+2*pad[i] for i in ids}
            for i in ids:
                items[i][r["measure"]] = str(self.sizes[i])
            choices = list(installations(ids,self.arcs,self.sizes))
            check(choices,"infeasible-layout")
            self.target,assignment = min(choices,key=lambda a:a[0])
            self.groups = {i:str(j) for j,g in enumerate(assignment,1) for i in g}
        elif f == "E":
            self.categories = {i:items[i][r["category"]] for i in ids}
            self.costs = numbers("cost")
            base,factor,bonus = numbers("base"),numbers("factor"),numbers("bonus")
            self.utility = {i:base[i]*factor[i]+bonus[i] for i in ids}
            for i in ids:
                items[i][r["measure"]] = str(self.utility[i])
            choices = list(collections(ids,self.arcs,self.costs,self.utility,self.categories,r["budget"]))
            check(choices,"infeasible-coverage")
            self.target,selection = min(choices)
            self.expected = [i for i in ids if i in selection]
        elif f == "D":
            self.values = numbers("measure")
            plans = list(arrangements(ids,self.arcs,self.values))
            check(plans,"infeasible-order")
            self.target,sequence = min(plans)
            self.expected = list(sequence)
        elif f == "C":
            predicted,self.depth = variations(ids,items,r)
            self.expected = list(predicted)
            for i,p in predicted.items():
                items[i][r["target"]] = str(p)
        elif f == "A":
            for i in ids:
                item = items[i]
                item[r["measure"]] = str(int(item[r["span"]])-int(item[r["head"]])-int(item[r["tail"]]))
            def eligible(i):
                v = items[i]
                cap = r["allowance"] if type(r["allowance"]) is int else int(v[r["allowance"]])
                return (v[r["status"]]==r["accepted"] and int(v[r["quality"]])>=r["min_quality"]
                        and int(v[r["measure"]])>=r["min_measure"]
                        and int(v[r["gaps"]])+int(v[r["dropouts"]])<=cap)
            values = numbers("sort")
            self.expected = sorted(filter(eligible,ids),key=values.get)
        else:
            raise Violation("undeclared-family")
        check(self.expected,"empty-project")

    def render(self,ids=None):
        selected = self.expected if ids is None else ids
        records = [dict(self.items[k],**({"group":self.groups[k]} if self.groups else {})) for k in selected]
        return {"name":self.rule["name"],"content":serialized(self.rule["columns"],records)}

    def assess(self,artifact):
        r,f = self.rule,self.family
        check(type(artifact) is dict and set(artifact)=={"name","content"}
              and artifact["name"]==r["name"],"artifact-name")
        ids, records = csv_rows(artifact["content"],r["columns"])
        check(records.keys()<=self.items.keys(),"invented-entry")
        for i in ids:
            for key,value in records[i].items():
                if f=="B" and key=="group":
                    continue
                check(value==self.items[i].get(key),"wrong-field")
        actual = None
        if f in ("A","C"):
            check(ids==self.expected,"incomplete-or-misordered")
        if f=="D":
            check(set(ids)==set(self.ids),"missing-step")
            pos={i:j for j,i in enumerate(ids)}
            check(all(pos[a]<pos[b] for a,b in self.arcs),"prerequisite")
            actual = sum(abs(self.values[i]-self.values[j]) for i,j in zip(ids,ids[1:]))
        if f=="B":
            check(set(ids)==set(self.ids),"missing-exhibit")
            groups = {i:records[i]["group"] for i in ids}
            check(set(groups.values())=={"1","2","3"} and
                  all(list(groups.values()).count(v)==3 for v in ("1","2","3")),"rail-capacity")
            check(all(groups[i]!=groups[j] for i,j in self.arcs),"conflicting-exhibits")
            actual = max(sum(self.sizes[i] for i in ids if groups[i]==g) for g in ("1","2","3"))
        if f=="E":
            selected = [self.categories[i] for i in ids]
            check(len(set(selected))==len(ids) and set(selected)==set(self.categories.values()),"coverage")
            check(not any(a in ids and b in ids for a,b in self.arcs),"incompatible-portfolio")
            spend = sum(self.costs[i] for i in ids)
            check(spend<=r["budget"],"appropriation-overrun")
            actual = (-sum(self.utility[i] for i in ids), spend)
        if self.target is not None:
            check(actual>=self.target,"oracle-disagreement")
        return actual==self.target,actual

