"""Day 30. Compile the Boolean event 'the healthy minimum bill remains attainable'.
Run with PYTHONPATH=external/host python external/other30.py [--offline]
All candidates include input grouping, healthy optimization and the whole truth vector.
The independent catalog.restricted oracle, digest, and comparison are outside timing.
"""
from catalog import zones, newdata, prepare, restricted, indices, minimum
from collections import defaultdict
from contextlib import redirect_stdout
from functools import cache
import gc
import hashlib
import io
import json
import statistics
import sys
import time

def output(**row):
    print('BANK '+json.dumps(row,separators=(',',':')),flush=True)

def demand_compiler(rows,fee):
    """Same integer Bellman problem, exhaustive build. Use the catalog partitioner."""
    root,divide=prepare(rows)
    @cache
    def optimum(S):
        data=divide(S)
        if data is None:return 0,()
        size=S.bit_count()
        best=direct=fee*size
        winners=[]
        for children,questions in data[1]:
            bill=size+sum(optimum(child)[0] for child in children)
            if bill<best:
                best=bill
                winners=[]
            if bill==best and best<direct:winners.append((children,questions))
        return best,tuple(winners)
    price=optimum(root)[0]
    return root,optimum,price,0

def bound_compiler(rows,fee):
    """Lower bound the bill before optimizing children, using inseparable contradictions."""
    n=len(rows[0][0])
    root=(1<<len(rows))-1
    labels=defaultdict(int)
    same=defaultdict(int)
    partitions=[defaultdict(int) for j in range(n)]
    for i,(x,y) in enumerate(rows):
        b=1<<i
        labels[y]|=b
        same[x]|=b
        for j,t in enumerate(x):partitions[j][t]|=b
    families=[tuple(a.values()) for a in partitions]
    own=[labels[y] for x,y in rows]
    def mixed(S):
        return bool(S&~own[(S&-S).bit_length()-1])
    certain=0
    for mask in same.values():
        if mixed(mask):certain|=mask
    # Every queried state is a union of whole equal-history groups. A contradictory
    # group can never end at a known target and must eventually pay the direct fee.
    @cache
    def lower(S):
        if not mixed(S):return 0
        return S.bit_count()+(fee-1)*(certain&S).bit_count()
    @cache
    def optimum(S):
        if not lower(S):return 0,()
        size=S.bit_count()
        best=direct=fee*size
        if size+fee*(certain&S).bit_count()>=direct:return direct,()
        # A label-homogeneous child needs no probes. Erasing those children
        # can make different questions equivalent in both price and support.
        seen={}
        for j,family in enumerate(families):
            parts=[]
            for g in family:
                x=g&S
                if x==S:break
                if x and lower(x):parts.append(x)
            else:
                parts=tuple(sorted(parts))
                seen[parts]=seen.get(parts,0)|(1<<j)
        candidates=[]
        for parts,qs in seen.items():
            floor=size+sum(lower(x) for x in parts)
            if floor<direct:candidates.append((floor,parts,qs))
        candidates.sort(key=lambda d:d[0])
        winners=[]
        for estimate,parts,qs in candidates:
            if estimate>best:break
            for x in parts:
                estimate+=optimum(x)[0]-lower(x)
                if estimate>best:break
            if estimate<best:
                winners=[]
                best=estimate
            if estimate==best and best<direct:winners.append((parts,qs))
        return best,tuple(winners)
    price=optimum(root)[0]
    return root,optimum,price,certain.bit_count()

def supports(n,root,opt):
    """Return a packed truth vector via a family of minimal sufficient sets."""
    @cache
    def bank(S):
        choices=opt(S)[1]
        if not choices:return (0,)
        ans=[]
        for children,qs in choices:
            p=tuple(indices(qs))
            for x in children:
                child=bank(x)
                if child!=(0,):p=minimum(i|j for i in p for j in child)
            ans.extend(p)
        return minimum(ans)
    ms=bank(root)
    # Enumerate all supersets of each support with word-parallel doubling.
    top=(1<<n)-1
    table=0
    for s in ms:
        word=1<<s
        for step in indices(top^s):word|=word<<step
        table|=word
    return table,ms,bank.cache_info().currsize

def boolean(n,root,opt):
    """A bit position indexes a set of available probes. No support sets are formed."""
    full=(1<<(1<<n))-1
    @cache
    def mask(qs):
        # Pulse train of period 2b with b zeroes followed by b ones.
        v=0
        for b in indices(qs):v|=(full//((1<<b)+1))<<b
        return v
    @cache
    def truth(S):
        choices=opt(S)[1]
        if not choices:return full
        answer=0
        for children,qs in choices:
            branch=mask(qs)
            for x in children:branch&=truth(x)
            answer|=branch
        return answer
    return truth(root),None,truth.cache_info().currsize

def timed(rows,fee,build,test):
    # Exclude unrelated cyclic collections from the clock for all four arms.
    gc.collect()
    gc.disable()
    try:
        t=time.process_time_ns()
        root,opt,price,forced=build(rows,fee)
        mid=time.process_time_ns()
        n=len(rows[0][0])
        table,ms,work=test(n,root,opt)
        end=time.process_time_ns()
        return price,table,ms,opt.cache_info().currsize,forced,work,mid-t,end-mid
    finally:
        gc.enable()

def study(name,rows):
    n=len(rows[0][0]);N=1<<n
    assert all(len(x)==n for x,y in rows)
    for fee in (3,7):
        methods=[('plain_support',demand_compiler,supports),
                 ('plain_boolean',demand_compiler,boolean),
                 ('bound_support',bound_compiler,supports),
                 ('bound_boolean',bound_compiler,boolean)]
        reference=None
        antichain=None
        arms={}
        checks=0
        forced=0
        for r in range(5):
            for i in range(4):
                key,build,test=methods[(i+r)%4]
                price,bits,ms,states,m,work,setup,query=timed(rows,fee,build,test)
                if reference is None:reference=price,bits
                if ms is not None:
                    if antichain is None:antichain=ms
                    assert antichain==ms
                assert (price,bits)==reference and bits.bit_length()==N
                checks+=N
                forced=max(forced,m)
                row=arms.setdefault(key,dict(states=states,gate_states=work,build_ns=[],truth_ns=[],total_ns=[]))
                row['build_ns'].append(setup)
                row['truth_ns'].append(query)
                row['total_ns'].append(setup+query)
        price,bits=reference
        for row in arms.values():
            for quantity in ('build','truth','total'):
                row[quantity+'_median_ms']=statistics.median(row[quantity+'_ns'])/1e6
        # Check minimal elements in O(n * 2^n) without invoking either evaluator.
        yes={x for x in range(N) if (bits>>x)&1}
        boundary={x for x in yes if all((x^b) not in yes for b in indices(x))}
        assert set(antichain)==boundary
        # Do not time a solver asked to return more information than the Boolean event.
        actual,legal,refstates=restricted(rows[::-1],fee)
        assert actual==price and legal==yes
        field=bits.to_bytes((N+7)//8,'little')
        output(name=name,fee=fee,rows=len(rows),n=n,patterns=N,attainable=len(yes),minimum_bill=price,
               forced_direct_records=forced,supports=len(antichain),restricted_states=refstates,
               volatility=[sum((N-1-x).bit_count()==k for x in yes) for k in range(n+1)],
               repetitions=5,pattern_checks=checks,oracle_checks=N,truth_sha256=hashlib.sha256(field).hexdigest(),
               arms=arms)

if __name__=='__main__':
    # Snapshot metadata emitted by the catalog loader is separate from timed work.
    metadata=io.StringIO()
    with redirect_stdout(metadata): domestic=list(zones())
    output(source='zones',metadata=metadata.getvalue().strip())
    for name,rows in domestic:study(name,rows)
    if '--offline' not in sys.argv:
        sources=[('car',(19,'car+evaluation','car.data',range(6),1728)),
                 ('zoo',(111,'zoo','zoo.data',range(1,13),101)),
                 ('grid',(101,'tic+tac+toe+endgame','tic-tac-toe.data',range(9),958))]
        for name,info in sources:
            metadata=io.StringIO()
            try:
                with redirect_stdout(metadata):rows=newdata(*info)
            except Exception as exc:
                output(source=name,acquisition_error=str(exc)[:180]);continue
            output(source=name,metadata=metadata.getvalue().strip())
            study(name,rows)
