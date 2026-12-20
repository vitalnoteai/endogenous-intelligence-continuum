"""Load only the registered local bundle, run native arms and project selected measurements."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from ... import research
from ...kit.engine import digest, need
from .. import control
from .instruments import FACTORS

BUNDLE = "74b1c9c19e1a2265e4ca54453982bb721131d1413297cdd6d581332a8c2890f3"
REGISTRY = "06_Competitive_Validation/provenance/domain_smoke/execution_registry.csv"
HERE = Path(__file__).resolve().parent


def source_file():
    return Path(os.getenv("EIC_NATIVE_ARCHIVE", Path.home() / "Downloads" / "Thirty_System_Source_Archives(2).zip"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Panel:
    def __init__(self):
        source = source_file()
        need(source.is_file(), "Set EIC_NATIVE_ARCHIVE to the original Thirty System Source Archives ZIP.")
        need(source.stat().st_size == 183539316, "Unexpected native archive size.")
        data = source.read_bytes()
        need(sha(data) == BUNDLE, "Native archive integrity failure.")
        csv_text = research._read(REGISTRY).decode("utf-8-sig")
        registry = {r["domain_id"]: r for r in csv.DictReader(io.StringIO(csv_text))}
        checkpoint = json.loads(research._read(research.PHASE + "/checkpoint.json"))
        meta = {r["domain"]: r for r in checkpoint["domains"]}
        need(set(registry) == set(meta) == set(FACTORS) and len(meta) == 30 and
             checkpoint["bundle_sha256"] == BUNDLE, "Incomplete instrument registry.")
        self.entries, self.archives = {}, {}
        with ZipFile(io.BytesIO(data)) as outer:
            for d, row in registry.items():
                a, k = row["archive_sha256"], row["kernel_sha256"]
                need(a == meta[d]["archive_sha256"] and k == meta[d]["kernel_sha256"],
                     f"{d} archive identity mismatch.")
                if a not in self.archives:
                    items = [v for v in outer.namelist() if Path(v).name == row["archive"]]
                    need(len(items) == 1, "Missing or ambiguous archive.")
                    self.archives[a] = outer.read(items[0])
                inner = self.archives[a]
                with ZipFile(io.BytesIO(inner)) as pack:
                    need(sha(inner) == a and sha(pack.read(row["kernel"])) == k, f"Wrong kernel for {d}.")
                goals = meta[d]["mechanism_diagnostic"]["directionally_interpreted_observations"]
                self.entries[d] = dict(name=meta[d]["name"], kernel=k, archive=a, factor=FACTORS[d],
                                       goals={g["endpoint"]: g["direction"] for g in goals})
        need(len(self.archives) == 28, "Incorrect shared kernel grouping.")
        self.fingerprint = digest(self.entries)

    def execute(self, d, batch, reverse=False):
        entry = self.entries[d]
        with TemporaryDirectory(prefix="eic-arm-") as folder:
            root = Path(folder)
            (root / "source.zip").write_bytes(self.archives[entry["archive"]])
            env = {k: v for k, v in os.environ.items() if k.upper() in {
                "PATH", "SYSTEMROOT", "WINDIR", "SYSTEMDRIVE", "LD_LIBRARY_PATH", "LANG"}}
            env.update(HOME=folder, TEMP=folder, TMP=folder, TMPDIR=folder, USERPROFILE=folder,
                       MPLCONFIGDIR=folder, MPLBACKEND="Agg", PYTHONHASHSEED="0", PYTHONUTF8="1",
                       OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMBA_NUM_THREADS="1")
            try:
                command = [sys.executable, "-P", "-B", "-s", str(HERE / "child.py"), d]
                proc = subprocess.run(command + (["--reverse"] if reverse else []),
                                      cwd=folder, env=env, text=True, encoding="utf-8", errors="replace",
                                      capture_output=True, input=json.dumps(batch), timeout=480)
            except subprocess.TimeoutExpired:
                raise ValueError(f"{d} exceeded the native execution deadline.") from None
            if proc.returncode:
                tail = proc.stderr.strip().splitlines()
                raise ValueError(f"{d} failed in the native worker. " + (tail[-1][:260] if tail else "No output."))
            record = json.loads(proc.stdout)
        need(record["domain"] == d and record["kernel"] == entry["kernel"] and
             [(v["seed"], v["dose"]) for v in record["results"]] == list(map(tuple, batch)), "Wrong native response.")
        for pair in record["results"]:
            inputs = []
            for arm in ("reference", "probe"):
                result = pair[arm]
                selected = {key: result["values"].get(key) for key in entry["goals"]}
                need(all(type(v) in (bool, int, float) and math.isfinite(v) for v in selected.values()),
                     f"{d} missing or nonfinite endpoint.")
                result["all_scalars_hash"] = digest(result["values"])
                result["values"] = selected
                inputs.append(result["workload_hash"])
            need(inputs[0] == inputs[1], f"{d} recorded different common inputs.")
            need(pair["reference"]["setting"] != pair["probe"]["setting"], f"{d} unchanged treatment.")
        return record["results"]

    def run(self, batches, stage, *, workers=4, on_result=None, reverse=False):
        results, failures = {}, {}
        with ThreadPoolExecutor(max_workers=workers) as executor:
            work = {executor.submit(self.execute, d, batch, reverse): d for d, batch in batches.items()}
            try:
                for future in as_completed(work):
                    d = work[future]
                    control.checkpoint(f"{stage} · {len(results) + len(failures) + 1}/{len(work)} · {d}")
                    try:
                        results[d] = future.result()
                    except (OSError, ValueError) as exc:
                        failures[d] = str(exc)
                    else:
                        if on_result:
                            on_result(d, results[d])
            finally:
                for pending in work:
                    pending.cancel()
        need(not failures, "Incomplete native panel. " + " | ".join(failures.values())[:2600])
        return {d: results[d] for d in batches}
