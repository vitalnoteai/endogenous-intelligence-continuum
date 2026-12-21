import argparse
import collections
import itertools
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from custodian import digest, encode, load, sha, check
import quality


def assess(projects, first, later):
    stats = collections.Counter()
    table = {k:collections.Counter() for k in "ABCDE"}
    changes = collections.Counter()
    for i,(project, a, b) in enumerate(zip(projects, first, later, strict=True)):
        pair = quality.project(project, (a,b))
        t = table[project["family"]]
        if pair == ("exact","exact"):
            t["passed"] += 1
        else:
            t["missed"] += 1
            changes[str(project["family"])+"/"+str(project["group"])] = pair
        for stage,p in enumerate(pair):
            stats[p] += 1
            t[str(stage)+"."+p] += 1
    return dict(stages=dict(stats), projects={k:dict(v) for k,v in table.items()}, misses=dict(changes))


if __name__ == "__main__":
    home = Path(__file__).resolve().parent
    g = str(int(sys.argv[1]))
    ret = home/"custody"/g
    check((ret/"RETIRED.json").is_file(),"Not retired")
    tasks = load(ret/"projects.json.gz")
    answers = [load(home/"results"/g/s/"answers.json.gz") for s in ("first","later")]
    summary = assess(tasks,*answers)
    print(summary["projects"])
    print(summary["stages"])
    print(collections.Counter(a["reason"] for a in itertools.chain(*answers) if a["status"]!="delivered").most_common(15))
