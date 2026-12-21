"""Second pass over the network cases using the chronological exact search in the sealed examiner."""
import json,sys
from pathlib import Path
import time
sys.path.insert(0,str(Path(__file__).resolve().parent/'sealed'/'code'))
import audit
def verify_alpha(root,stage):
    src=audit.load(root,'initial')
    mod=audit.load(root,'change') if stage=='change' else [None]*7
    result={}
    for i,(p,u) in enumerate(zip(src,mod),1):
        order=list(p['domains'])
        if i==2:order='high low p s ps pq st q t qt qr tu r u ru'.split()
        if i==3:order='clay ink paper dye foil cut weave cast print fold frame knit draw stitch bind'.split()
        if i==7:order='ae al ee el be bl fe fl ce cl ge gl de dl he hl'.split()
        d=audit.read(p,u)
        a,peak=audit.arrays(*d)
        b,visited=audit.recurrence(*d,order)
        assert audit.summary(a)==audit.summary(b)
        result['A%02d'%i]={'answer':a,'second':b,'peak':peak,'visited':visited,'order':order}
        print(i,audit.summary(a),peak,visited,flush=True)
    return result
if __name__=='__main__':
    root=Path(__file__).resolve().parent/'cross'
    for stage in sys.argv[1:]:
        (root/(stage+'-ref.json')).write_text(json.dumps(verify_alpha(root,stage),sort_keys=True,separators=(',',':')),encoding='utf-8')
