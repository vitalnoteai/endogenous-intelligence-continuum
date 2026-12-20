"""Extract a weather-only demand floor independently of dispatch decisions."""
import argparse
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "causal_experiments"))
from common import fingerprint
from run import native


def extract(archive):
    study = json.loads(gzip.decompress((HERE / "observations.json.gz").read_bytes()))
    with native(archive, "D25") as (m, reg):
        if reg["registered_kernel_sha256"] != study["kernel_sha256"]:
            raise ValueError("Weather generator identity")
        records = []
        for case in study["cases"]:
            w = m.weather(case["seed"], "normal")
            if fingerprint(w) != case["weather_sha256"]:
                raise ValueError("Weather commitment differs")
            records.append({"seed": case["seed"], "weather_sha256":case["weather_sha256"],
                            "et0_mm": list(map(float,w["et0"])), "rain_mm": list(map(float,w["rain"]))})
        return {"crop_coefficients": [m.kc(day) for day in range(m.DAYS)], "weather":records}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--capture", type=Path)
    args = parser.parse_args()
    content = json.dumps(extract(args.archive.resolve()), sort_keys=True, allow_nan=False).encode()
    if args.capture:
        with args.capture.open("xb") as f:
            f.write(gzip.compress(content,mtime=0))
    elif gzip.decompress((HERE/"weather.json.gz").read_bytes()) != content:
        raise ValueError("Weather replay differs")
