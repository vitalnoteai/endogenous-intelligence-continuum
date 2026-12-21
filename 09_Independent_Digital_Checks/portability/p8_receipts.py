"""Make the P8 custody replay portable by binding each compressed queue receipt to its
uncompressed content.

The archived P8 custody record stores SHA-256 hashes of gzip-compressed receipts. Gzip
output depends on the zlib build (CPython 3.14 on Windows ships zlib-ng; Linux and macOS
use the system zlib), so the content can verify everywhere while the byte hash only
verifies on the author's platform.

  --bind     (run where the compressed bytes reproduce, e.g. a GitHub-hosted Windows
             runner) replay all three campaigns with the original byte check enforced and
             additionally record SHA-256 of every uncompressed receipt in
             p8_receipt_binding.json.
  default    replay all three campaigns, checking every claim hash exactly as before and
             every receipt against its bound uncompressed hash instead of the gzip bytes.

The replay script, its manifest and every custody file stay untouched.
"""
import argparse, gzip, os, hashlib, json, subprocess, sys, tempfile, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P8 = ROOT / "07_Workspace/verification/p8"
BINDING = Path(__file__).resolve().parent / "p8_receipt_binding.json"
FROZEN = "d61d7fab4bb8a182a7fa454cec0005d7be93545e"


def main(bind):
    compress = gzip.compress
    if os.environ.get("P8_GZIP") == "zlib-ng":  # zlib-ng, the deflate library CPython 3.14 bundles on Windows
        from zlib_ng import gzip_ng
        compress = gzip_ng.compress
    sys.path.insert(0, str(P8 / "custody"))
    import replay
    from custodian import digest, pack, require
    from audit import sha
    binding = {} if bind else json.loads(BINDING.read_text())["receipts"]
    seen = {"n": 0}

    Base = replay.audit.Frames

    class Portable(Base):
        def __init__(self, res, work, opened):
            super().__init__(res, work, opened)
            self.campaign = res.name
            self.recorded = replay.read(replay.HERE / res.name / "RETIRED.json")["records"]

        def check(self, stage, jobs, answers):
            i = self.index
            meter = self.meters[i]
            claim = dict(sequence=i, stage=stage, jobs=digest(jobs), previous=self.head)
            ticket = digest(claim)
            receipt = dict(ticket=ticket, data=answers, meter=meter, check=digest([ticket, answers, meter]))
            raw = pack(receipt) + b"\n"
            key = f"{self.campaign}/_queue/{i:04d}"
            require(sha(pack(claim) + b"\n") == self.recorded[f"_queue/{i:04d}.claim"], "Claim mismatch")
            if bind:
                require(sha(compress(raw, compresslevel=6, mtime=0)) == self.recorded[f"_queue/{i:04d}.json.gz"],
                        "Compressed receipt does not reproduce on this platform; cannot bind here: " + key)
                binding[key] = dict(gzip_sha256=self.recorded[f"_queue/{i:04d}.json.gz"], raw_sha256=sha(raw))
            else:
                b = binding[key]
                require(b["gzip_sha256"] == self.recorded[f"_queue/{i:04d}.json.gz"] and b["raw_sha256"] == sha(raw),
                        "Receipt content mismatch")
            seen["n"] += 1
            if seen["n"] % 10 == 0: print("bound", seen["n"], key, flush=True)
            Base.check(self, stage, jobs, answers)

    replay.RebuiltFrames = Portable
    with tempfile.TemporaryDirectory() as temp:
        archive = Path(temp) / "source.zip"
        subprocess.run(["git", "-C", str(ROOT), "archive", "--format=zip", "-o", str(archive), FROZEN,
                        "07_Workspace/bridge", "07_Workspace/verification", "07_Workspace/pilot_contract.py"], check=True)
        with zipfile.ZipFile(archive) as z:
            z.extractall(temp)
        replay.verify(Path(temp) / "07_Workspace", 3)
    print("Receipts checked:", seen["n"])
    if bind:
        BINDING.write_text(json.dumps(dict(source_commit=FROZEN, receipts=binding), indent=1, sort_keys=True) + "\n")
        print("wrote", BINDING.name)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bind", action="store_true")
    main(ap.parse_args().bind)
