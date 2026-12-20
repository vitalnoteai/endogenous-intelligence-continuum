"""Read-only receipt and chain check. Never submits a candidate."""
from pathlib import Path
import argparse
import gzip
import hashlib
import json

HERE=Path(__file__).resolve().parent
EXPECTED={
    'exam.json.gz':'37cc655dd95520774c1fcdf838ce334669e4bf7c08421604b5f14868a21f448f',
    'exam.jsonl':'a323d8e6c01b808ae4bc827f2902df39b13e2aaffcb2e5c2e66e06739d297e4c',
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(value):
    return sha(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('records',type=Path,help='Directory containing exam.json.gz and exam.jsonl')
    root=parser.parse_args().records
    for line in (HERE/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        h,name=line.split('  ',1)
        require(Path(name).name==name and sha((HERE/name).read_bytes())==h,'Changed packet file '+name)
    for name,h in EXPECTED.items():
        require(sha((root/name).read_bytes())==h,'Receipt mismatch '+name)
    doc=json.loads(gzip.decompress((root/'exam.json.gz').read_bytes()))
    events=[json.loads(line) for line in (root/'exam.jsonl').read_bytes().splitlines()]
    require(len(events)==28 and events==doc['events'],'Receipt and event log disagree')
    previous=None
    for i,event in enumerate(events):
        require(event['n']==i and event['previous']==previous,'Broken digest chain')
        previous=digest(event)
    evidence=doc['evidence']
    require(events[-1]['kind']=='closed' and digest(evidence)==events[-1]['evidence'],'Incorrect closure')
    raw=(HERE/'input.json').read_bytes()
    require(sha(raw)=='9a90327fe936dc32cff92115fcaabc3998e9fcfb9705890e500bb6e9702b1190','Exam mismatch')
    inputs=json.loads(raw)
    stages=[(r['domain'],r['group'],r['variant'],r['task']) for r in inputs]
    for r in inputs:
        if r['variant']=='missing':
            m=r['measurement']
            t=dict(r['task'],**{m['field']:m['value']})
            stages.append((r['domain'],r['group'],'measured',t))
    actual=evidence['result']['records']
    require(len(stages)==len(actual)==180,'Wrong stage count')
    for r,stage in zip(actual,stages,strict=True):
        require((r['domain'],r['cohort'],r['variant'],r['task'])==stage,'Task mismatch')
        require(len(r['pair'])==3,'Missing submission')
    print('Verified 28 events, 180 stages and 540 submissions.')
    print('Full service:',evidence['independent']['full_service'])


if __name__=='__main__':
    main()
