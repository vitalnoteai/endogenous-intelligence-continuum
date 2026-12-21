"""Verify a sealed directory with the Alpha public key. Use Python with cryptography."""
import argparse, hashlib, json
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def validate(directory, key):
    content = (directory / "manifest.json").read_bytes()
    Ed25519PublicKey.from_public_bytes(key).verify(
        bytes.fromhex((directory / "signature.hex").read_text("ascii")), content
    )
    expected = json.loads(content)["sha256"]
    actual = {
        item.relative_to(directory).as_posix(): hashlib.sha256(item.read_bytes()).hexdigest()
        for item in directory.rglob("*")
        if item.is_file() and item not in (directory/"manifest.json", directory/"signature.hex")
        and "__pycache__" not in item.parts
    }
    if expected != actual:
        raise ValueError("Unexpected, changed or missing files")
    print("Verified", directory.name, len(actual), "files", hashlib.sha256(content).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directories", nargs="*", type=Path)
    parser.add_argument("--fingerprint", help="expected SHA-256 of raw public key")
    args = parser.parse_args()
    registration = Path(__file__).resolve().parent
    key = bytes.fromhex((registration/"public.hex").read_text("ascii"))
    fingerprint = hashlib.sha256(key).hexdigest()
    if args.fingerprint and fingerprint != args.fingerprint:
        raise ValueError("Unexpected public key")
    print("Alpha SHA-256 public key fingerprint", fingerprint)
    for path in args.directories or [registration]:
        validate(path, key)
