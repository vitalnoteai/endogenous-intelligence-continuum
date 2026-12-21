"""Reconstruct both supplemental assessments from the signed public trial evidence."""
from pathlib import Path
import argparse
import hashlib
import json
import sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'sealed'),str(ROOT/'audit'),str(ROOT)]
from verify import verify,sha
from common import need,load,encoded
from generate import build
from grade import grade
from cross import cross
from comparison import compare


def alpha_signature(folder,key):
    payload=(folder/'manifest.json').read_bytes()
    Ed25519PublicKey.from_public_bytes(key).verify(bytes.fromhex((folder/'signature.hex').read_text('ascii')),payload)
    for file,digest in json.loads(payload)['sha256'].items():
        target=(folder/file).resolve()
        need(target.is_relative_to(folder.resolve()) and sha(target.read_bytes())==digest,'changed Alpha file '+file)
    return sha(payload)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--p11',type=Path,default=ROOT.parent.parent)
    ap.add_argument('--alpha',type=Path)
    args=ap.parse_args()
    p11=args.p11.resolve()
    alpha=(args.alpha or p11/'alpha'/'followup').resolve()
    peer=bytes.fromhex((p11/'alpha'/'registration0'/'registration'/'public.hex').read_text('ascii'))
    need(sha(peer)=='7e764444ccecbb44d7c7ccb431467d6b717d817314f0857a77213fb00525a701','Alpha signer')
    pk=bytes.fromhex((ROOT/'registration'/'beta.pub').read_text('ascii'))
    need(sha(pk)=='3884d375e430eb10abf0b7c4d0fef8231cd206fdd4e1e82bc4c27f41e64914ee','Beta signer')
    print('Beta supplemental manifest',verify(ROOT,pk,'manifest')['manifest'])
    reg=verify(ROOT/'registration',pk,'manifest')
    need(reg['manifest']=='2841909d10651b277951684cd51a4e55b2d43a45dc1ba31d9b3e4e90df55fcdc','registration')
    seal=verify(ROOT/'sealed',pk,'manifest')
    need(seal['manifest']=='fdcfc00a146ceb96079646fcc4552bd69d56096e6ccef7415fdb4f59a8d19caf','Beta lock')
    need(reg['manifest']==(ROOT/'sealed'/'preregistration.sha256').read_text('ascii').strip(),'registration pointer')
    for child in (ROOT/'release').glob('*'):
        need((ROOT/'sealed'/child.name).read_bytes()==child.read_bytes(),'release changed')
    audit=ROOT/'audit'
    need(alpha_signature(alpha/'cases',peer)=='33b2a5fdbbaa74a17c26b38976a562ccff5478d095ce05c33e8ab08d4ce2c2a6','Alpha lock')
    verify(audit,pk,'before_peer')
    reg=load(ROOT/'registration'/'freeze.json')
    evidence=load(audit/'frozen.json')
    need(reg['git']==evidence['revision'] and reg['followup_sha256']==sha((audit/'FOLLOWUP.md').read_bytes()),'brief mismatch')
    need(sha((p11/'subgoals.json').read_bytes())==evidence['sha256']['07_Workspace/verification/p11/subgoals.json'],
         'wrong candidate')
    for label,doc in zip(('tasks.json','key.json','controls.json'),build()):
        need((ROOT/'sealed'/label).read_bytes()==encoded(doc),'generation mismatch')
    for suite in ('A','B'):
        alpha_signature(alpha/('blind'+suite),peer)
        folder=ROOT/'blind'/suite
        verify(folder,pk,'manifest')
        slots=load(p11/'runs'/('extra'+suite)/'answers.json')
        labels=cross(alpha/'cases',slots) if suite=='A' else grade(slots)
        need(encoded(labels)==(folder/'grades.json').read_bytes(),'score mismatch')
    summary=compare(p11,alpha)
    need(encoded(summary)==(audit/'comparison.json').read_bytes(),'comparison mismatch')
    for suite in ('A','B'):
        item=summary[suite]
        print(suite,item['checked'],'judgments, disagreements',item['disagreements'])
    print('Automatic switch recommended',summary['recommend_switch'])


if __name__=='__main__':
    main()
