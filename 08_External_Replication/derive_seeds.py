#!/usr/bin/env python3
"""Derive Tier 4 seeds from a replication's registration identifier.

Neither the maintainer nor the replicator chooses seeds. Seed for index i is the
integer value of the first 8 hex digits of SHA-256(registration_id + ":" + str(i)).
Indices 0-99 give structural seeds, 100-129 controller seeds. Any seed equal to an
original seed, or already drawn, is skipped and the next index is used, so each
block always holds its full count.

    python 08_External_Replication/derive_seeds.py "osf.io/abcd1" > seeds.json
"""
import argparse
import hashlib
import json

ORIGINAL = set(range(300, 320)) | {1024, 31415, 20261112}


def seed_for(registration_id, index):
    return int(hashlib.sha256(f"{registration_id}:{index}".encode("utf-8")).hexdigest()[:8], 16)


def derive(registration_id, structural=100, controller=30):
    drawn, out, index = set(ORIGINAL), {"structural": [], "controller": []}, 0
    for block, count in (("structural", structural), ("controller", controller)):
        start = 0 if block == "structural" else max(index, 100)
        index = start
        while len(out[block]) < count:
            s = seed_for(registration_id, index)
            index += 1
            if s in drawn:
                continue
            drawn.add(s)
            out[block].append(s)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("registration_id", help="the exact identifier of the replicator's registration entry")
    args = parser.parse_args()
    seeds = derive(args.registration_id)
    print(json.dumps({"registration_id": args.registration_id, "rule": "int(sha256(f'{id}:{i}')[:8], 16); structural i>=0, controller i>=100; skip originals and repeats", **seeds}, indent=2))


if __name__ == "__main__":
    main()
