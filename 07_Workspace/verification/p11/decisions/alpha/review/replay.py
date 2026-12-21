"""Standalone validation of the signed reviewer package and its anonymous grades.

Run with Python 3.14 and NumPy and cryptography installed. Obtain the reviewer
key fingerprint from the original registration outside this directory.
"""
from pathlib import Path
import hashlib
import json
import sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HOME=Path(__file__).resolve().parent
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify(folder,fingerprint):
    public=bytes.fromhex((folder/'public.hex').read_text(encoding='ascii'))
    assert hashlib.sha256(public).hexdigest()==fingerprint
    manifest=folder/'manifest.json'
    signature=bytes.fromhex((folder/'signature.hex').read_text(encoding='ascii'))
    Ed25519PublicKey.from_public_bytes(public).verify(signature,manifest.read_bytes())
    observed={p.relative_to(folder).as_posix():sha(p) for p in folder.rglob('*')
              if p.is_file() and p.relative_to(folder).as_posix() not in ['manifest.json','signature.hex']}
    assert {'sha256':observed}==json.loads(manifest.read_bytes())
    return sha(manifest)

def grade(prefix):
    import examine
    base=HOME/('commitment' if prefix=='A' else 'crosscheck')
    initial,change,reference=[examine.read(base/f) for f in ('initial.json','change.json','reference.json')]
    subs=HOME/'submissions'/prefix
    answers=examine.read(subs/'answers.json')
    assert len(answers)==7
    truth=examine.references(initial,change,prefix)
    assert examine.render(truth)==examine.render(reference)
    grades=examine.grade(initial,change,truth,answers,prefix)
    assert (HOME/'blind'/(prefix+'.json')).read_bytes()==examine.render(grades)
    if prefix=='A':
        import author,frontier,audit
        first,later=author.suite(bytes.fromhex((base/'seed.hex').read_text(encoding='ascii')))
        assert author.render(first)==(base/'initial.json').read_bytes()
        assert author.render(later)==(base/'change.json').read_bytes()
        frontier.check(initial,change,truth)
        audit.check(initial,change,truth)
    else:
        import cross
        cross.check(initial,change,truth)
    print('Verified',prefix,len(answers)*14,'anonymous stage judgments.')

def main():
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    if len(sys.argv) not in (2,3):
        raise SystemExit('Usage: python -B replay.py EXPECTED_RAW_PUBLIC_KEY_SHA256 [RUNS_DIRECTORY]')
    fingerprint=sys.argv[1].lower()
    print('Package',verify(HOME,fingerprint))
    original=verify(HOME/'commitment',fingerprint)
    assert original=='3738d948ace5af4937bada06b6c89d56a96c6558d341da755a9290b0af549d53'
    print('Original case seal',original)
    sys.path.insert(0,str(HOME/'commitment'))
    import verify_blind,run_audit
    verify_blind.verify(HOME,verify,fingerprint)
    for prefix in ('A','B'):
        grade(prefix)
    runs=Path(sys.argv[2]) if len(sys.argv)==3 else HOME.parents[1]/'runs'
    assert run_audit.measure(HOME,runs)==run_audit.load(HOME/'measurements.json')
    print('Verified identities, timing, deliveries, local work and all 112 comparison records.')

if __name__=='__main__':
    main()
