"""Run the literal 0–19 seed panel separately from the archived trial replay."""

import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from replay import HERE, INNER_ROOT, original_archive, sha256


def main():
    protocol = json.loads((HERE / "protocol.json").read_bytes())
    archive = original_archive(Path(sys.argv[1]), protocol["source_archive_sha256"])
    with TemporaryDirectory(prefix="physenic-seed-audit-") as tmp, ZipFile(io.BytesIO(archive)) as z:
        for name, expected in protocol["source_members_sha256"].items():
            data = z.read(INNER_ROOT + name)
            if sha256(data) != expected:
                raise ValueError(name)
            out = Path(tmp) / name
            out.parent.mkdir(exist_ok=True, parents=True)
            out.write_bytes(data)
        launch = (
            "import json, runpy, sys\n"
            "sys.path.insert(0, '.')\n"
            "trial = runpy.run_path('examples/validate_causal_learning.py')['trial']\n"
            "print(json.dumps([trial(seed, hidden) for seed in range(20) "
            "for hidden in (False, True)], allow_nan=False))"
        )
        p = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", launch],
                           cwd=tmp, check=True, capture_output=True)
    rows = json.loads(p.stdout)
    fields = ("seed", "hidden", "promoted", "correct", "prediction_loss_before", "prediction_loss_after")
    print(json.dumps({
        "scope": "Supplemental seed check using the literal seed range in protocol.json. These seeds have no published reference outcomes.",
        "source_archive_sha256": protocol["source_archive_sha256"],
        "runner_sha256": sha256(Path(__file__).read_bytes()),
        "hidden_cases": sum(x["hidden"] for x in rows),
        "no_hidden_cases": sum(not x["hidden"] for x in rows),
        "correct_identifications": sum(x["correct"] and x["hidden"] for x in rows),
        "false_positives": sum(x["promoted"] and not x["hidden"] for x in rows),
        "trials": [{k: r[k] for k in fields} for r in rows],
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
