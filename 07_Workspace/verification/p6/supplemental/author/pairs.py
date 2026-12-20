"""Supplemental P6 interaction validation. Original screens remain retired."""
import argparse, json, random, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from author import PAIR, one
from interventions import check

def generate(entropy):
    rng=random.Random(int(entropy,16))
    templates=list(PAIR)*4
    rng.shuffle(templates)
    streams=[rng.getrandbits(192) for _ in templates]
    labels=[format(rng.getrandbits(96),'024x') for _ in templates]
    check(len(set(streams))==len(set(labels))==len(templates)==20,'Stream collision')
    return zip(*(one(random.Random(seed),'pair',laws,name) for laws,seed,name
                 in zip(templates,streams,labels,strict=True)),strict=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--entropy',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    for name,rows in zip(('mech.json','mech-key.json'),
                         generate(args.entropy.read_text(encoding='ascii').strip()),strict=True):
        with (args.out/name).open('xb') as f:
            f.write((json.dumps(rows,sort_keys=True,separators=(',',':'))+'\n').encode())
