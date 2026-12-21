"""Reconstruct all seven supplementary Alpha functions from public rows before cross-inspection."""
from pathlib import Path
import hashlib
import json
import sys


def credit(a,b,c,d):
    value=0
    for x,y in ((a,b),(b,c),(c,d)):
        if y<x:break
        value+=1
    return value


def value(i,row):
    methods=[
        lambda a,b,c:(c-b)-(b-a),
        lambda w,d,h:w*d+2*h*d+2*h*w,
        lambda t,f,p:next(u for u in range(f,max(f,t)+p,p) if u>=t),
        lambda x,n:(x%n)*n+x//n,
        lambda a,b,c,d:abs(a*d-b*c),
        lambda x,y,z:min(x,y)+(z if x==y else 0),
        credit]
    return methods[i](*row)


def reconstruct(source):
    raw=source.read_bytes()
    if hashlib.sha256(raw).hexdigest()!='da59ca241ec53310a4ca8a4591cd53261ea17bc0438b8c76a8e62baa69251b6b':
        raise ValueError('different prompts')
    obj={}
    for i,t in enumerate(json.loads(raw)):
        if not all(value(i,r[:-1])==r[-1] for r in t['data']['train']):
            raise ValueError(t['id'])
        obj[t['id']]=[value(i,r) for r in t['data']['test']]
    return (json.dumps(obj,indent=2,sort_keys=True)+'\n').encode()


if __name__=='__main__':
    vals=reconstruct(Path(sys.argv[1]))
    out=Path(__file__).with_suffix('.json')
    if '--initialize' in sys.argv:
        with out.open('xb') as f:f.write(vals)
    if out.read_bytes()!=vals: raise ValueError('reconstruction mismatch')
    print(hashlib.sha256(vals).hexdigest())
