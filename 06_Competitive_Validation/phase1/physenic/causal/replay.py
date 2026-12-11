"""Re-execute the exact owner-supplied research source in a temporary directory."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUTER_MEMBER = "Endogenous_Intelligence_Continuum/reproducibility/Physenic_EIC_v0_3.zip"
INNER_ROOT = "Physenic_EIC_v0_3/"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def canonical_sha256(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                             allow_nan=False).encode("utf-8"))


def original_archive(path, expected_hash):
    supplied = path.read_bytes()
    if sha256(supplied) == expected_hash:
        return supplied
    with ZipFile(io.BytesIO(supplied)) as outer:
        inner = outer.read(OUTER_MEMBER)
    if sha256(inner) != expected_hash:
        raise ValueError("The supplied manuscript archive fails the frozen identity check")
    return inner


def execute(path, protocol):
    archive = original_archive(path, protocol["source_archive_sha256"])
    with TemporaryDirectory(prefix="physenic-causal-") as tmp, ZipFile(io.BytesIO(archive)) as source:
        work = Path(tmp)
        for member, expected in protocol["source_members_sha256"].items():
            data = source.read(INNER_ROOT + member)
            if sha256(data) != expected:
                raise ValueError(f"Source digest mismatch for {member}")
            target = work / member
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(data)
        launch = (
            "import json, runpy, sys\n"
            "sys.path.insert(0, '.')\n"
            "native = runpy.run_path('examples/validate_causal_learning.py')\n"
            "print(json.dumps(native['run'](), allow_nan=False))"
        )
        completed = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", launch],
                                   cwd=work, check=True, capture_output=True)
    return json.loads(completed.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Owner v0.3 ZIP or enclosing manuscript ZIP")
    args = parser.parse_args()
    protocol_bytes = (HERE / "protocol.json").read_bytes()
    protocol = json.loads(protocol_bytes)
    expected_bytes = (REPO / protocol["public_result"]).read_bytes()
    if sha256(expected_bytes) != protocol["public_result_sha256"]:
        raise ValueError("Published reference digest mismatch")
    expected = json.loads(expected_bytes)
    actual = execute(args.archive, protocol)
    fields = ("seed", "hidden", "promoted", "correct",
              "prediction_loss_before", "prediction_loss_after")
    receipt = {
        "classification": "fresh measured execution of a synthetic incumbent",
        "python": platform.python_version(),
        "protocol_sha256": sha256(protocol_bytes),
        "runner_sha256": sha256(Path(__file__).read_bytes()),
        "archive_sha256": protocol["source_archive_sha256"],
        "measured_object_sha256": canonical_sha256(actual),
        "published_object_sha256": canonical_sha256(expected),
        "complete_structured_result_equal": actual == expected,
        "summary": actual["summary"],
        "trials": [{k: row[k] for k in fields} for row in actual["trials"]],
    }
    print(json.dumps(receipt, indent=2, allow_nan=False))
    return 0 if actual == expected else 1


if __name__ == "__main__":
    raise SystemExit(main())
