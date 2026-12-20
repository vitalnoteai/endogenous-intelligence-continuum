"""Read-only P2 verification against the precommitted generator and original service judge."""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
MANIFEST='f28bf4a5b694636e6e96d904d0acaaf5e00e58a64546578f0a6c5a35b8018ffd'
RAW='6bb2ee0582e259eb8b14fd1194414add93409c964f77044d8ab11f567811b2ed'
EVIDENCE='447cc46d513935fb895ea9d6b119c75aaaa125c67005350622d178f7cc901cdf'
SEAL='6156fa28b5ac6ca945fd89c71836d98d1a5d9b2ca6e402436742e8aca23c9b50'


def require(condition,reason):
    if not condition:
        raise ValueError(reason)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def checked(file,h):
    raw=file.read_bytes()
    require(sha(raw)==h,'Changed file '+file.name)
    return raw


def predictions(f):
    return f['valid'],f['cost']


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('records',type=Path,help='Folder containing evidence.json and evidence.seal')
    records=parser.parse_args().records
    manifest=json.loads(checked(HERE/'manifest.json',MANIFEST))
    for name,h in manifest['files'].items():
        checked(HERE/name,h)
    raw=checked(HERE/'input.json',RAW)
    data=json.loads(checked(records/'evidence.json',EVIDENCE))
    seal=(records/'evidence.seal').read_text(encoding='ascii')
    spec=importlib.util.spec_from_file_location('p2_author',HERE/'author.py')
    author=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(author)
    judge=author.judge_module(HERE/'authoring_judge.py')
    rows=author.generate(json.loads((HERE/'keys.json').read_bytes()),judge)
    require(author.encode(rows)==raw and data['input']==RAW,'Input regeneration')
    canonical=json.dumps(data['forecasts'],sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    require(sha(canonical)==data['seal']==seal==SEAL,'Forecast digest')
    groups={(r['domain'],r['group'],r['variant']):r for r in rows}
    require(len(groups)==len(rows)==144,'Input coverage')
    totals={d:dict(n=0,exact=0,unchanged=0) for d in ('D21','D04','D17')}
    changes=Counter()
    coverage=set()
    for f,observed in zip(data['forecasts'],data['observed'],strict=True):
        domain,n=f['domain'],f['group']
        require((domain,n) not in coverage,'Repeated test')
        coverage.add((domain,n))
        def case(label):
            return groups[domain,n,label]
        base=case('base')['task']
        changed=case('tighter')['task']
        missing=case('missing')
        impossible=case('impossible')['task']
        measurement=missing['measurement']
        measured=dict(missing['task'],**{measurement['field']:measurement['value']})
        require(author.tighten(base)==changed,'Intervention')
        require(judge.grade(missing['task'],dict(status='request',visits=0,field=f['requested']),48,None)
                ==dict(verdict='request',field=measurement['field']),'Observation request')
        proof=dict(status='infeasible',visits=0,certificate=f['proof'])
        require(judge.grade(impossible,proof,48,judge.reference(impossible))==dict(verdict='proved'),'Proof')
        for task,plan,claimed in [(base,f['before'],f['initial_cost']),(changed,f['after'],f['new_cost']),
                                  (measured,f['resolved'],None)]:
            cost,_=judge.evaluate(task,plan)
            require(cost==judge.reference(task)['optimum'] and (claimed is None or cost==claimed),'Plan cost')
        require(f['new_cost']>f['initial_cost'],'No optimum shift')
        require(predictions(f['previous'])==(True,f['initial_cost']),'Original service')
        require(predictions(f['withheld'])==(False,None),'Empty plan')
        old={f['previous']['id'],f['withheld']['id']}
        require(old.issubset(set(f['rollback'])) and f['expected']['id'] not in f['rollback'],'Rollback references')
        try:
            cost,_=judge.evaluate(changed,f['before'])
            actual=(True,cost)
        except ValueError:
            actual=(False,None)
        require(actual==predictions(observed),'Observed response')
        if actual[0]:
            require(actual[1]>f['initial_cost'],'Unchanged cost')
        changes[domain,'higher cost' if actual[0] else 'infeasible']+=1
        report=totals[domain]
        report['n']+=1
        report['exact']+=int(predictions(f['expected'])==actual)
        report['unchanged']+=int(predictions(f['previous'])==actual)
    require(totals==data['totals'] and all(v==dict(n=12,exact=12,unchanged=0) for v in totals.values()),'Aggregate totals')
    print('Verified 144 rows, 36 sealed forecasts, 108 optimal plans, 36 requests and 36 proofs.')
    print(totals)
    print(dict(changes))


if __name__=='__main__':
    main()
