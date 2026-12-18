"""Reconstruct the Day 30 minimum-price question from catalogs obtained on the runner.
Compiled once with healthy observations, checked against reoptimization on restricted inputs.
Only standard Python. All tariffs are experimental.
"""
from datetime import datetime,timezone
import csv, hashlib, io, json, sys, time, urllib.request, zipfile
from pathlib import Path
from functools import cache
from zoneinfo import ZoneInfo
from itertools import combinations
from collections import defaultdict

def record(obj):
    print("CATALOG",json.dumps(obj,separators=(",",":")),flush=True)

def zones():
    p=Path('/usr/share/zoneinfo/zone1970.tab')
    z=[ZoneInfo(l.split('\t')[2])for l in p.read_text().splitlines() if l and l[0]!='#']
    a=[tuple(int(datetime(y,m,11,12,tzinfo=timezone.utc).astimezone(g).utcoffset().total_seconds())
        for y in (1971,1983,1994,2006,2015,2021,2010,2024)for m in (1,7))for g in z]
    record(dict(timeData=Path('/usr/share/zoneinfo/tzdata.zi').read_text().splitlines()[0],rows=len(a)))
    for t in range(4):
        yield 'zone'+str(t),[(r[:12],r[12+t])for r in a]

def newdata(k,slug,filename,fields,count):
    u='https://archive.ics.uci.edu/static/public/'+str(k)+'/'+slug+'.zip'
    with urllib.request.urlopen(u,timeout=45)as r:
        z=zipfile.ZipFile(io.BytesIO(r.read(4_000_000)))
    data=z.read(filename)
    records=[r for r in csv.reader(data.decode().splitlines())if r]
    assert len(records)==count
    record(dict(url=u,file=filename,digest=hashlib.sha256(data).hexdigest()))
    return [(tuple(r[i]for i in fields),r[-1])for r in records]

def indices(x):
    while x:
        j=x&-x;yield j;x-=j

def prepare(rows):
    # Name each observation outcome by the bitset of records exhibiting it.
    n=len(rows[0][0]);root=(1<<len(rows))-1
    keys=[];labels=defaultdict(int)
    for i,(_,y) in enumerate(rows):labels[y]|=1<<i
    bylabel=[labels[y]for _,y in rows]
    for j in range(n):
        groups=defaultdict(int)
        for i,(v,_)in enumerate(rows):groups[v[j]]|=1<<i
        keys.append(list(groups.values()))
    @cache
    def divide(S):
        # A known target ends the inquiry, even if row identity is uncertain.
        if not S&~bylabel[(S&-S).bit_length()-1]:return None
        d={};m=0
        for j,g in enumerate(keys):
            p=tuple(sorted(S&x for x in g if S&x))
            if len(p)>1:
                d[p]=d.get(p,0)|(1<<j);m|=1<<j
        return m,tuple(d.items())
    return root,divide

def restricted(rows,fee):
    # Solve again after excluding unavailable questions. Equivalent local partitions share one choice.
    root,divide=prepare(rows);n=len(rows[0][0])
    def read(S,A):
        v=divide(S)
        if v is None:return 0
        return dp(S,A&v[0])
    @cache
    def dp(S,A):
        best=fee*S.bit_count()
        for parts,js in divide(S)[1]:
            if js&A:
                bill=S.bit_count()
                for child in parts:
                    bill+=read(child,A)
                    if bill>=best:break
                best=min(best,bill)
        return best
    v=[read(root,m)for m in range(1<<n)]
    return v[-1],{i for i,p in enumerate(v)if p==v[-1]},dp.cache_info().currsize

def minimum(xs):
    ans=[]
    for x in sorted(set(xs),key=lambda i:(i.bit_count(),i)):
        if all(y&~x for y in ans):ans.append(x)
    return tuple(ans)
def compiled(rows,fee):
    root,divide=prepare(rows);n=len(rows[0][0])
    @cache
    def opt(S):
        v=divide(S)
        if v is None:return 0,()
        best=fee*S.bit_count();choices=[]
        for parts,js in v[1]:
            z=S.bit_count()+sum(opt(x)[0]for x in parts)
            if z<best:best=z;choices=[]
            if z==best and best<fee*S.bit_count():choices.append((parts,js))
        return best,tuple(choices)
    @cache
    def derive(S):
        branches=opt(S)[1]
        if not branches:return (0,)
        bank=[]
        for parts,js in branches:
            w=list(indices(js))
            for child in parts:
                caps=derive(child)
                if caps!=(0,):w=minimum(x|y for x in w for y in caps)
            bank.extend(w)
        return minimum(bank)
    ms=derive(root)
    reach={x for x in range(1<<n)if any(not m&~x for m in ms)}
    return opt(root)[0],reach,ms,opt.cache_info().currsize
def compress(ms,used,n):
    # Find the smallest bank covering every affordable availability set with up to two lost inputs.
    if len(ms)>24:return None
    allm=(1<<n)-1
    cover=[x for x in used if (allm^x).bit_count()<=2]
    bits=[sum(1<<j for j,x in enumerate(cover) if a&~x==0)for a in ms]
    target=(1<<len(cover))-1
    @cache
    def steps(todo):
        if not todo:return 0
        token=todo&-todo
        return 1+min(steps(todo&~v)for v in bits if token&v)
    b=steps(target)
    assert b>=1 and b<=len(ms)
    if len(ms)<=12:
        ref=next(t for t in range(1,len(ms)+1)if any(all(any(not a&~x for a in q)for x in cover) for q in combinations(ms,t)))
        assert ref==b
    return b
def study(name,rows):
    n=len(rows[0][0])
    for fee in (3,7):
        tick=time.process_time_ns()
        v,used,ms,w=compiled(rows,fee)
        mid=time.process_time_ns()
        opt,legal,raw=restricted(list(reversed(rows)),fee)
        end=time.process_time_ns()
        assert (v,used)==(opt,legal)
        assert minimum(legal)==ms
        bank=compress(ms,used,n)
        record(dict(name=name,fee=fee,rows=len(rows),patterns=1<<n,optimum=v,supports=len(ms),two_loss_bank=bank,one=1<<(n-ms[0].bit_count()),all=len(used),work=w,refwork=raw,solver_ms=round((mid-tick)/1e6,3),reference_ms=round((end-mid)/1e6,3)))
if __name__=='__main__':
    for label,rows in zones():study(label,rows)
    for title,info in [('car',(19,'car+evaluation','car.data',range(6),1728)),('zoo',(111,'zoo','zoo.data',range(1,13),101)),('grid',(101,'tic+tac+toe+endgame','tic-tac-toe.data',range(9),958))]:
        try: x=newdata(*info)
        except Exception as e:
            record(dict(source=title,acquisition_error=str(e)[:180]));continue
        study(title,x)
