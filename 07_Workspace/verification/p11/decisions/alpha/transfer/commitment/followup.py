"""Use the original score function for the 7- and 8-project packets."""
import examine
import frontier
import generate
import author
import json
import argparse
from pathlib import Path

def reference(prefix,initial,changes,log=False):
    assert len(initial)==len(changes)==(7 if prefix in ('A','B') else 8)
    truth={}
    for idx,(a,b) in enumerate(zip(initial,changes),1):
        ident=f'{prefix}{idx:02d}'
        both=truth[ident]={}
        for stage,change in [('initial',None),('change',b)]:
            ans=examine.solve(a,change)
            assert examine.audit(a,change,ans,ans)[0]
            both[stage]=ans
            if log:
                print(ident,stage,ans['feasible'],ans['best'],ans['optimal'],flush=True)
    return truth

def second(initial,changes,truth):
    for idx,(a,b,route) in enumerate(zip(initial,changes,frontier.ROUTES+['a h b i c j d k e l f m g n']),1):
        key=f'C{idx:02d}'
        for stage,change in [('initial',None),('change',b)]:
            independent=frontier.count(a,change,route)
            assert independent==tuple(truth[key][stage][f] for f in ['feasible','best','optimal'])
            print('Checked',key,stage,*independent,flush=True)
        print('Original witness after revision',examine.audit(a,b,dict(truth[key]['change'],choice=truth[key]['initial']['choice']),truth[key]['change']))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('prefix',choices=list('ABCD'))
    ap.add_argument('initial',type=Path)
    ap.add_argument('change',type=Path)
    ap.add_argument('--against',type=Path)
    ap.add_argument('--answers',type=Path)
    ap.add_argument('--write-grades',type=Path)
    x=ap.parse_args()
    initial,changes=examine.read(x.initial),examine.read(x.change)
    truth=reference(x.prefix,initial,changes,True)
    if x.prefix=='C':
        a,b=generate.build()
        assert author.render(a)==x.initial.read_bytes() and author.render(b)==x.change.read_bytes()
        second(initial,changes,truth)
    if x.against:
        assert examine.render(examine.read(x.against))==examine.render(truth)
    if x.answers:
        assert x.write_grades
        grades=examine.grade(initial,changes,truth,examine.read(x.answers),x.prefix)
        x.write_grades.write_bytes(examine.render(grades))

if __name__=='__main__':
    main()
