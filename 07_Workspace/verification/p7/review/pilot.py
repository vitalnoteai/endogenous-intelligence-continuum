"""Raw planning-only target selection on the eligible exact-key ancestor."""
from collections import defaultdict
from hashlib import sha256
from statistics import median
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from conventional import read, encode
from p4_interpreter import require

PILOT = "c5ebffce1076c46d1463f0405000f67ef02e740f3a337f1e112b81cf89774dcb"


def study(cases):
    require(len(cases) == 72, "wrong pilot size")
    families = defaultdict(list)
    for c in cases:
        require(len({tuple(row) for row in c["rows"]}) == len(c["rows"]) == 3072,
                "ancestor keys must be unique in the planning set")
        loss = [i * j for i,j in zip(c["winners"],c["regret"],strict=True)]
        require(len(loss)==3072 and sum(c["winners"])==1536,"wrong planning balance")
        tails = [sum(loss)]
        for value in loss[:512]:
            tails.append(tails[-1]-value)
        observations = {}
        for gap in (4,8):
            for pct in (8,9,10):
                # Scheduling is charged once before the first probe.
                hit = lambda i: 100*tails[max(i-1,0)] <= (100-pct)*tails[0]
                observations[f"gap{gap}_reduction{pct}"] = next(
                    (i for i in range(gap,513,gap) if hit(i-gap) and hit(i)),None)
        families[c["family"]].append(dict(group=c["group"], initial=tails[0]/3072,
                                         terminal=tails[511]/3072,attainment=observations))
    report = {}
    for name, records in families.items():
        require(len(records)==24,"wrong task count")
        counts = {}
        for key in records[0]["attainment"]:
            data = [r["attainment"][key] for r in records if r["attainment"][key] is not None]
            counts[key] = dict(reached=len(data), smallest=min(data), middle=median(data), largest=max(data))
        report[name] = dict(lineages=records,counts=counts,median_initial=median(r["initial"] for r in records))
    return report


if __name__=="__main__":
    path,output=map(Path,sys.argv[1:])
    require(sha256(path.read_bytes()).hexdigest()==PILOT,"different planning tasks")
    output.write_bytes(encode(study(read(path))))
