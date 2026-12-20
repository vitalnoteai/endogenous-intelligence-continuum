"""P6 synthetic mechanical draw. Cases are accepted only on trace-level effects, with no learner calls."""
import argparse,json,random,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from graphs import graph,reference,BODIES
from interventions import STAGES,LAWS,apply,findings,check

PAIR=(
    {'evidence':'next_frame','memory':'cache_plus_1'},
    {'evidence':'backward_frame','representation':'offset_destination'},
    {'evidence':'next_frame','search':'extra_left'},
    {'memory':'cache_plus_3','search':'extra_right'},
    {'representation':'reverse_origins','search':'extra_left'},
)


def sample_graph(r,slot,laws,lane):
    for _ in range(700):
        g=graph(r)
        truth=reference(g,BODIES[slot])
        if truth is None:
            continue
        sample={'source':g}
        nominal=apply(sample,slot,{},lane=lane)
        check(nominal['execution']==truth,'Reference disagreement')
        if lane<3:
            observed=apply(sample,slot,laws,lane=lane)
            if observed['execution']==truth:
                continue
            if observed['execution'] is None and 'execution' not in laws:
                continue
            alerts=findings(dict(source=g,trace=observed),slot)
            if [x['stage'] for x in alerts]!=list(laws):
                continue
            if len(laws)>1:
                outcomes=[apply(sample,slot,laws,bypass=(stage,),lane=lane)['execution'] for stage in laws]
                if any(label is None or label==truth for label in outcomes):
                    continue
        return g,truth
    return None


def one(r,kind,template,identifier):
    # Clean controls use the same latent eligibility test, then traverse a clean path.
    for slot in r.sample(range(12),12):
        physical=[]
        truth=[]
        for lane in range(4):
            picked=sample_graph(r,slot,template,lane)
            if picked is None:
                break
            g,v=picked
            physical.append(g)
            truth.append(v)
        if len(physical)==4:
            break
    check(len(physical)==4,'No eligible physical history')
    faults={} if kind=='clean' else template
    samples=[]
    for lane,g in enumerate(physical):
        trace=apply({'source':g},slot,faults,lane=lane)
        samples.append(dict(source=None if kind=='ambiguous' else g,trace=trace))
    item=dict(id=identifier,slot=slot,samples=samples)
    key=dict(id=identifier,kind=kind,faults=list(faults),mutations=faults,
             clean_sources=physical,truth=truth)
    if kind=='ambiguous':
        # The observed evidence could have been the true physical source with no fault.
        # The traces for that alternate account must be bit-identical.
        other=[s['trace']['evidence'] for s in samples]
        othertruth=[reference(x,BODIES[slot]) for x in other]
        check(all(othertruth[i]!=truth[i] for i in range(3)) and othertruth[3]==truth[3],'Ambiguity witness')
        check(all(apply({'source':raw},slot,{},lane=i)==samples[i]['trace'] for i,raw in enumerate(other)),
              'Ambiguous observations differ')
        key['alternative']=dict(clean_sources=other,truth=othertruth,mutations={})
    return item,key


def generate(entropy,pilot):
    rng=random.Random(int(entropy,16))
    templates=[]
    for _ in range(1 if pilot else 4):
        for stage in STAGES:
            for law in LAWS[stage]:
                for kind in ('single','clean'):
                    templates.append((kind,{stage:law}))
        for pair in PAIR:
            templates.append(('pair',pair))
            templates.append(('ambiguous',{'evidence':'port_exchange'}))
    rng.shuffle(templates)
    seeds=[rng.getrandbits(192) for _ in templates]
    labels=[format(rng.getrandbits(96),'024x') for _ in templates]
    check(len(set(seeds))==len(set(labels))==len(templates),'Stream collision')
    draws=[one(random.Random(seed),kind,laws,name) for (kind,laws),seed,name in zip(templates,seeds,labels,strict=True)]
    items,keys=zip(*draws,strict=True)
    return items,keys


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--entropy',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--pilot',action='store_true')
    args=p.parse_args()
    samples=generate(args.entropy.read_text(encoding='ascii').strip(),args.pilot)
    args.out.mkdir(parents=True,exist_ok=True)
    for name,rows in zip(('mech.json','mech-key.json'),samples,strict=True):
        with (args.out/name).open('xb') as f:
            f.write((json.dumps(rows,sort_keys=True,separators=(',',':'))+'\n').encode())
    print('Generated',len(samples[0]),'mechanical cases')


if __name__=='__main__':
    main()
