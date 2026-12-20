"""Trace the entity actually excluded by the D30 simulator's hub-outage condition."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "protocol.json").read_bytes())


def observe(archive):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != P["archive_sha256"]:
        raise ValueError("Unexpected D30 archive")
    with ZipFile(archive) as z, tempfile.TemporaryDirectory() as temp:
        (Path(temp) / "financial_engine.py").write_bytes(z.read(P["member"]))
        sys.path.insert(0, temp)
        import financial_engine as model

        original_route = model.path_for
        rows = []
        for design in P["architectures"]:
            for scenario in ("normal", "hub_outage"):
                _, adjacency = model.make_network(design)
                shared_hub = model.N
                require_hub = set(range(model.N)).issubset(adjacency[shared_hub])
                counts = Counter()

                def trace_route(origin, destination, remaining, neighbors, banned, *args, **kwargs):
                    counts[tuple(sorted(banned))] += 1
                    return original_route(origin, destination, remaining, neighbors, banned, *args, **kwargs)

                model.path_for = trace_route
                model.DESIGNS[design]["contagion_gate"] = True
                run = model.simulate(design, scenario, P["seeds"][0], retain_events=True)
                blocked = set().union(*counts)
                rows.append(dict(design=design, scenario=scenario, seed=P["seeds"][0],
                                 common_hub_id=shared_hub, common_hub_adjacent_to_all_banks=require_hub,
                                 excluded_node_ids=sorted(blocked),
                                 excluded_ids_present_in_topology=sorted(blocked.intersection(adjacency)),
                                 calls_by_excluded_ids=[dict(nodes=list(nodes), calls=n) for nodes, n in sorted(counts.items())],
                                 outage_window_settled=sum(h["settled"] for h in run["balance_audit"][22:39]),
                                 outage_window_end_backlog=run["balance_audit"][38]["queue"]))
    return {
        "scope": "Post-run source diagnostic, same consortium input signal for both architectures.",
        "source": P["kernel_sha256"],
        "interpretation": "The authored outage derates the star processor, but the hybrid outage excludes a node that does not exist on its topology. The common hub connects to all 16 banks on both layouts. This event cannot establish relative performance under the same physical hub failure.",
        "rows": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(observe(args.archive), f, indent=2)
        f.write("\n")
