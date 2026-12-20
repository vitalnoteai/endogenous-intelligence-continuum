"""Compact, reproducible sensitivity and application summary."""
from pathlib import Path
import sys
from statistics import median

sys.path.insert(0,str(Path(__file__).resolve().parent))
import score
import laws


def compact(reviews):
    entries = []
    for result in reviews:
        for f in laws.FAMILIES:
            row = result["families"][f]
            arm = row["design"]
            raw = row["raw"]
            trials = [r["ticks"] for r in raw]
            native = [y["native"]["numerator"]/y["native"]["denominator"] for x in raw for y in x["sites"]]
            informed = row["diagnostics"]["informed"]
            entries.append(dict(campaign=result["generation"],family=f,passed=row["passed"],
                               enrolled_sites=3,groups=len(raw),complete=row["complete_at_exact_optimum"],
                               unit=row["unit"],median_native=median(native),
                               total_ticks=row["prices_in_128ths"],tests=row["tests"],
                               median_credits={k:median([r[k] for r in trials])/128 for k in trials[0]},
                               fees=arm["fees"],queries=[{k:len(v) for k,v in site.items()} for site in arm["probes"]],
                               adaptive=row["diagnostics"]["adaptive"],
                               known_layout_lower_cost=sum(informed["per_site_query_lower_bound"])+3,
                               known_layout_bound_attained=all(informed["attained"]),
                               sensitivity=row["diagnostics"]["price_sensitivity"]))
    return entries


def overview(reviews):
    data = compact(reviews)
    for g in range(1,len(reviews)+1):
        selected = [r for r in data if r["campaign"]==g]
        print("Campaign",g,"demonstrated",sum(r["passed"] for r in selected))
        for comparator in ("parent","original","external"):
            print(comparator,"range",min(r["tests"][comparator]["median"] for r in selected),
                  max(r["tests"][comparator]["median"] for r in selected))
        print("Exact known layout lower bound",min(r["known_layout_lower_cost"] for r in selected),
              max(r["known_layout_lower_cost"] for r in selected),sum(r["known_layout_bound_attained"] for r in selected))
        print("Adaptive range",min(r["adaptive"]["minimum"] for r in selected),
              max(r["adaptive"]["maximum"] for r in selected))
        for i, scenario in enumerate(selected[0]["sensitivity"]):
            print(scenario["denominator"],scenario["setup_credits"],
                  sum(all(row["sensitivity"][i]["improvement"][ref]>margin
                          for ref,margin in score.MARGIN.items()) for row in selected))
    return data


if __name__ == "__main__":
    where = Path(__file__).resolve().parent
    reviews = [score.load(where/f"evidence/{i}.review.json.gz") for i in (1,2,3)]
    score.write(where/"evidence/summary.json",overview(reviews))

