"""Verify two publisher wheels and two released example workloads without importing or executing them."""
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
SPECS = [
    ("D03", "pypsa", "1.4.0", "pypsa-1.4.0-py3-none-any.whl", "PyPSA/PyPSA",
     "docs/examples/simple-electricity-market-examples.ipynb", "pypsa/optimization/optimize.py"),
    ("D15", "NREL-PySAM", "8.0.0", "nrel_pysam-8.0.0-cp314-cp314-win_amd64.whl", "NatLabRockies/pysam",
     "Examples/BatteryWithCustomDispatch.py", "PySAM/Battery.pyd"),
]


def get(url, limit):
    req = Request(url, headers={"User-Agent": "ResearchEvidenceAccessAudit/1.0"})
    with urlopen(req, timeout=12) as response:
        raw = response.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("release resource exceeds declared size limit")
    return raw


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inspect(spec):
    domain, dist, version, wheel, repo, example, module = spec
    metadata = f"https://pypi.org/pypi/{dist}/{version}/json"
    release = json.loads(get(metadata, 1024 * 1024))
    asset = next(a for a in release["urls"] if a["filename"] == wheel)
    raw = get(asset["url"], asset["size"])
    if sha(raw) != asset["digests"]["sha256"] or len(raw) != asset["size"]:
        raise ValueError("publisher wheel digest mismatch")
    with ZipFile(io.BytesIO(raw)) as archive:
        # PySAM Windows wheels may use the CPython extension suffix.
        matches = [n for n in archive.namelist() if n == module or (
            module.endswith(".pyd") and n.startswith(module[:-4] + ".") and n.endswith(".pyd"))]
        if len(matches) != 1:
            raise ValueError(f"{domain} module identity mismatch")
        contents = archive.read(matches[0])
    tag = f"https://api.github.com/repos/{repo}/commits/v{version}"
    commit = json.loads(get(tag, 2 * 1024 * 1024))["sha"]
    fixture = f"https://raw.githubusercontent.com/{repo}/{commit}/{example}"
    input_bytes = get(fixture, 512 * 1024)
    return {"domain": domain, "distribution": dist, "version": version, "metadata_url": metadata,
            "wheel": wheel, "wheel_url": asset["url"], "wheel_bytes": len(raw),
            "publisher_and_recomputed_wheel_sha256": sha(raw), "module_member": matches[0],
            "module_bytes": len(contents), "module_sha256": sha(contents),
            "source_release_tag": f"v{version}", "tag_endpoint": tag, "source_commit": commit,
            "example_url": fixture, "example_bytes": len(input_bytes), "example_sha256": sha(input_bytes),
            "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "installed": False, "model_executed": False}


if __name__ == "__main__":
    rows = [inspect(spec) for spec in SPECS]
    p = HERE / "public_artifacts.json"
    p.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8", newline="\n")
    print([(r["domain"], r["version"], r["wheel_bytes"], r["example_bytes"]) for r in rows])
