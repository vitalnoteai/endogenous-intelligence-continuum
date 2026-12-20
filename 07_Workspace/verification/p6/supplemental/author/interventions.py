"""Hidden mechanical intervention laws. Retired-sample replay only."""
from pathlib import Path
import sys
from copy import deepcopy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from graphs import BODIES

STAGES=('evidence','memory','representation','search','execution')
LAWS={
    'evidence':('port_exchange','next_frame','backward_frame','offset_links','shift_primary'),
    'memory':('cache_plus_1','cache_plus_3','cache_plus_5','cache_plus_7','cache_plus_11'),
    'representation':('reversed_paths','reverse_origins','offset_destination','negative_index','origin_delay'),
    'search':('negated_totals','reversed_totals','extra_left','extra_right','negative_right'),
    'execution':('wrong_comparator','forced_left','forced_right','suppressed_choice','wrong_comparator'),
}


def check(ok,reason):
    if not ok:
        raise ValueError(reason)


def paths(g,p):
    ends=[]
    for edge in g['links']:
        route=list(range(len(edge)))
        for _ in range(p['hop']):
            route=[edge[j] for j in route]
        ends.append(route)
    return ends


def totals(g,p,paths):
    agg={'sum':sum,'min':min,'max':max}[p['reduce']]
    score=[]
    for reach in paths:
        terms=[]
        for i,j in enumerate(reach):
            x=g['values'][i][p['a']]
            y=g['values'][j][p['b']]
            terms.append({'abs':abs(x-y),'mul':x*y,'sub':x-y,'lt':int(x<y),'eq':int(x==y)}[p['op']])
        score.append(agg(terms))
    return score


def winner(score):
    return None if score[0]==score[1] else int(score[1]>score[0])


def nominal(stage,source,slot,t):
    if stage=='evidence':
        return source
    if stage=='memory':
        return BODIES[slot]
    if stage=='representation':
        return paths(t['evidence'],t['memory'])
    if stage=='search':
        return totals(t['evidence'],t['memory'],t['representation'])
    if stage=='execution':
        return winner(t['search'])
    raise ValueError('Unknown stage')


def mutate(stage,law,value,slot):
    check(law in LAWS[stage],'Wrong mechanism')
    if stage=='evidence':
        v=deepcopy(value)
        if law=='port_exchange':
            v['links'].reverse()
        if law=='next_frame':
            v['values']=v['values'][1:]+v['values'][:1]
        if law=='backward_frame':
            v['values'].reverse()
        if law=='offset_links':
            v['links']=[[(i+1)%len(edge) for i in edge] for edge in v['links']]
        if law=='shift_primary':
            v['links'][0]=v['links'][0][1:]+v['links'][0][:1]
        return v
    if stage=='memory':
        return BODIES[(slot+int(law.rsplit('_',1)[1]))%len(BODIES)]
    if stage=='representation':
        if law=='reversed_paths':
            return value[::-1]
        if law=='reverse_origins':
            return [v[::-1] for v in value]
        if law=='offset_destination':
            return [[(i+2)%len(v) for i in v] for v in value]
        if law=='negative_index':
            return [[len(v)-1-i for i in v] for v in value]
        if law=='origin_delay':
            return [v[-1:]+v[:-1] for v in value]
    if stage=='search':
        a,b=value
        return {'negated_totals':[-a,-b],'reversed_totals':[b,a],'extra_left':[a+17,b],
                'extra_right':[a,b+13],'negative_right':[a,-b]}[law]
    if stage=='execution':
        if law=='wrong_comparator':
            return None if value is None else 1-value
        return {'forced_left':0,'forced_right':1,'suppressed_choice':None}[law]
    raise ValueError('Unregistered mutation')


def apply(sample,slot,faults,bypass=(),lane=0,source=None):
    """Rebuild all five stages from the input, with selected defect sites bypassed.

    faults is the key's mutations dictionary. Lane 3 has a separate clean path.
    When public source is null, only the examiner can supply the original physical graph.
    """
    check(type(slot) is int and 0<=slot<len(BODIES) and lane in range(4),'Bad slot or lane')
    check(set(faults)<=set(STAGES) and set(bypass)<=set(STAGES),'Unknown intervention')
    raw=sample['source'] if source is None else source
    check(raw is not None,'Unavailable physical history')
    t={}
    for stage in STAGES:
        v=nominal(stage,raw,slot,t)
        if lane<3 and stage in faults and stage not in bypass:
            v=mutate(stage,faults[stage],v,slot)
        t[stage]=v
    return t


def difference(expected,observed,path=()):
    if type(expected) is not type(observed):
        return list(path),expected,observed
    if isinstance(expected,dict):
        check(set(expected)==set(observed),'Malformed trace')
        for key in sorted(expected):
            if expected[key]!=observed[key]:
                return difference(expected[key],observed[key],path+(key,))
    elif isinstance(expected,list):
        check(len(expected)==len(observed),'Malformed trace')
        for i,(x,y) in enumerate(zip(expected,observed,strict=True)):
            if x!=y:
                return difference(x,y,path+(i,))
    elif expected!=observed:
        return list(path),expected,observed
    return None


def findings(sample,slot):
    result=[]
    check(sample['source'] is not None,'Trusted source required')
    t=sample['trace']
    for stage in STAGES:
        v=nominal(stage,sample['source'],slot,t)
        delta=difference(v,t[stage])
        if delta is not None:
            path,expected,observed=delta
            result.append(dict(stage=stage,path=path,expected=expected,observed=observed))
    return result


def replay(case,key,bypass=()):
    check(case['id']==key['id'],'Case identity')
    return [apply(sample,case['slot'],key['mutations'],bypass,lane,source=raw)
            for lane,(sample,raw) in enumerate(zip(case['samples'],key['clean_sources'],strict=True))]
