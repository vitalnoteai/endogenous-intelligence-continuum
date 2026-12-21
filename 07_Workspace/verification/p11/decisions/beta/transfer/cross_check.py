"""Scalar cross-check of the additional eight network projects."""
from pathlib import Path
import sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'sealed'/'code'))
import audit
def validate():
    root=base/'inputs'/'C'
    refs=audit.load(base/'blind','references')
    for i,(p,q) in enumerate(zip(audit.load(root,'initial'),audit.load(root,'change')),1):
        order=list(p['domains'])
        if i==2:order='high low p s ps pq st q t qt qr tu r u ru'.split()
        if i==3:order='clay ink paper dye foil cut weave cast print fold frame knit draw stitch bind'.split()
        if i==7:order='ae al ee el be bl fe fl ce cl ge gl de dl he hl'.split()
        if i==8:order=list('ahbicjdkelfmgn')
        for stage,u in [('initial',None),('change',q)]:
            d=audit.read(p,u)
            b,visited=audit.recurrence(*d,order)
            assert list(audit.summary(b))==refs['C%02d'%i][stage]
        print('C%02d both stages checked'%i,flush=True)
if __name__=='__main__':validate()
