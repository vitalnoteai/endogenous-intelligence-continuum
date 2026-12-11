"""Check the Physenic release manifest and replay its deterministic grounding fixture."""
import argparse
import hashlib
import io
import json
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from causal.replay import INNER_ROOT, original_archive


HERE = Path(__file__).resolve().parent
ARCHIVE_HASH = "f6677cdbe9b520a5828c759f2d3e72ca09763085e74ded238b2ecc052b849be6"
AUDIT_MEMBER = "Endogenous_Intelligence_Continuum/reproducibility/audit/grounding_rerun.json"
AUDIT_HASH = "eb78c25a1df1fcb302ad7d206b3cdbac32b973ba5ee4914f4be28fb55156664b"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(data):
    return digest(json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def replay(manuscript):
    payload = original_archive(manuscript, ARCHIVE_HASH)
    with ZipFile(manuscript) as package:
        historical_bytes = package.read(AUDIT_MEMBER)
    if digest(historical_bytes) != AUDIT_HASH:
        raise ValueError("Grounding fixture identity differs")
    historical = json.loads(historical_bytes)
    with TemporaryDirectory(prefix="physenic-ground-") as tmp, ZipFile(io.BytesIO(payload)) as source:
        root = Path(tmp)
        manifest = json.loads(source.read(INNER_ROOT + "PHYSENIC_RELEASE_SHA256.json"))
        for member, fingerprint in manifest["files"].items():
            contents = source.read(INNER_ROOT + member)
            if digest(contents) != fingerprint:
                raise ValueError(f"Release digest differs for {member}")
            if member.endswith(".py") or member.startswith("assets/"):
                dest = root / member
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(contents)
        driver = (
            "import json, runpy, sys\n"
            "sys.path.insert(0, '.')\n"
            "fixture = runpy.run_path('benchmarks/grounding_regression.py')\n"
            "print(json.dumps(fixture['evaluate'](), allow_nan=False))\n"
        )
        completed = subprocess.run([sys.executable, "-E", "-P", "-B", "-c", driver], cwd=root,
                                   capture_output=True)
        if completed.returncode:
            raise RuntimeError(completed.stderr.decode(errors="replace"))
        current = json.loads(completed.stdout)
    del current["created_utc"], historical["created_utc"]
    return {
        "scope": "Native local deterministic text and state consistency on synthetic profiles",
        "archive_sha256": ARCHIVE_HASH, "published_audit_bytes_sha256": AUDIT_HASH,
        "runner_sha256": digest(Path(__file__).read_bytes()), "release": manifest["release"],
        "verified_manifest_files": len(manifest["files"]), "python": sys.version.split()[0],
        "httpx_version": version("httpx"),
        "fields_excluded_from_comparison": ["created_utc"],
        "actual_canonical_sha256": canonical(current), "archived_canonical_sha256": canonical(historical),
        "complete_equality_excluding_timestamp": current == historical, "native_passed": current["passed"],
        "native_failed": current["failed"], "case_count": current["cases"],
        "results": [{k: v for k, v in obs.items() if k != "answer_excerpt"} for obs in current["observations"]],
        "differing_observations": [i for i, (a, b) in enumerate(zip(current["observations"],
                                                                    historical["observations"])) if a != b],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manuscript", type=Path, help="Original enclosing manuscript ZIP")
    parser.add_argument("output", type=Path, help="New JSON output path")
    args = parser.parse_args()
    outcome = replay(args.manuscript)
    with args.output.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(outcome, output, indent=2, allow_nan=False)
        output.write("\n")
    print(f"{outcome['native_passed']}/{outcome['case_count']} native cases passed. "
          f"Equality excluding timestamp: {outcome['complete_equality_excluding_timestamp']}")
    sys.exit(0 if outcome["complete_equality_excluding_timestamp"] else 1)
