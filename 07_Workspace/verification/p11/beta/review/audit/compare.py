"""Compare independently signed labels on every answer using the pinned peer files."""
import argparse
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parent.parent
EXPECTED={'A':'cb92026692293d264c95cfc7a497170e4e2e1796037511d94c55fcf445c716e7',
          'B':'27aa01744db97c02cfb948fb789dc37fd18628ce12669a76bde54929e7a41cc6'}


def compare(suite,filename):
    peer=Path(filename).read_bytes()
    if hashlib.sha256(peer).hexdigest()!=EXPECTED[suite]:
        raise ValueError('Alpha grade hash')
    first=json.loads(peer)
    second=json.loads((ROOT/'blind'/suite/'grades.json').read_bytes())
    if sorted(first)!=sorted(second): raise ValueError('different blinded slots')
    differences=[]
    totals={}
    count=0
    for slot,row in first.items():
        if sorted(row)!=sorted(second[slot]): raise ValueError('different question IDs')
        totals[slot]=0
        for k,value in row.items():
            a=value['pass']
            b=second[slot][k]['pass']
            if a is not b:
                differences.append(dict(slot=slot,id=k,alpha=a,beta=b))
            totals[slot]+=b
            count+=1
    return dict(checked=count,alpha_file_hash=EXPECTED[suite],disagreements=differences,beta_totals=totals)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('alpha_A',type=Path)
    p.add_argument('alpha_B',type=Path)
    p.add_argument('--initialize',action='store_true')
    args=p.parse_args()
    result={'A':compare('A',args.alpha_A),'B':compare('B',args.alpha_B)}
    data=(json.dumps(result,indent=2,sort_keys=True)+'\n').encode()
    out=Path(__file__).with_suffix('.json')
    if args.initialize:
        with out.open('xb') as f: f.write(data)
    if data!=out.read_bytes():
        raise ValueError('review comparison mismatch')
    print(data.decode())
