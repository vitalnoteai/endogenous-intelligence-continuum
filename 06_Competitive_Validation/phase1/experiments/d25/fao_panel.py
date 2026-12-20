"""Run four published irrigation policies over every complete Phase 2 weather-year and soil."""
import argparse
import csv
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE_ROWS = HERE.parents[2] / "results/crop/final_results.csv"
ARMS = ["native_raw80", "native_raw_tuned", "native_forecast_tuned", "reserve_shortfall_tuned"]
SOILS = ["Loam", "ClayLoam", "SandyLoam"]
YEARS = list(range(1995,2002))
METRICS = ["yield_part_t_ha", "gross_irrigation_mm", "irrigation_mm",
           "biomass_t_ha", "transpiration_mm", "rain_mm"]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs = args.inputs.resolve()
    manifest = json.loads((inputs/"inputs.json").read_text())
    if manifest["commit"] != "227bca87ee9b0e083ee262baf77908e38ba378a0":
        raise ValueError("Expected the pinned FAO source")
    for rel, h in manifest["sha256"].items():
        if digest(inputs/rel) != h:
            raise ValueError(f"Input hash mismatch: {rel}")
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(inputs/"inputs.json", out/"inputs.json")
    with SOURCE_ROWS.open(encoding="utf-8",newline="") as f:
        archived = {(r["arm"],int(r["year"]),r["soil"]):r for r in csv.DictReader(f)}
    cases = [(arm,y,s) for y in YEARS for s in SOILS for arm in ARMS]
    receipt = dict(started_utc=datetime.now(timezone.utc).isoformat(), panel_sha256=digest(Path(__file__)),
        case_runner_sha256=digest(HERE/"fao_case.py"), pinned_inputs_manifest_sha256=digest(inputs/"inputs.json"),
        archived_data_sha256=digest(SOURCE_ROWS), workers=3, python=sys.version, numpy=np.__version__,
        years=YEARS, soils=SOILS, arms=ARMS, platform=platform.platform(), case_count=len(cases),
        scope="Historical complete-weather-year re-execution; uses a reconstructed adapter; the original implementation remains owner-held.")
    (out/"receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
    def execute(case):
        a,y,s=case
        env=dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
        p=subprocess.run([sys.executable,str(HERE/"fao_case.py"),"--inputs",str(inputs),"--year",str(y),
                          "--soil",s,"--arm",a],capture_output=True,text=True,env=env,timeout=45)
        if p.returncode:
            raise RuntimeError(f"{case}: {p.stderr[-2200:]}")
        return json.loads(p.stdout.splitlines()[-1])
    rows={}
    max_abs={a:{m:0. for m in METRICS} for a in ARMS}
    failures=[]
    with ThreadPoolExecutor(max_workers=3) as pool, (out/"observations.csv").open("x",newline="") as f:
        futures=[pool.submit(execute,case) for case in cases]
        writer=None
        for key, future in zip(cases,futures):
            try:
                row=future.result()
            except (RuntimeError,subprocess.SubprocessError) as e:
                failures.append(dict(case=key,reason=str(e)))
                continue
            rows[key]=row
            if writer is None:
                writer=csv.DictWriter(f,fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
            f.flush()
            for m in METRICS:
                max_abs[key[0]][m]=max(max_abs[key[0]][m],abs(row[m]-float(archived[key][m])))
    means={a:{m:float(np.mean([r[m] for (arm,_,_),r in rows.items() if arm==a])) for m in METRICS}
           for a in ARMS if any(k[0]==a for k in rows)}
    contrasts={}
    if len(rows)==len(cases):
        for a in ARMS[:-1]:
            yearly=np.array([np.mean([rows[ARMS[-1],y,s]["yield_part_t_ha"]-rows[a,y,s]["yield_part_t_ha"]
                                      for s in SOILS]) for y in YEARS])
            rng=np.random.default_rng(918221)
            boot=rng.choice(yearly,size=(10000,len(yearly)),replace=True).mean(axis=1)
            contrasts[a]=dict(mean_yield_difference_t_ha=float(yearly.mean()),year_means=yearly.tolist(),
                bootstrap_95_interval=np.quantile(boot,[.025,.975]).tolist(),
                one_sided_yield_lower95=float(np.quantile(boot,.05)))
    archived_match = {a:all(v<=1e-6 for v in max_abs[a].values()) and
                      sum(k[0]==a for k in rows)==len(YEARS)*len(SOILS) for a in ARMS}
    summary=dict(completed_utc=datetime.now(timezone.utc).isoformat(), completed=len(rows),failures=failures,
                 per_arm_means=means,max_absolute_differences_from_archived=max_abs,
                 reproduction_within_1e_minus_6=archived_match,candidate_minus_reference=contrasts,
                 resampling="10,000 paired weather-year cluster resamples. The seven years are the resampling units.")
    (out/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
    print(json.dumps({"completed":len(rows),"failures":len(failures),"match":archived_match}))
    return 0 if not failures and all(archived_match.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
