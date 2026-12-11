"""Check the saved Sayers outlet replay offline, including the entire archived vector."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import statistics
import struct


HERE = Path(__file__).resolve().parent
# SHA-256 of the 253 published (HEC minute, original flow) pairs as big-endian int32, float64.
ARCHIVED_VECTOR = "39f660fe12fcba7ecb486b14dd68d7e895fe2b738d2e77252780e026905d285b"
STEPS = (
    ("original_published_outlet", 2, 253),
    ("erase_outlet", 2, 0),
    ("independent_absence_check", 0, 0),
    ("compute_original_alternative", None, None),
    ("independent_fresh_outlet", 2, 253),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(receipt):
    spec = json.loads((HERE / "protocol.json").read_text())
    require((receipt["protocol"], receipt["archive_sha256"]) == (spec["id"], spec["release_sha256"]), "Protocol or archive mismatch")
    sources = receipt["source_files_sha256"]
    require(set(sources) == {"WatershedReplay.java", "OutletRecords.java", "protocol.json", "replay.py"}, "Source set mismatch")
    for name, digest in sources.items():
        source = (HERE / name).read_bytes().replace(b"\r\n", b"\n")
        require(hashlib.sha256(source).hexdigest() == digest, "Source mismatch in " + name)
    hashes = [receipt[key + "_dss_sha256"] for key in ("original", "depleted", "regenerated")]
    require(len(set(hashes)) == 3 and all(re.fullmatch("[0-9a-f]{64}", h) for h in hashes), "DSS state hashes invalid")
    require(len(receipt["steps"]) == len(STEPS), "Missing or extra execution step")
    for record, expected in zip(receipt["steps"], STEPS):
        require((record["step"], record.get("dss_block_count"), record.get("observations")) == expected,
                "Unexpected step order or record counts at " + expected[0])
        require(record["process_exit"] == 0 and re.fullmatch("[0-9a-f]{64}", record["raw_log_sha256"]), "Unsuccessful or unidentified process")
    require(receipt["steps"][1]["dss_erase_status"] == 0, "DSS erase failed")
    messages = receipt["steps"][3]["engine_diagnostics"]
    require(messages[-3:] == ["Computing Regulated Flow", "Saving output", "COMPUTE_STATUS 0"], "Compute did not solve and save")
    points = receipt["points"]
    require(receipt["columns"] == ["HEC_minute", "archived_flow_cfs", "fresh_flow_cfs"], "Column mismatch")
    require(len(points) == spec["expected_observations"] == 253, "Unexpected number of flow observations")
    archived = bytearray()
    for (minute, original, fresh), expected in zip(points, range(49387680, 49402801, 60), strict=True):
        require(type(minute) is int and minute == expected, "Invalid HEC minute")
        require(struct.pack(">d", original) == struct.pack(">d", fresh), "Different flow at minute " + str(minute))
        archived.extend(struct.pack(">id", minute, original))
    require(hashlib.sha256(archived).hexdigest() == ARCHIVED_VECTOR, "Published point vector mismatch")
    flows = [row[1] for row in points]
    stats = [min(flows), statistics.mean(flows), max(flows)]
    require(stats == receipt["original_min_mean_max_cfs"] == receipt["fresh_min_mean_max_cfs"], "Summary flow mismatch")
    require(receipt["timestamps_matched"] == receipt["binary_equal_flow_values"] == len(points), "Summary count mismatch")
    require(receipt["max_absolute_error_cfs"] == receipt["mean_absolute_error_cfs"] == 0, "Summary error mismatch")
    require(receipt["native_D05_paired"] is False and receipt["superiority"] is False, "Invalid competitive scope")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path, nargs="?", default=HERE / "fresh.json")
    args = parser.parse_args()
    verify(json.loads(args.receipt.read_text()))
    print("Verified all 253 Sayers timestamps and flows, five execution steps, and the reported zero error.")
