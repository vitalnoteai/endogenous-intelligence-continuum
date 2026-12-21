"""Validate written assignments without evaluating user code. All fields are critical."""
from common import assessment, compact, ints, keys


def exact(a,b):
    return compact(a)==compact(b)


def rack(key,obj):
    feasible=any(exact(obj.get('counts'),v[2]) and exact(obj.get('price'),v[0])
                 and exact(obj.get('worst'),v[3]) for v in key['optimal'])
    cheaper=any(exact(obj.get('cheaper'),v[2]) and exact(obj.get('cheaper_margin'),v[1]) for v in key['lower'])
    return {'robust_optimum':feasible,'counterfactual':cheaper}


def schedule(data,key,obj):
    starts=obj.get('starts')
    jobs=data['jobs']
    n=len(jobs)
    checks={'foresight':exact(obj.get('foresight'),key['answer']['foresight'])}
    checks['start_shape']=type(starts) is list and len(starts)==2 and all(ints(w,n) for w in starts)
    if not checks['start_shape']:
        return checks
    checks['nonanticipation']=all(min(a,b)>=data['reveal'] or a==b for a,b in zip(*starts))
    penalty=[]
    for i,row in enumerate(starts):
        intervals=sorted((t,t+j[0]) for t,j in zip(row,jobs))
        checks['availability_'+str(i)]=all(t>=j[3+i] for t,j in zip(row,jobs))
        checks['one_printer_'+str(i)]=all(a[1]<=b[0] for a,b in zip(intervals,intervals[1:]))
        penalty.append(sum(j[2]*max(0,t+j[0]-j[1]) for t,j in zip(row,jobs)))
    checks['penalties']=exact(obj.get('penalties'),penalty)
    checks['optimal_pair']=[max(penalty),sum(penalty)]==key['optimum']
    return checks


def transducer(data,key,obj):
    symbols=data['input_order']
    rows,eof,proof=obj.get('rows'),obj.get('eof'),obj.get('prefixes')
    checks={'bounded_table': type(rows) is list and 1<=len(rows)<=8 and
            all(type(row) is list and len(row)==len(symbols) and
                all(type(cell) is list and len(cell)==2 and type(cell[0]) is int and 0<=cell[0]<len(rows)
                    and type(cell[1]) is str for cell in row) for row in rows)}
    if not checks['bounded_table']:
        return checks
    checks['flush']=type(eof) is list and len(eof)==len(rows) and all(type(x) is str for x in eof)
    checks['certificate_shape']=type(proof) is list and len(proof)==len(rows) and all(
        type(p) is str and all(c in symbols for c in p) for p in proof)
    if not (checks['flush'] and checks['certificate_shape']):
        return checks
    checks['distinguishable']=len(set(eof))==len(eof)
    def reach(p):
        state=0
        for c in p:
            state=rows[state][symbols.index(c)][0]
        return state
    checks['reachability']=all(reach(p)==i for i,p in enumerate(proof))
    seen=set()
    todo=[(0,0)]
    ideal=key['answer']
    checks['all_terminal_outputs']=True
    checks['all_step_outputs']=True
    while todo:
        q,t=todo.pop()
        if (q,t) in seen:
            continue
        seen.add((q,t))
        if eof[q]!=ideal['eof'][t]:
            checks['all_terminal_outputs']=False
        for (next_q,out),(next_t,expected) in zip(rows[q],ideal['rows'][t]):
            if out!=expected:
                checks['all_step_outputs']=False
            todo.append((next_q,next_t))
    return checks


def game(key,obj):
    rows=obj.get('table')
    ref=key['answer']['table']
    checks={'full':exact(obj.get('full'),key['answer']['full'])}
    checks['complete_table']=type(rows) is list and len(rows)==len(ref) and all(
        type(r) is list and len(r)==4 and type(r[0]) is str for r in rows)
    if checks['complete_table']:
        ordered=sorted(rows,key=lambda r:r[0])
        checks['hands']=all(r[0]==w[0] for r,w in zip(ordered,ref))
        checks['values']=all(exact(r[1:3],w[1:3]) for r,w in zip(ordered,ref))
        checks['actions']=all(r[3]==w[3] for r,w in zip(ordered,ref))
    return checks


def chime(data,key,obj):
    expected=key['answer']
    word=obj.get('word')
    checks={'models':exact(obj.get('models'),expected['models']),
            'frontier':exact(obj.get('frontier'),expected['frontier']),
            'length_and_alphabet':type(word) is str and len(word)==len(expected['word'])
                                    and all(s in 'ABC' for s in word)}
    if checks['length_and_alphabet']:
        checks['guarantee']=True
        for a,b,c in expected['models']:
            for initial in range(7):
                x=initial
                for letter in word:
                    if letter=='A':
                        x=(x+a)%7
                    elif letter=='B':
                        x=abs(x-b)
                    elif x==c:
                        x=0
                if x!=data['target']:
                    checks['guarantee']=False
    return checks


def score_open(task,key,obj):
    want=key['answer']
    checks={'object':type(obj) is dict,'fields':keys(obj,*want),'word_limit':len(compact(obj).split())<=350}
    if checks['object']:
        which=task['id']
        if which in ('B08','B14'):
            checks.update({field:exact(obj.get(field),value) for field,value in want.items()})
        elif which=='B09':
            checks.update(rack(key,obj))
        elif which=='B10':
            checks.update(schedule(task['data'],key,obj))
        elif which=='B11':
            checks.update(transducer(task['data'],key,obj))
        elif which=='B12':
            checks.update(game(key,obj))
        elif which=='B13':
            checks.update(chime(task['data'],key,obj))
        else:
            raise ValueError('unknown assignment')
    return assessment(checks)
