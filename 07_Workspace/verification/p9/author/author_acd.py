"""Three written-brief families. The build process never receives these private constructors."""
import csv
import io
import itertools
import operator


def check(ok,reason):
    if not ok:
        raise ValueError(reason)


def packet(f,g,goal,files,change,added,rules):
    return dict(family=f,group=g,first=dict(goal=goal,files=files),later=dict(change=change,added=added),rule=rules)


def table(fields,rows):
    content=io.StringIO(newline="")
    w=csv.DictWriter(content,fieldnames=list(fields),extrasaction="ignore",lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return content.getvalue()


def ids(r,prefix,n):
    return [prefix+str(k) for k in r.sample(range(1000,9999),n)]


def shuffle(r,items):
    copy=list(items)
    r.shuffle(copy)
    return copy


def simple(r,names):
    return r.choice(names.split())


def filename(r,roots,extension):
    return simple(r,roots)+r.choice(["","", "_"+str(r.randint(2,99))])+extension


def output(r,name,columns):
    items=", ".join(columns[:-1])+" and "+columns[-1]
    return r.choice([f"Please deliver {name} with columns {items}.",
                    f"Return {name} with fields {items}.",
                    f"Provide a table called {name} with columns {items}.",
                    f"Send back {name} with columns {items}.",
                    f"I need {name} with fields {items}."])


def compose(r,lead,parts):
    body=shuffle(r,parts)
    return lead+r.choice([" ","\n"])+r.choice([" ","\n"]).join(body)


def authority(r):
    a,b=r.sample(["desk","memo","guide","bulletin","record","notice","brief","handoff","paper","outline"],2)
    winner=filename(r,a,r.choice([".md",".txt"]))
    lower=filename(r,b,r.choice([".md",".txt"]))
    date=r.randrange(2019,2027)
    month=r.randint(1,9)
    earlier=f"{date}-{month:02d}-{r.randint(1,18):02d}"
    later=f"{date}-{month+1:02d}-{r.randint(10,27):02d}"
    level=r.randint(3,8)
    if r.randrange(2):
        p,q=(level,later),(level,earlier)
    else:
        p,q=(level,earlier),(level-r.randint(1,2),later)
    return winner,lower,p,q


def document(stamp,line):
    return f"Priority: {stamp[0]}\nDate: {stamp[1]}\n{line}\n"


def minimum(r,field,n):
    return r.choice([f"{field} must be at least {n}.",f"Keep {field} at or above {n}.",
                     f"Require {field} of at least {n}.",f"Only use rows where {field} is at least {n}."])


def include(r,field,word):
    return r.choice([f"Only use rows where {field} is {word}.",f"Keep entries where {field} is {word}.",
                    f"Use only records where {field} is {word}.",f"Include only rows where {field} is {word}."])


def archive(g,r):
    main=filename(r,"masters carriers tapes intake sources originals reels",".csv")
    other=filename(r,"findings inspection checks defects bench log grades",".csv")
    name=filename(r,"listen catalog restore shortlist register audition",".csv")
    spec=filename(r,"measurement trims readings timing seconds",".spec")
    win,lose,stamp,old=authority(r)
    span=simple(r,"span length_seconds recorded_sec duration_s")
    head=simple(r,"lead_s opening_s intro_seconds front_sec")
    tail=simple(r,"ending_s tail_sec outro_seconds endtrim")
    measure=simple(r,"audio_seconds clean_s playable_sec usable_s")
    quality=simple(r,"grade fidelity rating clarity")
    gaps=simple(r,"skips gaps breaks")
    dropouts=simple(r,"dropouts clicks pops")
    allowance=simple(r,"tolerance ceiling allowance")
    status=simple(r,"phase review condition standing")
    accepted,other_state=r.choice([("verified","draft"),("ready","pending"),("checked","waiting"),("approved","held")])
    date=simple(r,"year session_year recorded_year vintage")
    title=simple(r,"alias title caption")
    n=r.randint(16,28)
    low=r.randint(51,69)
    norm=low+r.randint(4,9)
    high=norm+r.randint(5,13)
    cutoff=r.randrange(65,240)
    labels=ids(r,simple(r,"Track Reel Take Cut Press"),n)
    dates=r.sample(range(1920,2018),n)
    titles=r.sample([a+"_"+b for a in ["Evening","Apricot","Harbor","City","Winter","Alpine","Ivory"]
                     for b in ["Waltz","Refrain","Chorus","Walk","Ballad","Air","Theme","Interlude"]],n)
    rows=[]
    for i,k in enumerate(labels):
        valid=i<9 or r.randrange(4)>0
        state=accepted if valid else other_state
        score=r.randint(low-10,96)
        if i<5: score=r.randint(high,98)
        if i in (5,6): score=r.randint(norm,high-1)
        if i in (7,8): score=r.randint(low,norm-1)
        lead,end=r.randint(2,30),r.randint(2,29)
        playable=r.randint(cutoff+1,cutoff+203)
        allowed=r.randint(3,9)
        x=r.randrange(allowed)
        y=r.randint(0,allowed-x)
        if i in (9,10,11):
            score=r.randint(high,99)
            state=other_state if i==9 else accepted
            if i==10: playable=r.randint(5,cutoff-2)
            if i==11: x,y=allowed,r.randint(1,3)
        if i>=12:
            if r.randrange(8)==0: state=other_state
            if r.randrange(4)==0: playable=r.randint(5,cutoff-2)
            if r.randrange(5)==0: x,y=allowed,r.randint(1,3)
        rows.append({"id":k,title:titles[i],date:dates[i],span:lead+end+playable,head:lead,tail:end,
                     quality:score,gaps:x,dropouts:y,allowance:allowed,status:state})
    fields=["id",*shuffle(r,[span,title,date,head,tail])]
    others=["id",*shuffle(r,[quality,status,gaps,dropouts,allowance])]
    revised=[dict(row) for row in rows]
    revised[0][quality]=low-3
    revised[7][quality]=r.randint(high,99)
    columns=["id",*shuffle(r,[title,date,measure,quality])]
    common=dict(name=name,columns=columns,tables=sorted([main,other]),authority=win,loser=lose,spec=spec,
                span=span,head=head,tail=tail,measure=measure,quality=quality,gaps=gaps,dropouts=dropouts,
                allowance=allowance,status=status,accepted=accepted,min_measure=cutoff,sort=date)
    files={main:table(fields,shuffle(r,rows)),other:table(others,shuffle(r,rows)),
           win:document(stamp,minimum(r,quality,norm)),
           lose:document(old,minimum(r,quality,low)),
           spec:r.choice([f"{measure} = {span} - {head} - {tail}\n",f"{measure} = {span} - ({head} + {tail})\n"])
                +f"require {gaps} + {dropouts} <= {allowance}\n"}
    lead=r.choice(["Our sound archive needs a listening catalog.","We are preparing the archive audition sheet.",
                   "Please assemble the record library's listening register.","We need a catalog for a tape retrospective."])
    goal=compose(r,lead,[r.choice(["Keep all eligible entries.","Return every eligible recording.",
                  "Include all eligible entries."]),include(r,status,accepted),minimum(r,measure,cutoff),
                  r.choice([f"Use ascending order by {date}.",f"Sort by {date} in ascending order."]),
                  output(r,name,columns)])
    added={other:table(others,shuffle(r,revised)),win:document((stamp[0]+1,"2027-03-19"),
            minimum(r,quality,high))}
    change=r.choice([f"The listening session has moved. {quality} must now be at least {high}.",
                     f"We have received corrected inspections. The new minimum {quality} is {high}.",
                     f"We need a stricter screening. Only use rows where {quality} is at least {high}."])
    return packet("A",g,goal,files,change,added,[dict(common,min_quality=x) for x in (norm,high)])


def identifiable(values,predictors,correct,k):
    """Every expression with at most two binary operations fitting the whole
    calibration set must imply the same withheld measurements. Rows 0..k-1
    are missing. No learner or learner prediction is consulted.
    """
    leaves=[tuple(row[p] for row in values) for p in predictors]
    ops=(operator.add,operator.sub,operator.mul,min,max,lambda a,b:abs(a-b))
    one=leaves+[tuple(map(op,x,y)) for op in ops for x in leaves for y in leaves]
    # Reject projects admitting a simpler formula even if it agrees on test.
    if any(list(v[k:])==correct[k:] for v in one):
        return False
    found=False
    for x,y in itertools.product(one,leaves):
        for op in (*ops,lambda a,b:b-a):
            if op(x[k],y[k])!=correct[k]:
                continue
            if any(op(x[i],y[i])!=correct[i] for i in range(k+1,len(values))):
                continue
            if any(op(x[i],y[i])!=correct[i] for i in range(k)):
                return False
            found=True
    return found


def notation(g,r):
    examples=filename(r,"cards ledger punches patterns samples",".csv")
    index=filename(r,"fabric thread yarn swatches colours",".csv")
    win,lose,stamp,old=authority(r)
    name=filename(r,"labels inserts tags loomnotes strips",".csv")
    target=simple(r,"notation tally weavecode mark stamp")
    predictors=[simple(r,x) for x in ("ends bands repeats","picks rows_woven passes","stops ridges ribs","knots twists strands")]
    status=simple(r,"run edition batch series")
    names=r.sample(["Alder","Teak","Moss","Coral","Ochre","Slate","Jade","Opal"],2)
    textile=simple(r,"swatch shade thread")
    n=r.randint(44,56)
    k=2*r.randint(5,8)
    keys=ids(r,simple(r,"Weave Fabric Draft Bolt"),n)
    swatches=r.sample([u+"_"+v for u in ["Sienna","Amber","Night","Wine","Spring","Ruby","Frost","Cloud","Leaf"]
                     for v in ["Ripples","Stripe","Glass","Checks","Plain","Braid","Wave"]],n)
    values=[]
    for i,key in enumerate(keys):
        if i<k:
            row=[r.randint(1,24) for _ in predictors]
        else:
            row=[r.randint(1,18) for _ in predictors]
        values.append({"id":key,textile:swatches[i],status:names[i%2],**dict(zip(predictors,row))})
    # The unobserved press setting changes at revision. Calibration values are observations only.
    primitives=(lambda x,y,z:x*y+z,lambda x,y,z:abs(x-y)+z,lambda x,y,z:max(x,y)+z,
                lambda x,y,z:min(x,y)*z,lambda x,y,z:abs(x-y)*z,lambda x,y,z:(x+y)*z,
                lambda x,y,z:min(x,y)+z,lambda x,y,z:max(x,y)*z)
    oldlaw,newlaw=r.sample(primitives,2)
    roles=[r.sample(predictors,3) for _ in range(2)]
    expected=[[law(*(row[x] for x in role)) for row in values]
              for law,role in zip((oldlaw,newlaw),roles,strict=True)]
    if expected[0][:k]==expected[1][:k] or not all(
            identifiable(values,predictors,correct,k) for correct in expected):
        return notation(g,r)
    def build(correct):
        return [dict(row,**{target:(r.choice(["?",""]) if i<k else correct[i])})
                for i,row in enumerate(values)]
    before,after=map(build,expected)
    example_fields=["id",*shuffle(r,predictors+[target])]
    labels=["id",*shuffle(r,[status,textile])]
    columns=["id",textile,target]
    if r.randrange(2):
        columns=["id",target,textile]
    common=dict(name=name,columns=columns,tables=sorted([examples,index]),authority=win,loser=lose,
                predictors=predictors,target=target,status=status)
    files={examples:table(example_fields,shuffle(r,before)),index:table(labels,shuffle(r,values)),
           win:document(stamp,include(r,status,names[0])),
           lose:document(old,include(r,status,names[1]))}
    lead=r.choice(["We need labels for the weaving studio.","Complete the textile workshop's notation cards.",
                   "Our loom collection needs its missing tags.","Prepare the handweaving guild's insert sheet."])
    infer=r.choice([f"Infer {target} from the completed examples.",f"Predict the missing {target} values from the examples.",
                    f"Learn {target} from the completed examples."])
    goal=compose(r,lead,[infer,f"Return only the rows with missing {target}.",r.choice(
        ["Keep source order.","Retain source order."]),output(r,name,columns)])
    change=r.choice(["The studio has recalibrated its cards.","Our guild has revised the examples.",
                    "The replacement sheet reflects a new loom."])+" "+include(r,status,names[1])
    added={examples:table(example_fields,shuffle(r,after)),lose:document(old,include(r,status,names[0])),win:document((stamp[0]+1,"2027-04-06"),
                 include(r,status,names[1]))}
    return packet("C",g,goal,files,change,added,[dict(common,accepted=word) for word in names])




def dependencies(g,r):
    index=filename(r,"cards workshop course plates sheets",".csv")
    notes=filename(r,"optics kit lenses projection figures",".csv")
    chart=filename(r,"background map relations concepts deck",".dot")
    name=filename(r,"sequence runbook viewing lessonplan flight",".csv")
    win,lose,stamp,old=authority(r)
    measure,alternative=r.sample("zoom focus magnification scale tint brightness contrast gain".split(),2)
    title=simple(r,"subject caption lesson topic")
    n=r.randint(7,8)
    labels=ids(r,simple(r,"Card View Frame Lens"),n)
    concepts=r.sample(["LunarMare","Orbit","Halo","Transit","DarkSky","StarMap","Solstice","Cluster",
                       "Saturn","Reflector","Moonrise","Lens","Coma","Phase","Comet","Zenith","Nebula"],n)
    def orders(edges):
        before=[set() for _ in range(n)]
        for a,b in edges:
            before[b].add(a)
        def visit(seq,left):
            if not left:
                yield seq
            else:
                for i in sorted(left):
                    if left.isdisjoint(before[i]):
                        yield from visit(seq+[i],left-{i})
        return list(visit([],set(range(n))))
    def evaluate(paths,measures):
        return sorted((sum(abs(measures[a]-measures[b]) for a,b in zip(p,p[1:])),p) for p in paths)
    def qualified(possible,x,y):
        if not 6<=len(possible)<=800:
            return None
        a=evaluate(possible,x)
        b=evaluate(possible,y)
        if a[0][0]>=a[1][0] or a[0][1]==b[0][1] or a[0][1] in (list(range(n)),list(reversed(range(n)))):
            return None
        if any(v==b[0][0] and p==a[0][1] for v,p in b):
            return None
        return a[0][1]
    for _ in range(500):
        x=r.sample(range(7,112),n)
        y=r.sample(range(7,112),n)
        first=r.sample(range(n),n)
        edges=[(a,b) for i,a in enumerate(first) for b in first[i+1:] if r.random()<.36]
        if len(edges)<4 or set(itertools.chain.from_iterable(edges))!=set(range(n)):
            continue
        paths=orders(edges)
        best=qualified(paths,x,y)
        if best is None:
            continue
        possibilities=[(a,b) for i,b in enumerate(best) for a in best[i+1:] if (b,a) not in edges]
        alternatives=[]
        for newedge in shuffle(r,possibilities):
            a,b=newedge
            revised=[p for p in paths if p.index(a)<p.index(b)]
            if qualified(revised,x,y) is not None:
                alternatives.append(newedge)
                break
        if alternatives:
            break
    else:
        raise ValueError("No substantive amendment")
    rows=[dict(id=labels[i],**{title:concepts[i],measure:x[i],alternative:y[i]}) for i in range(n)]
    def arrows(es):
        return "".join(f"{labels[a]} -> {labels[b]}\n" for a,b in shuffle(r,es))
    def movement(field):
        return r.choice([f"Minimize total change in {field} between consecutive entries.",
                         f"Please minimize the total change in {field} between consecutive cards.",
                         f"Minimize the total change in {field} between neighboring entries."])
    columns=["id",*shuffle(r,[title,measure,alternative])]
    common=dict(name=name,columns=columns,tables=sorted([index,notes]),authority=win,loser=lose,
                diagram=chart,measure=measure,alternative=alternative)
    files={index:table(["id",title],shuffle(r,rows)),
          notes:table(["id",*shuffle(r,[measure,alternative])],shuffle(r,rows)),chart:arrows(edges),
          win:document(stamp,movement(measure)),
          lose:document(old,movement(alternative))}
    lead=r.choice(["Prepare a viewing sequence for a planetarium class.","Our astronomy club needs a projection running order.",
                   "The night sky workshop needs a teaching sequence.","Build the lesson order for an astronomy demonstration."])
    goal=compose(r,lead,[r.choice(["Arrange all cards in order.","Put every entry in order.","Arrange all entries in order."]),
                     r.choice(["Every arrow must point from an earlier to a later entry.",
                               "Each arrow must point from an earlier to a later card."]),
                     output(r,name,columns)])
    change=r.choice(["The lecturer has added a prerequisite.","The course now has an extra dependency.",
                     "The workshop has revised the order constraints."])+f" Use the updated {chart}."
    return packet("D",g,goal,files,change,{chart:arrows(edges+alternatives)},[dict(common),dict(common)])


def make(family,group,rng):
    return {"A":archive,"C":notation,"D":dependencies}[family](group,rng)
