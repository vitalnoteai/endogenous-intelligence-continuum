"""Execute the pinned RESCO fixed-time and max-pressure controllers in native SUMO."""
import __future__
import argparse
import ast
import csv
import gzip
import hashlib
import importlib.metadata
import io
import itertools
import json
import logging
import math
import os
import platform
import statistics
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "protocol.json").read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs(directory):
    for rel, expected in P["source_sha256"].items():
        path = directory / rel
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            url = f"https://raw.githubusercontent.com/Pi-Star-Lab/RESCO/{P['commit']}/resco_benchmark/{rel}"
            with urllib.request.urlopen(url, timeout=30) as response:
                data = response.read()
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError(f"Source hash mismatch: {rel}")
            path.write_bytes(data)
        if sha(path) != expected:
            raise ValueError(f"Source hash mismatch: {rel}")


def policies(directory, sumo):
    import numpy as np
    import traci.constants as tc
    import yaml
    class Config(dict):
        __getattr__ = dict.__getitem__
    defaults = yaml.safe_load((directory/"config/config.yaml").read_text())["(project)"]["(profiles)"]["(default)"]
    site = yaml.safe_load((directory/"config/signal.yaml").read_text())[P["case"]]
    cfg = Config(defaults, **site)
    cfg["directions"] = {name:i for i,name in enumerate(defaults["directions"])}
    # Load the actual upstream definitions. The omitted Agent base only sets a Torch
    # device for learners; neither static controller uses a Torch device or trains.
    ns = dict(cfg=cfg, traci=sumo, tc=tc, np=np, Agent=object, islice=itertools.islice,
              permutations=itertools.permutations, factorial=math.factorial, logger=logging.getLogger(__name__))
    selected = {
        "utils/utils.py": ["permutations_without_rotations"],
        "traffic_signal.py": ["create_yellows", "Vehicle", "Lane", "Observation", "Signal"],
        "mdp_options/states.py": ["mplight"],
        "agents/static/fixed.py": ["FixedAgent"],
        "agents/static/maxwave.py": ["WaveAgent"],
        "agents/static/maxpressure.py": ["MaxAgent"]}
    for rel, names in selected.items():
        source = directory / rel
        module = ast.parse(source.read_text(encoding="utf-8"))
        definitions = [n for n in module.body if getattr(n, "name", None) in names]
        if {n.name for n in definitions} != set(names):
            raise ValueError(f"Missing pinned upstream definition in {rel}")
        tree = ast.Module(body=definitions, type_ignores=[])
        exec(compile(tree, str(source), "exec", flags=__future__.annotations.compiler_flag), ns)
    return cfg, ns


def compressed_csv(path, rows):
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    path.write_bytes(gzip.compress(buf.getvalue().encode(),mtime=0))


def capture(source, output):
    import libsumo as sumo
    if importlib.metadata.version("libsumo") != P["sumo"]:
        raise ValueError("libsumo version differs from the protocol")
    cfg, ns = policies(source, sumo)
    scenario = source / "environments" / P["case"]
    routes = scenario / "cologne1.rou.xml"
    trips = ET.parse(routes).getroot().findall("trip")
    planned = {x.get("id"):float(x.get("depart")) for x in trips}
    if len(planned) != len(trips) or len(trips) != P["scheduled_trips"]:
        raise ValueError("Unexpected trip IDs or demand")
    output.mkdir(parents=True, exist_ok=False)
    time_rows, trip_rows = [], []
    emission_classes = set()
    for seed, arm in itertools.product(P["seeds"],P["arms"]):
        with tempfile.TemporaryDirectory() as scratch:
            tripfile = Path(scratch)/"tripinfo.xml"
            sumo.start(["sumo","-c",str(scenario/"cologne1.sumocfg"),"--seed",str(seed),
                "--begin",str(P["start_s"]),"--end",str(P["cutoff_s"]+P["drain_limit_s"]),
                "--step-length","1","--time-to-teleport","-1","--extrapolate-departpos","true","--eager-insert",
                "--tripinfo-output",str(tripfile),"--tripinfo-output.write-unfinished","true",
                "--tripinfo-output.write-undeparted","true","--device.emissions.probability","1",
                "--no-step-log","true","--duration-log.disable","true"])
            try:
                signal_id, = sumo.trafficlight.getIDList()
                signal = ns["Signal"](sumo,signal_id)
                signal.signals = {signal_id:signal}
                signal.observe()
                controller = (ns["FixedAgent"]((0,len(signal.green_phases)), signal_id)
                              if arm == "FIXED" else ns["MaxAgent"]())
                emission_classes.add(sumo.vehicletype.getEmissionClass("pkw"))
                lanes = list(sumo.lane.getIDList())
                departed = arrived = 0
                for second in range(P["start_s"], P["cutoff_s"]+P["drain_limit_s"]):
                    if (second-P["start_s"]) % cfg.step_length == 0:
                        observation = ns["mplight"](signal.signals)[signal_id]
                        signal.switch_phase(controller.act(observation))
                    sumo.simulationStep()
                    signal.step()
                    if (second+1-P["start_s"]) % cfg.step_length == 0:
                        signal.observe()
                    departed += sumo.simulation.getDepartedNumber()
                    arrived += sumo.simulation.getArrivedNumber()
                    active = sumo.vehicle.getIDCount()
                    if active != departed-arrived:
                        raise ValueError("Inserted, arrived and active vehicle counts disagree")
                    time_rows.append(dict(seed=seed,arm=arm,time_s=second+1,departed=departed,
                        arrived=arrived,on_road=active,halted=sum(sumo.lane.getLastStepHaltingNumber(l) for l in lanes),
                        teleport_starts=sumo.simulation.getStartingTeleportNumber(),
                        teleport_ends=sumo.simulation.getEndingTeleportNumber()))
                    if second+1 >= P["cutoff_s"] and arrived == len(planned):
                        break
            finally:
                sumo.close()
            seen = set()
            for item in ET.parse(tripfile).getroot().findall("tripinfo"):
                vehicle = item.get("id")
                if vehicle in seen or vehicle not in planned:
                    raise ValueError("Unexpected tripinfo identity")
                seen.add(vehicle)
                emission = item.find("emissions")
                departed_at, arrived_at = float(item.get("depart")), float(item.get("arrival"))
                trip_rows.append(dict(seed=seed,arm=arm,vehicle=vehicle,scheduled_s=planned[vehicle],
                    depart_s=departed_at,arrival_s=arrived_at,duration_s=float(item.get("duration")),
                    depart_delay_s=float(item.get("departDelay")),waiting_s=float(item.get("waitingTime")),
                    time_loss_s=float(item.get("timeLoss")),co2_mg=float(emission.get("CO2_abs"))
                    if emission is not None else 0.,vaporized=item.get("vaporized","")))
            if seen != set(planned):
                raise ValueError("Scheduled IDs missing from finalized or unfinished trip records")
        print(f"{arm} seed {seed}: {arrived}/{len(planned)} arrivals",flush=True)
    compressed_csv(output/"seconds.csv.gz", time_rows)
    compressed_csv(output/"trips.csv.gz", trip_rows)
    receipt = dict(protocol_sha256=sha(HERE/"protocol.json"),runner_sha256=sha(Path(__file__)),
        python=sys.version,platform=platform.platform(),emission_classes=sorted(emission_classes),
        packages={k:importlib.metadata.version(k) for k in ["libsumo","traci","sumolib","sumo-data","numpy","PyYAML"]})
    (output/"environment.json").write_text(json.dumps(receipt,indent=2)+"\n")


def summarize(output):
    def read(name):
        with gzip.open(output/name,"rt",encoding="utf-8",newline="") as f:
            return list(csv.DictReader(f))
    seconds,trips = read("seconds.csv.gz"),read("trips.csv.gz")
    result = {}
    for seed, arm in itertools.product(P["seeds"],P["arms"]):
        group = [r for r in seconds if r["arm"]==arm and int(r["seed"])==seed]
        journeys = [r for r in trips if r["arm"]==arm and int(r["seed"])==seed]
        cutoff, = [r for r in group if int(r["time_s"])==P["cutoff_s"]]
        final = group[-1]
        if len(journeys)!=P["scheduled_trips"] or len({r["vehicle"] for r in journeys})!=len(journeys):
            raise ValueError("Incomplete trip panel")
        if [int(r["time_s"]) for r in group]!=list(range(P["start_s"]+1,int(final["time_s"])+1)):
            raise ValueError("Incomplete seconds")
        arrived = [r for r in journeys if float(r["arrival_s"])>=0]
        teleports=sum(int(r["teleport_starts"])+int(r["teleport_ends"]) for r in group)
        # SUMO marks some never-inserted or unfinished trips "end" when writing
        # tripinfo at close. Their negative arrival timestamps are right censoring.
        invalid_removal = any(r["vaporized"] not in ("","false","0")
                              and not (r["vaporized"]=="end" and float(r["arrival_s"])<0) for r in journeys)
        if len(arrived)!=int(final["arrived"]) or invalid_removal:
            raise ValueError("Unexpected trip removal or completion mismatch")
        checkpoints={}
        for name,row in (("cutoff",cutoff),("final",final)):
            t=int(row["time_s"])
            inserted=sum(0<=float(r["depart_s"])<t for r in journeys)
            completed=sum(0<=float(r["arrival_s"])<t for r in journeys)
            if inserted!=int(row["departed"]) or completed!=int(row["arrived"]):
                raise ValueError("Tripinfo and per-second events disagree")
            checkpoints[name]=dict(time_s=t,scheduled=len(journeys),arrived=completed,on_road=inserted-completed,
                                    uninserted=len(journeys)-inserted)
        total_obs_s=len(group)
        queue_seconds=sum(int(r["halted"]) for r in group)
        elapsed=int(final["time_s"])-P["cutoff_s"]
        all_elapsed=[(float(r["arrival_s"]) if float(r["arrival_s"])>=0 else int(final["time_s"]))-
                     float(r["scheduled_s"]) for r in journeys]
        result[f"{arm}/{seed}"]=dict(**checkpoints,observed_after_cutoff_s=elapsed,
            clearance_s_after_cutoff=elapsed if len(arrived)==len(journeys) else None,
            all_offered_mean_elapsed_lower_bound_s=statistics.mean(all_elapsed),
            halted_vehicle_seconds=queue_seconds,mean_halted=queue_seconds/total_obs_s,
            max_halted=max(int(r["halted"]) for r in group),
            insertion_delay_mean_s=statistics.mean(float(r["depart_delay_s"]) for r in arrived),
            scheduled_to_arrival_mean_s=statistics.mean(float(r["arrival_s"])-float(r["scheduled_s"]) for r in arrived),
            waiting_mean_s=statistics.mean(float(r["waiting_s"]) for r in arrived),
            co2_kg=sum(float(r["co2_mg"]) for r in journeys)/1e6,
            teleport_starts=sum(int(r["teleport_starts"]) for r in group),
            teleport_ends=sum(int(r["teleport_ends"]) for r in group),zero_teleport_gate=teleports==0)
    return dict(evidence="Simulated public passenger traffic; reference only. No D20 execution.",runs=result)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs",type=Path,help="scratch directory for pinned benchmark inputs; omit for arithmetic replay")
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    if args.inputs:
        inputs(args.inputs)
        capture(args.inputs.resolve(), args.output)
    summary=summarize(args.output)
    target=args.output/"summary.json"
    if args.inputs:
        target.write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
    elif summary!=json.loads(target.read_bytes()):
        raise SystemExit("Traffic result replay differs")
    passed=sum(r["zero_teleport_gate"] for r in summary["runs"].values())
    print(f"Verified trip accounting for {len(summary['runs'])} traffic runs; {passed} passed the zero-teleport gate")
    if passed!=len(summary["runs"]):
        sys.exit(1)
