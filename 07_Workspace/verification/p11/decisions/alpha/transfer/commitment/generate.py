"""Fresh Alpha capacity check, frozen separately from the original trial."""
import random
import hashlib
import json
from pathlib import Path
import author

FREEZE='9176dd824da6a38d208e4c721163331904a7c19c'
SEED='5fe4bcb0106fee93e59c6f734b8dca4e86ba0bc3e3ec923169085123896d62dc'

def stress(r):
    cols='abcdefg'
    feeds='hijklmn'
    d={x:range(9) for x in cols}
    d.update({x:range(3) for x in feeds})
    g=[]
    for i,(x,z) in enumerate(zip(cols,feeds)):
        for j,y in enumerate(cols[:i]):
            g += [f'Require {y} != {x}',f'Forbid abs({x}-{y}) == {i-j}']
        phase=r.randrange(1,4)
        if i in [0,3,6]:
            g.append(f'Forbid {z} == ({x}+{phase})%3')
        else:
            g.append(f'Require {z} == ({x}+{phase})%3')
        g += [f'Minimize {r.randint(1,4)}*abs({x}-{r.randrange(9)})',
              f'Minimize {r.randint(1,3)}*{z}']
    for x,y in zip(cols,cols[1:]):
        g.append(f'Minimize abs({x}-{y})')
    later=['Require b <= 3','Require e >= 5','Forbid k == 0','Minimize 5*abs(a-g)']
    return author.parts("Place one nozzle in each of seven rows on a test printer. Variables a to g are columns 0 to 8 in row order, and h to n are the respective feed settings. Shared columns and shared diagonals cause streaks. Port restrictions are row-specific. Count distinct layouts with their feeds. Alignment, material and carriage travel add to cost.",d,g,
                        "Two mounts lose travel, one feed setting is ruled out, and carriage return distance now costs extra.",later)

def build():
    seed=bytes.fromhex((Path(__file__).resolve().parent/'seed.hex').read_text(encoding='ascii'))
    assert hashlib.sha256(seed).hexdigest()==SEED
    answers=[]
    for i,fn in enumerate([author.relief,author.jets,author.workshops,author.buffers,author.mosaic,author.tiles,author.survey,stress],1):
        h=hashlib.sha256(seed+b'|'+FREEZE.encode()+b'|'+f'C{i:02d}'.encode()).digest()
        r=random.Random(int.from_bytes(h,'big'))
        a,b=fn(r)
        # Retain the underlying mechanisms but vary field evidence and costs.
        changes={
            1: ('6*abs(j-k+1)',f'{r.choice([4,7,8])}*abs(j-k+1)'),
            2: ('t+r >= 5',f't+r >= {r.choice([4,6])}'),
            3: ('7*(cut//2',f'{r.choice([6,8,9])}*(cut//2'),
            4: ('3*abs(i-l)',f'{r.choice([2,4,5])}*abs(i-l)'),
            5: ('a+b+e+f == 7',f'a+b+e+f == {r.choice([5,6])}'),
            7: ('6*abs(al-dl)',f'{r.choice([4,5,7])}*abs(al-dl)')
        }
        if i in changes:
            old,new=changes[i]
            assert old in b['goal']
            b['goal']=b['goal'].replace(old,new)
        answers.append((a,b))
    return tuple(zip(*answers))

if __name__=='__main__':
    here=Path(__file__).resolve().parent
    for name,items in zip(('initial.json','change.json'),build()):
        assert author.render(items)==(here/name).read_bytes()
        print(name,len(author.render(items)))
