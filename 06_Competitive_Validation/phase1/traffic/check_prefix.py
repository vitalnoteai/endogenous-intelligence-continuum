"""Compare raw actions, displayed signals and vehicle state for independent controller replays."""
import argparse
import collections
import json
from pathlib import Path
import stock


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    stock.fetch(args.inputs)
    seed=stock.P["seeds"][0]
    diagnostics={}
    traces=[]
    for arm in stock.P["arms"]:
        native,native_actions,_,h=stock.evaluate(args.inputs,seed,arm,False)
        direct,direct_actions,_,hh=stock.evaluate(args.inputs,seed,arm,True)
        native=native[:len(direct)]
        native_actions=native_actions[:len(direct_actions)]
        if h!=hh:
            raise ValueError("Prefix routes differ")
        obs=sum(n["state"]==d["state"] for n,d in zip(native_actions,direct_actions))
        acts=sum(n["index"]==d["index"] for n,d in zip(native_actions,direct_actions))
        phases=sum(n["signal_phase"]==d["signal_phase"] for n,d in zip(native_actions,direct_actions))
        lamps=sum(n["displayed_state"]==d["displayed_state"] for n,d in zip(native,direct))
        full=sum(n==d for n,d in zip(native,direct))
        for n,d in zip(native_actions,direct_actions):
            traces.append(dict(arm=arm,seed=seed,time_s=n["time_s"],native_action=n["index"],direct_action=d["index"],
                native_phase=n["signal_phase"],direct_phase=d["signal_phase"],native_obs=n["state"],direct_obs=d["state"]))
        diagnostics[arm]=dict(seed=seed,seconds=len(direct),decisions=len(direct_actions),
            matching_actions=acts,matching_phase_indices=phases,matching_observations=obs,matching_displayed_lamps=lamps,
            matching_complete_seconds=full,native_action_histogram=dict(sorted(collections.Counter(n["index"] for n in native_actions).items())),
            first_physical_difference=next(({"time_s":n["time_s"],"native":n,"direct":d}
                for n,d in zip(native,direct) if n!=d),None))
    stock.run.compressed_csv(args.output/"actions.csv.gz",traces)
    result=dict(stock_sha256=stock.run.sha(Path(stock.__file__)),audit_sha256=stock.run.sha(Path(__file__)),
                scope="Fresh paired prefix evaluations. Records action parity separately from sensor and physical-state parity.",
                parity=diagnostics)
    (args.output/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({a:{k:r[k] for k in ["matching_actions","matching_phase_indices","matching_displayed_lamps",
                     "matching_observations","matching_complete_seconds"]} for a,r in diagnostics.items()}))


if __name__=="__main__":
    main()
