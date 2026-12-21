"""Descriptive clock-resolution cross-check, preserving every original meter."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import judge


def measurements(results):
    series = []
    for g in sorted(int(p.name) for p in results.iterdir() if p.is_dir() and p.name.isdecimal()):
        for stage in ("first","later"):
            rows=judge.read(results/str(g)/stage/"meters.json")
            items=[sample["cpu_us"] for batch in rows for sample in batch["items"]]
            whole=[m["cpu_us"] for m in rows]
            unresolved=sum(v==0 for v in items)
            bounded=sum(v==0 and 0<batch["cpu_us"]<=5000000
                        for batch in rows for v in (x["cpu_us"] for x in batch["items"]))
            series.append(dict(campaign=g,stage=stage,calls=len(rows),tasks=len(items),
                             unresolved_ticks=unresolved,bounded_by_batch=bounded,
                             item_max_us=max(items),batch_min_us=min(whole),batch_max_us=max(whole),
                             batch_total_us=sum(whole),max_worker_kib=max(m["rss_kib"] for m in rows)))
    return series


if __name__=="__main__":
    results=measurements(Path(sys.argv[1]))
    judge.write(HERE/"evidence/timing.json",results)
    for row in results:
        print(row)

