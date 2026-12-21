"""Two private P9 project authors. No imports from a candidate or scoring code."""
import csv
import io
import itertools
import string


def _labels(rng, n):
    ids = []
    while len(ids) < n:
        value = rng.choice(string.ascii_uppercase)+"".join(rng.choices(string.ascii_lowercase,k=3))+str(rng.randint(10,99))
        if value not in ids:
            ids.append(value)
    return ids


def _file(rng, stem, suffix):
    return stem + "_" + str(rng.randrange(10000,100000)) + "." + suffix


def _table(rng, ids, fields):
    columns = list(fields)
    rng.shuffle(columns)
    indices = list(range(len(ids)))
    rng.shuffle(indices)
    out = io.StringIO(newline="")
    w = csv.writer(out,lineterminator="\n")
    w.writerow(["id"]+columns)
    for j in indices:
        w.writerow([ids[j]]+[fields[col][j] for col in columns])
    return out.getvalue()


def _graph(rng, ids, edges):
    rows = []
    for x,y in sorted(edges):
        if rng.randrange(2):
            x,y = y,x
        rows.append(ids[x]+" -> "+ids[y])
    rng.shuffle(rows)
    return "\n".join(rows)+"\n"


def _docs(rng, current, obsolete):
    a, b = rng.sample(["minutes","print","review","memo","draft","record","briefing"], 2)
    strong = _file(rng,a,rng.choice(["txt","md"]))
    weak = _file(rng,b,rng.choice(["txt","md"]))
    p = rng.randint(2,9)
    x,y = sorted(rng.sample(range(1,29),2))
    if rng.random()<.5:
        p2 = p-1
    else:
        p2 = p
        x,y = y,x
    def note(priority,day,phrase):
        return f"Priority: {priority}\nDate: 2026-04-{day:02d}\n{phrase}.\n"
    pairs = [(strong,note(p,x,current)),(weak,note(p2,y,obsolete))]
    rng.shuffle(pairs)
    return strong,weak,dict(pairs)


def _order(rng,name,columns):
    verb = rng.choice(["Please deliver","Return","Please provide","Deliver"])
    field = rng.choice(["fields","columns"])
    return f"{verb} {name} with {field} " + ", ".join(columns[:-1]) + " and " + columns[-1] + "."


def _paragraph(rng, introduction, sentences):
    rng.shuffle(sentences)
    return introduction+" "+rng.choice([" ","\n"]).join(sentences)


def _triples():
    vertices = set(range(9))
    for pair in itertools.combinations(range(1,9),2):
        first = frozenset((0,*pair))
        later = vertices-first
        v = min(later)
        for u,w in itertools.combinations(sorted(later-{v}),2):
            second = frozenset((u,w,v))
            yield (first,second,frozenset(later-second))


THREES = tuple(_triples())


def _widths(parts, sizes):
    return max(sum(sizes[j] for j in group) for group in parts)


def _admissible(parts, edges):
    return not any(x in group and y in group for x,y in edges for group in parts)


def _best(pool, costs):
    possible = sorted((costs[j],j) for j in pool)
    if len(possible)<2 or possible[0][0]==possible[1][0]:
        return None
    return possible[0][1]


def _physical(rng):
    pairs = list(itertools.combinations(range(9),2))
    while True:
        edges = set(rng.sample(pairs,rng.randint(5,8)))
        possible = [j for j,p in enumerate(THREES) if _admissible(p,edges)]
        if len(possible)<5:
            continue
        bare = [rng.randint(100,730) for _ in range(9)]
        pads = [[rng.randint(5,95) for _ in range(9)] for _ in range(2)]
        mass = [rng.randint(20,250) for _ in range(9)]
        burdens = [_widths(p,mass) for p in THREES]
        scores = [[_widths(p,[b+2*z for b,z in zip(bare,extra)]) for p in THREES] for extra in pads]
        ix = _best(possible,scores[0])
        if ix is None or min(scores[0])>=scores[0][ix] or min(burdens[j] for j in possible)>=burdens[ix]:
            continue
        conflict = rng.choice([e for e in pairs if not _admissible(THREES[ix],[e])])
        newedges = edges|{conflict}
        new = [j for j in possible if _admissible(THREES[j],[conflict])]
        jx = _best(new,scores[1])
        if jx is None or min(scores[1])>=scores[1][jx] or min(burdens[j] for j in new)>=burdens[jx]:
            continue
        if min(scores[0][j] for j in new)>=scores[0][jx]:
            continue
        return bare,pads,mass,edges,newedges


def _exhibits(group,rng):
    ids = _labels(rng,9)
    raw = rng.choice(["width_mm","core_mm","face_mm","panel_mm"])
    pad = rng.choice(["pad_mm","border_mm","edge_mm","trim_mm"])
    weight = rng.choice(["weight_g","mass_g","load_g"])
    measure = rng.choice(["span_mm","mounted_mm","packed_mm","run_mm"])
    name = _file(rng,rng.choice(["railmap","install","mounts","gallery"]),"csv")
    main = _file(rng,rng.choice(["panels","exhibits","boards"]),"csv")
    dimensions = _file(rng,rng.choice(["guards","sleeves","padding"]),"csv")
    diagram = _file(rng,"separate","dot")
    spec = _file(rng,"clearance","spec")
    primary = rng.choice(["Minimize","Please minimize"])
    strong,weak,files = _docs(rng,f"{primary} the largest group total {measure}",
                              f"Minimize the largest group total {weight}")
    bare,pads,mass,edges,newedges = _physical(rng)
    files[main] = _table(rng,ids,{raw:bare,weight:mass})
    files[dimensions] = _table(rng,ids,{pad:pads[0]})
    files[spec] = rng.choice([f"{measure} = {raw} + 2 * {pad}\n",f"{measure} = {pad} * 2 + {raw}\n"])
    files[diagram] = _graph(rng,ids,edges)
    fields = [measure,weight,"group"]
    rng.shuffle(fields)
    columns = ["id",*fields]
    introduction = rng.choice([
        "Our touring exhibit needs a mounting list for its display rails.",
        "Prepare a rail assignment sheet for a temporary gallery.",
        "I need the installation roster for the new panel display.",
        "The workshop needs a mounting sheet for the travelling show."])
    goal = _paragraph(rng,introduction,[
        _order(rng,name,columns),
        rng.choice(["Assign every panel to one of three groups.",
                    "Assign every row to one of three groups.",
                    "Please assign every exhibit to one of three groups."]),
        rng.choice(["Each group needs exactly three entries.",
                    "Every group needs exactly three panels.",
                    "Each group needs exactly three exhibits."]),
        rng.choice(["Linked entries must be in different groups.",
                    "Linked panels must be in different groups.",
                    "Use different groups for entries linked by an arrow."]),
        "Each group represents a separate rail."])
    change = rng.choice([
        "The new mounting pads have arrived. Please revise the sheet with the replacement measurements and diagram.",
        "The mounts have changed. Use the revised diagram and the new measurements for the installation roster.",
        "Please update the mounting list. The replacement diagram and padding measurements are now binding."])
    added = {diagram:_graph(rng,ids,newedges), dimensions:_table(rng,ids,{pad:pads[1]})}
    rule = dict(name=name,columns=columns,measure=measure,authority=strong,loser=weak,
                diagram=diagram,spec=spec,tables=[main,dimensions],groups=3,size=3,
                raw=raw,pad=pad,weight=weight)
    return dict(family="B",group=group,first=dict(goal=goal,files=files),
                later=dict(change=change,added=added),rule=[dict(rule),dict(rule)])


def _options(rng, n):
    pools = [list(range(3*k,3*k+3)) for k in range(n)]
    candidates = list(itertools.product(*pools))
    pairs = [(i,j) for i,j in itertools.combinations(range(n*3),2) if i//3!=j//3]
    while True:
        cost = [rng.randint(2,26) for _ in range(3*n)]
        base = [rng.randint(4,25) for _ in range(3*n)]
        factor = [rng.randint(1,7) for _ in range(3*n)]
        bonus = [rng.randint(0,14) for _ in range(3*n)]
        edges = set(rng.sample(pairs,rng.randint(n+2,3*n)))
        scored = []
        for case in candidates:
            price = sum(cost[j] for j in case)
            merit = sum(base[j]*factor[j]+bonus[j] for j in case)
            allowed = not any((x,y) in edges for x,y in itertools.combinations(case,2))
            scored.append((merit,-price,allowed,case))
        legal = sorted([t for t in scored if t[2]],reverse=True)
        if len(legal)<10:
            continue
        best = legal[0][0]
        frontier = []
        for bound in sorted({-v[1] for v in legal}):
            ok = [t for t in legal if -t[1]<=bound]
            if len(ok)<3 or ok[0][:2]==ok[1][:2] or ok[0][0]>=best:
                continue
            if max(t[0] for t in scored if -t[1]<=bound)<=ok[0][0]:
                continue
            if not frontier or ok[0][0]>frontier[-1][1][0]:
                frontier.append((bound,ok[0]))
        if len(frontier)<2:
            continue
        (new,after),(old,before) = sorted(rng.sample(frontier,2))
        if -before[1]<=new:
            continue
        return cost,base,factor,bonus,edges,old,new,-legal[0][1]


def _dossier(group,rng):
    n = rng.choice([4,5])
    ids = _labels(rng,3*n)
    labels = rng.sample(["garnet","pearl","flint","opal","agate","onyx","jade","slate","quartz"],n)
    categories = [value for value in labels for _ in range(3)]
    category = rng.choice(["topic","strand","module","theme","section"])
    cost = rng.choice(["pages","lines","space","ink"])
    base = rng.choice(["examples","cases","lessons"])
    factor = rng.choice(["reach","depth","clarity"])
    bonus = rng.choice(["extension","practice","hints"])
    measure = rng.choice(["value","benefit","merit","utility"])
    name = _file(rng,rng.choice(["edition","portfolio","shortlist","reader"]),"csv")
    index = _file(rng,rng.choice(["catalog","outline","inventory"]),"csv")
    survey = _file(rng,rng.choice(["workshop","feedback","ratings"]),"csv")
    diagram = _file(rng,"overlap","dot")
    spec = _file(rng,"assessment","spec")
    costs,bases,factors,bonuses,edges,budget,revised,excess = _options(rng,n)
    ceiling = rng.choice(["The total {c} cannot exceed {b}","The upper limit on total {c} is {b}",
                          "Keep total {c} at most {b}"])
    strong,weak,files = _docs(rng,ceiling.format(c=cost,b=budget),ceiling.format(c=cost,b=excess))
    files[index] = _table(rng,ids,{category:categories,cost:costs})
    files[survey] = _table(rng,ids,{base:bases,factor:factors,bonus:bonuses})
    files[diagram] = _graph(rng,ids,edges)
    files[spec] = rng.choice([f"{measure} = {base} * {factor} + {bonus}\n",
                              f"{measure} = {bonus} + {factor} * {base}\n"])
    columns = [category,cost,measure]
    rng.shuffle(columns)
    columns.insert(0,"id")
    introduction = rng.choice([
        "Prepare a worked-example portfolio for our evening workshop.",
        "Our workshop editor needs a shortlist of teaching cards for a compact handbook.",
        "Please assemble a selection of illustrated exercises for a study booklet.",
        "The editors need a list of examples for a revised practice reader."])
    goal = _paragraph(rng,introduction,[
        _order(rng,name,columns),
        rng.choice([f"Choose one per {category}.",f"Return one per {category}.",
                    f"Select exactly one entry per {category}."]),
        rng.choice(["Linked entries cannot both be selected.",
                    "Two entries linked by an arrow cannot both be selected.",
                    "Linked items cannot both be selected."]),
        rng.choice([f"Maximize total {measure}, then minimize total {cost}.",
                    f"Please maximize total {measure}, then minimize total {cost}."])])
    change = rng.choice([
        f"The new upper limit on total {cost} is {revised}. Please revise the portfolio.",
        f"The publication allowance has changed. The total {cost} cannot exceed {revised}.",
        f"Please update the selection. Keep total {cost} at most {revised}."])
    rule = dict(name=name,columns=columns,measure=measure,authority=strong,loser=weak,diagram=diagram,
                spec=spec,tables=[index,survey],category=category,cost=cost,budget=budget,
                base=base,factor=factor,bonus=bonus)
    return dict(family="E",group=group,first=dict(goal=goal,files=files),
                later=dict(change=change,added={}),rule=[dict(rule),dict(rule,budget=revised)])


def make(family,group,rng):
    return {"B":_exhibits,"E":_dossier}[family](group,rng)

