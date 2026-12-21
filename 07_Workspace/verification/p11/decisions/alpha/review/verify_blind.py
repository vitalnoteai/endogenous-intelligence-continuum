"""Verify the signed pre-disclosure record and compare the other blind judgments."""
import hashlib
import json
from pathlib import Path

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify(home,verify_envelope,alpha_key):
    alpha=home/'anonymous-lock'
    beta=home/'peer-lock'
    info=json.loads((home/'comparison.json').read_bytes())
    assert verify_envelope(alpha,alpha_key)==info['alpha_seal']
    assert verify_envelope(beta,info['beta_key'])==info['beta_seal']
    status=json.loads((alpha/'status.json').read_bytes())
    assert sha(home/'commitment'/'examine.py')==status['scoring_program_sha256']
    for path,digest in status['submission_and_reference_files'].items():
        assert sha(home/path)==digest
    triples=json.loads((alpha/'stage-triples.json').read_bytes())
    other=json.loads((beta/'references.json').read_bytes())
    for prefix in 'AB':
        folder=home/('commitment' if prefix=='A' else 'crosscheck')
        subs=home/'submissions'/prefix
        seals=json.loads((subs/'seal.json').read_bytes())
        for name in ['initial.json','change.json','answers.json']:
            assert sha((subs if name=='answers.json' else folder)/name)==seals['sha256'][name]
        ours=home/'blind'/(prefix+'.json')
        assert sha(ours)==sha(alpha/'blind'/(prefix+'.json'))
        a=json.loads(ours.read_bytes())
        b=json.loads((beta/(prefix+'.json')).read_bytes())
        assert sorted(a)==sorted(b)
        ref=json.loads((folder/'reference.json').read_bytes())
        assert len(a)==len(ref)==7
        for proj,item in ref.items():
            for stage in ['initial','change']:
                assert triples[proj][stage]==other[proj][stage]==[item[stage][field] for field in ['feasible','best','optimal']]
        for slot,projects in a.items():
            assert sorted(projects)==sorted(ref)==sorted(b[slot])
            for key,sc in projects.items():
                for field in ['initial','change','pass']:
                    assert sc[field] is b[slot][key][field]
    print('All 28 reference triples and 196 anonymous stage judgments agree.')
