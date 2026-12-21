"""Verify and replay the signed Beta review locally with Python 3.14, NumPy and cryptography."""
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
import json,sys,hashlib
base=Path(__file__).resolve().parent
key_digest='a724560f899b1d90af472c722633b157030dfb23c97bf3f1bf2855cbf9d66e1b'
reg_digest='17b53282d2f1480bfa46acf1a34fda14d6874c16a47bd7eb2d3f288b3f7bc4cd'
pre_digest='504439b72cb81749ee20e2d8ac75a7b1717d755b68b3f942cc3614cab985860b'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def check(path,digest=None):
    pk=bytes.fromhex((path/'public.hex').read_text())
    assert sha(pk)==key_digest
    m=(path/'manifest.json').read_bytes()
    if digest:assert sha(m)==digest
    Ed25519PublicKey.from_public_bytes(pk).verify(bytes.fromhex((path/'signature.hex').read_text()),m)
    files=json.loads(m)['sha256']
    for rel,h in files.items():
        assert (path/rel).resolve().is_relative_to(path)
        assert sha((path/rel).read_bytes())==h,rel
    return sha(m)

def replay():
    assert __debug__
    check(base)
    check(base/'sealed',pre_digest)
    check(base/'registration',reg_digest)
    check(base/'blind','5fdd12d4125acb5ebe77d54b1f5b6a28ae7acb5ddbe6f5b923197a7819e9d220')
    sys.path.insert(0,str(base/'sealed'/'code'))
    import audit,blind,draw,verify_alpha
    seed=bytes.fromhex(audit.load(base/'sealed'/'evidence','pilot')['seed_hex'])
    assert sha(seed)==audit.load(base/'registration','protocol')['seed_sha256_raw']
    assert (base/'registration'/'grade.py').read_bytes()==(base/'sealed'/'code'/'grade.py').read_bytes()
    for name,data in zip(['initial','change','orders'],draw.draw(seed)):
        assert draw.encode(data)==(base/'sealed'/(name+'.json')).read_bytes()
    assert audit.run(base/'sealed')==audit.load(base/'sealed'/'evidence','truth')
    assert blind.check(base/'sealed')==audit.load(base/'sealed'/'evidence','pilot')['pilot']
    for stage in ['initial','change']:
        assert verify_alpha.verify_alpha(base/'cross',stage)==audit.load(base/'cross',stage+'-ref')
    for s,folder in [('A','cross'),('B','sealed')]:
        raw=(base/'submissions'/s/'answers.json').read_bytes()
        assert blind.score(base/folder,raw,s)==audit.load(base/'blind',s)
    import check_runs
    runs=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else base.parents[1]/"runs"
    assert check_runs.inspect(runs)==audit.load(base,"audit")
    print('Beta commitments, draws, counts, optima, witnesses and blind grades reproduced.')
if __name__=='__main__':replay()
