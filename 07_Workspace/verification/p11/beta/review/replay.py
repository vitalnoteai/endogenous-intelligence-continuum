"""Replay Beta's handoff from the P11 tree using no candidate calls or live models."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

ROOT=Path(__file__).resolve().parent
BETA='3884d375e430eb10abf0b7c4d0fef8231cd206fdd4e1e82bc4c27f41e64914ee'
ALPHA='7e764444ccecbb44d7c7ccb431467d6b717d817314f0857a77213fb00525a701'


def need(cond,label):
    if not cond:
        raise ValueError(label)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def verify(root,key,stem='manifest',peer=False):
    doc=(root/(stem+'.json')).read_bytes()
    sig=(root/('signature.hex' if peer else stem+'.sig')).read_text('ascii')
    Ed25519PublicKey.from_public_bytes(key).verify(bytes.fromhex(sig),doc)
    records=json.loads(doc)['sha256']
    for name,h in records.items():
        path=(root/name).resolve()
        need(path.is_relative_to(root.resolve()) and sha(path.read_bytes())==h,'changed '+name)
    return sha(doc)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--p11',type=Path,default=ROOT.parent.parent)
    ap.add_argument('--alpha',type=Path,help='Alpha review root when stored separately')
    args=ap.parse_args()
    p11=args.p11.resolve()
    beta=ROOT/'private'
    alpha=(args.alpha or p11/'alpha'/'review').resolve()
    reg=beta/'registration'
    pk=bytes.fromhex((reg/'beta.pub').read_text('ascii'))
    need(sha(pk)==BETA,'Beta signer')
    print('Beta handoff',verify(ROOT,pk))
    need(verify(reg,pk)=='ac2dd0fe7e1a94a741ba363829f4dea069d7cb21819645c75d8ce12ccb9a76ed','registration')
    need(verify(beta,pk)=='142f29477240e18dc5776ef901bd02d27c3c4db0090cc2abcbb9dacb27c13d1a','Beta lock')
    for name in ('tasks.json','manifest.json','manifest.sig'):
        need((ROOT/'release'/name).read_bytes()==(beta/name).read_bytes(),'different public release')
    for name in ('before_alpha','comparison'):
        verify(ROOT/'audit',pk,name)
    alpha_reg=p11/'alpha'/'registration0'/'registration'
    peer=bytes.fromhex((alpha_reg/'public.hex').read_text('ascii'))
    need(sha(peer)==ALPHA,'Alpha signer')
    verify(alpha_reg,peer,peer=True)
    need(verify(alpha/'sealed',peer,peer=True)=='a076000f22f67d7a0f80c3f3aad03e23933c4242f930df33614991ddb5d77550','Alpha lock')
    need(sha(bytes.fromhex((alpha/'sealed'/'seed.hex').read_text('ascii')))==
         (alpha_reg/'seed.sha256').read_text('ascii').strip(),'Alpha seed')
    for suite,home in [('A',alpha/'sealed'),('B',beta)]:
        verify(ROOT/'blind'/suite,pk)
        verify(alpha/('blind'+suite),peer,peer=True)
        need(json.loads((p11/'runs'/suite/'questions.json').read_bytes())==
             json.loads((home/'tasks.json').read_bytes()),'questions diverged')
    sys.path[:0]=[str(ROOT/'audit'),str(beta/'grading')]
    import induction, open_data
    from common import encoded
    from rebuild import preflight
    from cross_alpha import cross
    from beta_grade import beta as grade_b
    from compare import compare
    from trial import review
    t1,k1=induction.construct(beta)
    t2,k2=open_data.construct(beta)
    need((beta/'tasks.json').read_bytes()==encoded(t1+t2),'prompts')
    need((beta/'key.json').read_bytes()==encoded(k1|k2),'targets')
    need((beta/'preflight.json').read_bytes()==encoded(preflight(t1+t2,k1|k2)),'control mismatch')
    print('Regenerated 14 Beta tasks, keys and controls')
    audit={}
    for suite in ('A','B'):
        answers=p11/'runs'/suite/'answers.json'
        results=cross(alpha/'sealed',answers) if suite=='A' else grade_b(answers)
        need(encoded(results)==(ROOT/'blind'/suite/'grades.json').read_bytes(),'score replay '+suite)
        audit[suite]=compare(suite,alpha/('blind'+suite)/'scores.json')
        print(suite,audit[suite]['checked'],'decisions, disagreements',len(audit[suite]['disagreements']))
    need(encoded(audit)==(ROOT/'audit'/'compare.json').read_bytes(),'comparison mismatch')
    details=review(p11)
    need(encoded(details)==(ROOT/'audit'/'trial.json').read_bytes(),'receipt mismatch')
    print('Reproduced timing, output mapping and assessment. P11 remains open.')


if __name__=='__main__':
    main()
