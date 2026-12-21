"""Verify Beta's signature and every listed file. Run on a trusted Python with cryptography."""
import argparse
from pathlib import Path
import hashlib
import json

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify(root, key, stem):
    payload = (root / (stem + '.json')).read_bytes()
    signature = bytes.fromhex((root / (stem + '.sig')).read_text('ascii'))
    Ed25519PublicKey.from_public_bytes(key).verify(signature, payload)
    doc = json.loads(payload)
    files = doc['sha256']
    for file, digest in files.items():
        target = (root / file).resolve()
        if not target.is_relative_to(root) or sha(target.read_bytes()) != digest:
            raise ValueError('Wrong path or content for ' + file)
    return dict(manifest=sha(payload), public_key_sha256=sha(key), signed_files=len(files), utc=doc['utc'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    public = Path(__file__).resolve().parent
    parser.add_argument('directory', type=Path, nargs='?', default=public)
    parser.add_argument('--stem', default='manifest')
    parser.add_argument('--key', type=Path, default=public / 'beta.pub')
    parser.add_argument('--fingerprint', help='SHA-256 of independently pinned raw Ed25519 public key')
    args = parser.parse_args()
    pk = bytes.fromhex(args.key.read_text('ascii'))
    if args.fingerprint and sha(pk) != args.fingerprint:
        raise ValueError('Incorrect signer')
    print(json.dumps(verify(args.directory.resolve(), pk, args.stem), indent=2))
