"""P2 intervention registration. Same author with a preregistered strict optimum shift."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent
BASIS='59d7516cf1fea015b3d55e31f026e7b2fa5c7bde'


def checked(path, digest):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=digest:
        raise ValueError('Wrong source digest for '+path.name)
    return raw


def module(path,digest):
    checked(path,digest)
    spec=importlib.util.spec_from_file_location('exam_'+path.stem,path)
    result=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workspace',type=Path,help='07_Workspace at '+BASIS)
    parser.add_argument('prior',type=Path,help='Original retired P1 packet')
    parser.add_argument('second',type=Path,help='Second retired P1 packet')
    parser.add_argument('output',type=Path,help='New or empty output folder')
    args=parser.parse_args()
    w=args.workspace
    author=module(HERE/'author.py','46799209c5f4042cfc1d87c097d07120417328aad7d905bf2a230557dcdc9c0f')
    contract=module(w/'pilot_contract.py','b001168397b2da80ca48a96b42cd68f93e0e52f139d025167ba2c1d38b34113a')
    public=module(w/'bridge/continuum/pilots/problems.py','10f4d899703da641198bf9dc6845e6cd6a3193e8fd47616605183951238813b3')
    historical=checked(w/'verification/continuum/pilot-study.json.gz','1af65471b128bb4b49a6f888f44bb17868490f0e5850d7faff9165a669661744')
    study=json.loads(gzip.decompress(historical))['evidence']['result']['seed']
    judge=author.judge_module(args.prior/'authoring_judge.py')
    first=json.loads(checked(args.prior/'input.json','9a90327fe936dc32cff92115fcaabc3998e9fcfb9705890e500bb6e9702b1190'))
    oldkeys=json.loads(checked(args.prior/'keys.json','c6e7566652e403ed633d95127dbe77e975a70cf7fa2d181e634e5250f3270019'))
    used={s for groups in oldkeys.values() for group in groups for s in group}
    second=json.loads(checked(args.second/'input.json','14ba6ccc69ebba44fc1809e1090f81dd85e49fd5390387858f1d300903ceb1eb'))
    secondkeys=json.loads(checked(args.second/'keys.json','5d03efabdf6aac1e18eaf77d1ef1b56502043d09cac9e014ceef884a0e8dcb65'))
    used.update(s for groups in secondkeys.values() for group in groups for s in group)
    seen={}
    def key(t):
        contract.task(t)
        return contract.canonical(t,family=True)
    for task in public.training(study):
        seen[key(task)]='development'
    for group in range(12):
        for _,_,task,_ in public.exam(f'{study}/{group}'):
            seen[key(task)]='control'
    for row in first:
        seen[key(row['task'])]='retired'
    for row in second:
        seen[key(row['task'])]='retired'
    sources={src:list(seen.values()).count(src) for src in ('development','control','retired')}
    author.check(sources=={'development':24,'control':108,'retired':216},'Unexpected excluded count')
    rng=random.Random(int((HERE/'entropy.hex').read_text(encoding='ascii').strip(),16))
    selected={}
    rejections=[]
    material_check=[]
    direct=[]
    for domain in author.SERVICES:
        selected[domain]=[]
        for group in range(author.GROUPS):
            slots=[]
            for j,purpose in enumerate(('pair','impossible','missing')):
                pattern=(group+j)%4
                while True:
                    k=rng.getrandbits(192)
                    author.check(k not in used,'Repeated seed')
                    used.add(k)
                    sample=author.independent(random.Random(k),purpose,domain,pattern,judge)
                    families={key(t) for _,t,_ in sample}
                    author.check(len(families)==1,'Unexpected pairing')
                    lineage=families.pop()
                    if lineage in seen:
                        rejections.append(dict(domain=domain,group=group,purpose=purpose,
                                               origin=seen[lineage],seed=k))
                        continue
                    if purpose=='pair':
                        base=judge.reference(sample[0][1])
                        tight=judge.reference(sample[1][1])
                        if tight['optimum']<=base['optimum']:
                            material_check.append(dict(domain=domain,group=group,seed=k))
                            continue
                    seen[lineage]='new'
                    slots.append(k)
                    for variant,t,m in sample:
                        direct.append(dict(domain=domain,group=group,variant=variant,task=t,measurement=m))
                    break
            selected[domain].append(slots)
    rows=author.generate(selected,judge)
    author.check(rows==direct,'Author mismatch')
    author.check(len(set(key(r['task']) for r in rows))==108,'Unexpected overlap')
    audit=dict(no_strict_increase=material_check,strict_increases=36,prior_families=sources,new_families=108,duplicate_rejections=rejections,
               checks_basis=BASIS,entropy_records=1,initial_rows=len(rows))
    args.output.mkdir(parents=True,exist_ok=True)
    for name,value in [('input.json',rows),('keys.json',selected),('draw.json',audit)]:
        with (args.output/name).open('xb') as f:
            f.write(author.encode(value))
    print('One draw verified.',len(rows),'rows, 108 new workload families,',len(rejections),'duplicates rejected.')


if __name__=='__main__':
    main()
