"""Extract the packaged Sayers pool outflow statistics, using only the standard library."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile


URL = "https://www.hec.usace.army.mil/software/hec-ressim/downloads/hec-ressim-4.1.2-win-x86_64.zip"
ZIP_HASH = "b54c93ab5ff52feb16f53da857793396e325c03f6d6e6aad1aed79c772bca5f5"
EXAMPLES = "HEC-ResSim-4.1.2/Examples/ExampleWatersheds.zip"
EVENT = "BaldEagle_v4.1.2/rss/1993_Nov_Event/"


def read_runs(path):
    with path.open("rb") as stream:
        actual = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            actual.update(chunk)
    if actual.hexdigest() != ZIP_HASH:
        raise ValueError("Unexpected portable release bytes")
    with ZipFile(path) as release:
        raw_examples = release.read(EXAMPLES)
    rows = []
    with ZipFile(io.BytesIO(raw_examples)) as examples:
        for alternative in ["NoDSOps---0", "OldOps----0", "WithDSOps-0"]:
            prefix = EVENT + "rss/" + alternative
            raw = examples.read(prefix + ".rssout")
            log = examples.read(prefix + ".log")
            if f"ResSim Compute Complete for {alternative}".encode() not in log:
                raise ValueError("Packaged run lacks a completion marker")
            pattern = rb"STR=REG\|~E9:F\|Flow-OUT\s+\{=\[D\s+ID=\d+\s+\{\[=4\s+D=([^\r\n]+)"
            (record,) = re.findall(pattern, raw)
            avg, low, high, n = map(float, record.rstrip(b",").split(b","))
            rows.append({
                "alternative": alternative, "mean_cfs": avg, "min_cfs": low, "max_cfs": high,
                "hourly_observations_including_lookback": int(n),
                "summary": prefix + ".rssout", "summary_sha256": hashlib.sha256(raw).hexdigest(),
                "log": prefix + ".log", "log_sha256": hashlib.sha256(log).hexdigest(),
            })
        dss_hash = hashlib.sha256(examples.read(EVENT + "simulation.dss")).hexdigest()
    return {
        "domain": "D05", "software": "HEC-ResSim 4.1.2", "release_url": URL,
        "release_sha256": ZIP_HASH, "examples_member": EXAMPLES,
        "examples_sha256": hashlib.sha256(raw_examples).hexdigest(), "dss_sha256": dss_hash,
        "observation_type": "recalculated_from_publisher_distributed_simulation_outputs",
        "fresh_simulator_execution": False, "whole_system_matched_comparison": False,
        "watershed": "Bald Eagle", "event": "1993_Nov_Event", "location": "Sayers-Pool",
        "parameter": "Flow-OUT", "time_step": "1 hour",
        "lookback_start": "24Nov1993 2400", "evaluation_start": "27Nov1993 1400",
        "end": "05Dec1993 1200", "rows": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("portable_zip", type=Path)
    print(json.dumps(read_runs(parser.parse_args().portable_zip), indent=2, allow_nan=False))
