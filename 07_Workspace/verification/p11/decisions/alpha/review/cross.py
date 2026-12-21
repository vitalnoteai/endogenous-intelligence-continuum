"""Replay the independent sparse forward check on the second suite."""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'commitment'))
from frontier import count
routes=[
    'scale '+' '.join(f'p{i} b{i}' for i in range(8)),
    'die '+' '.join(f'w{i} f{i}' for i in range(1,9)),
    ' '.join(f'a{i} b{i} c{i}' for i in range(1,7)),
    ' '.join(f'r{i} s{i} u{i} v{i}' for i in range(1,7)),
    ' '.join(f'a{i} b{i} c{i+1}' for i in range(7))+' a7 b7',
    'f0 f1 f2 f3 g0 g1 g2 g3 '+' '.join(f'x{i} y{i}' for i in range(1,8)),
    ' '.join(f'q{i} e{i} r{i}' for i in range(1,9)),
]
def check(initial,updates,truth):
    assert len(initial)==len(updates)==len(truth)==7
    for i,(a,b,r) in enumerate(zip(initial,updates,routes),1):
        key=f'B{i:02d}'
        for stage,update in [('initial',None),('change',b)]:
            result=count(a,update,r)
            reference=truth[key][stage]
            expect=tuple(reference[x] for x in ['feasible','best','optimal'])
            assert result==expect,(key,stage,result,expect)
            print('cross-checked',key,stage,*result)
if __name__=='__main__':
    folder=Path(__file__).resolve().parent/'crosscheck'
    check(*(json.loads((folder/name).read_bytes()) for name in ['initial.json','change.json','reference.json']))
