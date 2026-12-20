"""Run DISPLIB's official verifier on published Siemens freight dispatch schedules."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile

from lxml import html

REV = "66cd9b8cdd33985c5a26c3c80cb89892f8c60d3e"
BASE = f"https://raw.githubusercontent.com/displib/displib.github.io/{REV}/"
VERIFIER_HASH = "803061a81a8c7ce221f63919c42e536f48fe1e3d09e727812f80577c0b807623"


def get(path):
    with urlopen(BASE + path, timeout=30) as fp:
        return fp.read()


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def verify():
    listing = get("index.html")
    archive = get("displib_verify_v0_3.zip")
    if sha(archive) != VERIFIER_HASH:
        raise ValueError("DISPLIB verifier archive differs")
    with tempfile.TemporaryDirectory() as tmp, ZipFile(io.BytesIO(archive)) as z:
        Path(tmp, "displib_verify.py").write_bytes(z.read("displib_verify.py"))
        sys.path.insert(0, tmp)
        import displib_verify as validator
        rows = []
        for tr in html.fromstring(listing).xpath("//tr[@class='instancerow']"):
            links = tr.xpath("./td/a | ./td/strong/a")
            if links and links[0].text_content().startswith("smi_"):
                problem, best = links
                rows.append((problem.text_content(), problem.get("href"), best.get("href"),
                             int(best.text_content()), tr.xpath("string(./td/abbr)")))

        def evaluate(row):
            name, instance_path, solution_path, listed, team = row
            instance_data, solution_data = get(instance_path), get(solution_path)
            problem = validator.parse_problem(json.loads(instance_data))
            solution = validator.parse_solution(json.loads(solution_data))
            score = validator.verify_solution(problem, solution)
            if score != listed or score != solution.objective_value:
                raise ValueError(f"{name} score differs")
            return dict(instance=name, team=team, train_count=len(problem.trains), verified_events=len(solution.events),
                        delay_objective=score, instance_path=instance_path, schedule_path=solution_path,
                        instance_sha256=sha(instance_data), schedule_sha256=sha(solution_data))

        if len(rows) != 21 or len({r[0] for r in rows}) != len(rows):
            raise ValueError("Pinned freight instance family differs")
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(evaluate, rows))
    return dict(source=f"https://github.com/displib/displib.github.io/tree/{REV}", index_sha256=sha(listing),
                verifier_archive_sha256=VERIFIER_HASH, scope="Published best schedules on DISPLIB's smi_close and "
                "smi_headway families. The verifier executes locally; optimizer runtime is unmeasured. The native "
                "D21 network, freight inputs, and TPS.live were unavailable for a matched comparison.", cases=results)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    record = verify()
    with args.output.open("x", encoding="utf-8", newline="\n") as fp:
        json.dump(record, fp, indent=2)
        fp.write("\n")
    print(f"Official verifier accepted {len(record['cases'])} published freight dispatch schedules.")
