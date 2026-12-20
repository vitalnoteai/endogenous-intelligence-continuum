"""Custodian replay of saved policies, independent of the system under test."""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import sys
import zlib

HERE=Path(__file__).resolve().parent
MANIFEST='69f4cd3b69f58081d0453ffc8a9fcac1057e2b0054bba4850c3ed522428da305'
RAW='2396e6222189b47b5ba6fdd182af49b63d8be9b7bbd42172b6a733faf9bc7f9f'
POLICIES='7ab2faf5a4c2685c467d7522f115f71297fc3776303fc8282357760d34d71327'
DECISIONS='710eb215d764f250531c6b5b986c1f91bde4f3a4a98c55a2191162114ea35191'
SCORES='9488a3099df8f82902c3eabb88bb731035d1bb6ac4b53df814192b8de5e10003'


def require(v,why):
    if not v:
        raise ValueError(why)


def checked(path,h):
    raw=path.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==h,'Changed file '+path.name)
    return raw


def check_group(g,losses,tree,answers,row):
    sensors=g['sensors']
    states=tuple(range(12))
    require(len(sensors)==8 and len(losses)==len(answers)==12,'Wrong dimensions')
    require(all(len(t)==12 and all(b in (0,1) for b in t) and 3<=sum(t)<=9 for t in sensors),'Binary tests')
    require(len({min(tuple(t),tuple(1-x for x in t)) for t in sensors})==8,'Equivalent tests')
    require(len({v.index(min(v)) for v in losses if v.count(min(v))==1})>=4,'Insufficient unique winners')

    @lru_cache(None)
    def fixed_cost(block):
        return min(sum(losses[i][p] for i in block) for p in range(12))

    @lru_cache(None)
    def splits(block):
        return {j:(zero,one) for j,t in enumerate(sensors)
                if (zero:=tuple(i for i in block if t[i]==0))
                and (one:=tuple(i for i in block if t[i]==1))}

    @lru_cache(None)
    def optimum(block,budget):
        # A previously observed sensor is constant on the block and cannot split again.
        best=fixed_cost(block)
        if budget:
            for left,right in splits(block).values():
                best=min(best,optimum(left,budget-1)+optimum(right,budget-1))
        return best

    def walk(node,block,asked):
        require(tuple(node['states'])==block,'Mismatched observation history')
        require(node['total']==optimum(block,3-len(asked)),'Off-oracle continuation')
        if 'stop' in node:
            p=node['stop']
            require(0<=p<12 and sum(losses[i][p] for i in block)==node['total'],'Incorrect action at stop')
            for i in block:
                require(answers[i]==dict(tests=asked,plan=p),'Unsealed decision')
                reasons[node['reason']]+=1
            return
        j=node['sensor']
        require(j in splits(block) and j not in asked and len(asked)<3,'Unauthorized query')
        require(len(node['branches'])==2,'Missing branch')
        for branch,subset in zip(node['branches'],splits(block)[j],strict=True):
            walk(branch,subset,asked+[j])

    reasons=Counter()
    walk(tree['policy'],states,[])
    calls=[len(a['tests']) for a in answers]
    require(calls==row['calls'] and reasons==row['stops'],'Metering change')
    loss=sum(losses[i][a['plan']] for i,a in enumerate(answers))
    require(loss==row['cost']==optimum(states,3),'Incorrect realized loss')

    def triple(js):
        buckets={}
        for i in states:
            code=tuple(sensors[j][i] for j in js)
            buckets.setdefault(code,[]).append(i)
        return sum(fixed_cost(tuple(bucket)) for bucket in buckets.values())

    def greedy(block,depth,entropy):
        if not depth or not splits(block):
            return fixed_cost(block)
        def score(pair):
            if entropy:
                return abs(len(pair[0])-len(pair[1]))
            return sum(fixed_cost(child) for child in pair)
        pair=min(splits(block).values(),key=score)
        return sum(greedy(child,depth-1,entropy) for child in pair)

    triples=[triple(js) for js in combinations(range(8),3)]
    controls=dict(none=fixed_cost(states),fixed=triples[0],random=sum(triples)/len(triples),
                  best_fixed=min(triples),perfect=sum(min(v) for v in losses),
                  entropy=greedy(states,3,True),myopic=greedy(states,3,False))
    for key,value in controls.items():
        require(math.isclose(row['references'][key],value,rel_tol=0,abs_tol=1e-8),
                f"Reference {key} in {g['domain']} {g['group']}, expected {value}, got {row['references'][key]}")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('results',type=Path)
    folder=parser.parse_args().results
    manifest=json.loads(checked(HERE/'manifest.json',MANIFEST))
    for name,h in manifest['files'].items():
        checked(HERE/name,h)
    sys.path.insert(0,str(HERE))
    import author
    raw=checked(HERE/'input.json',RAW)
    require(raw==author.encode(author.generate()),'Regeneration failure')
    groups=json.loads(raw)
    policies=zlib.decompress((folder/'policies.zlib').read_bytes())
    require(hashlib.sha256(policies).hexdigest()==(folder/'policies.seal').read_text()==POLICIES,'Broken seal')
    decisions=json.loads(checked(folder/'decisions.json',DECISIONS))
    scores=json.loads(checked(folder/'scores.json',SCORES))
    require(scores['source']==RAW and len(groups)==96,'Input identity')
    for g,policy,run,row in zip(groups,json.loads(policies),decisions,scores['groups'],strict=True):
        for record in [run,row]:
            require((record['domain'],record['group'])==(g['domain'],g['group']),'Group order')
        losses=[[author.judge.evaluate(t,p)[0] for p in g['plans']] for t in g['worlds']]
        require(losses==policy[0],'Plan cost matrix changed')
        check_group(g,losses,policy[1],run['decisions'],row)
    for domain in ('D21','D04','D17'):
        rows=[r for r in scores['groups'] if r['domain']==domain]
        s=scores['summary'][domain]
        require(len(rows)==32 and s['cost']==sum(r['cost'] for r in rows),'Service costs')
        require(s['calls']==sum(sum(r['calls']) for r in rows)<=s['max_calls']==1152,'Sensor totals')
        for arm,contrast in s['comparisons'].items():
            diffs=[r['references'][arm]-r['cost'] for r in rows]
            require(contrast==dict(gain=sum(diffs),better=sum(d>0 for d in diffs),ties=diffs.count(0),
                                   worse=sum(d<0 for d in diffs)),'Comparison summary')
            require(arm=='perfect' or contrast['gain']>0,'Acceptance floor')
        print(domain,'loss',s['cost'],'sensor calls',s['calls'])
    print('Verified all 96 sealed trees, 1152 realized paths and 13824 plan-world costs.')


if __name__=='__main__':
    main()
