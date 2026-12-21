"""Build a compact score table from the adjudicated review records."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import judge


def table(reports):
    rows=[]
    for g,report in enumerate(reports,1):
        for name,summary in sorted(report["families"].items()):
            tally=report["shortcuts"][name]
            rows.append(dict(campaign=g,family=name,decision="PASS" if summary["passed"] else "HOLD",
                             shortcuts=tally,**summary))
    return rows


if __name__=="__main__":
    files=sorted((HERE/"evidence").glob("*.review.json.gz"))
    summary=table([judge.read(f) for f in files])
    judge.write(HERE/"evidence/summary.json",summary)
    for row in summary:
        print(row["campaign"],row["family"],row["decision"],row["successes"],row["critical"])

