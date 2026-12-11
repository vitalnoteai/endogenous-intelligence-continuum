"""Run the actual RESCO MultiSignal environment and verify a separate control loop."""
import __future__
import argparse
import ast
import copy
import gzip
import hashlib
import importlib.metadata
import json
import os
import shutil
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import gymnasium
import libsumo
import yaml
from sumolib import checkBinary
import run

P = run.P
S = json.loads((run.HERE/"stock_protocol.json").read_bytes())


def fetch(source):
    run.inputs(source)
    for rel, h in S["additional_pinned_sources"].items():
        dest=source/rel
        if not dest.exists():
            dest.parent.mkdir(parents=True,exist_ok=True)
            url=f"https://raw.githubusercontent.com/Pi-Star-Lab/RESCO/{P['commit']}/resco_benchmark/{rel}"
            data=urllib.request.urlopen(url,timeout=30).read()
            if hashlib.sha256(data).hexdigest()!=h:
                raise ValueError(rel)
            dest.write_bytes(data)
        if run.sha(dest)!=h:
            raise ValueError(rel)


class Monitor:
    """Forward SUMO calls; sample the physical network immediately after each step."""
    def __init__(self,seed,arm):
        self.seed,self.arm=seed,arm
        self.rows=[]
        self.departed=self.arrived=0
        self.lanes=[]

    def __getattr__(self,key):
        return getattr(libsumo,key)

    def start(self,cmd):
        args=list(cmd)
        if "--random" in args:
            i=args.index("--random")
            args[i:i+2]=["--seed",str(self.seed)]
        args+=["--device.emissions.probability","1"]
        libsumo.start(args)
        self.lanes=libsumo.lane.getIDList()
        self.signal_id,=libsumo.trafficlight.getIDList()

    def simulationStep(self):
        libsumo.simulationStep()
        self.departed+=libsumo.simulation.getDepartedNumber()
        self.arrived+=libsumo.simulation.getArrivedNumber()
        active=libsumo.vehicle.getIDCount()
        if active!=self.departed-self.arrived:
            raise ValueError("Active vehicle accounting differs")
        self.rows.append(dict(seed=self.seed,arm=self.arm,time_s=int(libsumo.simulation.getTime()),
            departed=self.departed,arrived=self.arrived,on_road=active,
            halted=sum(libsumo.lane.getLastStepHaltingNumber(l) for l in self.lanes),
            teleport_starts=libsumo.simulation.getStartingTeleportNumber(),
            teleport_ends=libsumo.simulation.getEndingTeleportNumber(),
            displayed_state=libsumo.trafficlight.getRedYellowGreenState(self.signal_id)))


def definitions(source,scratch,monitor):
    cfg,ns=run.policies(source,monitor)
    algo=monitor.arm
    site=source/"environments/cologne1"
    for p in site.glob("*.xml"):
        shutil.copyfile(p,scratch/p.name)
    cfg.update(route=str(scratch/"cologne1.rou.xml"),network=str(scratch/"cologne1.net.xml"),
               run_path=str(scratch)+os.sep,map=P["case"],algorithm=algo,uuid="panel-generated",
               start_time=P["start_s"],end_time=P["cutoff_s"]+P["drain_limit_s"])
    agent_profile=yaml.safe_load((source/"config/agent.yaml").read_text())[algo]
    cfg.update(agent_profile)
    ns.update(gym=gymnasium,os=os,ET=ET,copy=copy,checkBinary=checkBinary,traci=monitor)
    for rel,names in {"mdp_options/states.py":["wave"],"mdp_options/rewards.py":["wait"],
                      "utils/add_flow.py":["generate_additional_flow"],"multi_signal.py":["MultiSignal"]}.items():
        data=ast.parse((source/rel).read_text(encoding="utf-8"))
        body=[n for n in data.body if getattr(n,"name",None) in names]
        if len(body)!=len(names):
            raise ValueError(rel)
        tree=ast.Module(body=body,type_ignores=[])
        exec(compile(tree,rel,"exec",flags=__future__.annotations.compiler_flag),ns)
    return cfg,ns


def read_routes(path):
    return {x.get("id"):dict(x.attrib) for x in ET.parse(path).getroot().findall("trip")}


def evaluate(source,seed,arm,manual):
    monitor=Monitor(seed,arm)
    actions=[]
    with tempfile.TemporaryDirectory() as working:
        scratch=Path(working)
        cfg,ns=definitions(source,scratch,monitor)
        original=read_routes(Path(cfg.route))
        if manual:
            cfg.route,_=ns["generate_additional_flow"]()
            tripfile=scratch/"tripinfo_1.xml"
            monitor.start(["sumo","-n",cfg.network,"-r",cfg.route,"--seed",str(seed),
                "--begin",str(cfg.start_time),"--end",str(cfg.end_time),"--step-length","1",
                "--time-to-teleport","-1","--eager-insert","--extrapolate-departpos","true",
                "--no-warnings","true","--no-step-log","true","--tripinfo-output",str(tripfile),
                "--tripinfo-output.write-unfinished","true","--tripinfo-output.write-undeparted","true"])
            signal=ns["Signal"](monitor,monitor.signal_id)
            signals={monitor.signal_id:signal}
            signal.signals=signals
            signal.observe()
            obs=ns[cfg.state](signals)
        else:
            env=ns["MultiSignal"](ns[cfg.state],ns["wait"])
            obs,_=env.reset()
            signals=env.signals
            signal=signals[monitor.signal_id]
            tripfile=scratch/"tripinfo_1.xml"
        try:
            routed=read_routes(Path(cfg.route))
            if original.keys()!=routed.keys() or any(routed[k]!={**v,"departLane":"free"} for k,v in original.items()):
                raise ValueError("The default RESCO preprocessor changed trip identity, timing, type or OD")
            route_sha=run.sha(Path(cfg.route))
            controller=(ns["FixedAgent"]((0,len(signal.green_phases)),monitor.signal_id)
                        if arm=="FIXED" else ns["MaxAgent"]())
            limit=P["start_s"]+1500 if manual else cfg.end_time
            while libsumo.simulation.getTime()<limit:
                t=int(libsumo.simulation.getTime())
                state=obs[monitor.signal_id]
                action=int(controller.act(state))
                actions.append(dict(time_s=t,arm=arm,seed=seed,index=action,
                    signal_phase=signal.current_phase,state=",".join(str(int(x)) for x in state.ravel())))
                if manual:
                    signal.switch_phase(action)
                    for _ in range(cfg.step_length):
                        monitor.simulationStep()
                        signal.step()
                    signal.observe()
                    obs=ns[cfg.state](signals)
                else:
                    obs,_,_,_,_=env.step({monitor.signal_id:action})
                if libsumo.simulation.getTime()>=P["cutoff_s"] and monitor.arrived==len(original):
                    break
        finally:
            if manual:
                libsumo.close()
            else:
                env.close()
        if manual:
            return monitor.rows,actions,[],route_sha
        results=[]
        for item in ET.parse(tripfile).getroot().findall("tripinfo"):
            vehicle=item.get("id")
            emission=item.find("emissions")
            if emission is None and float(item.get("depart"))>=0:
                raise ValueError("Missing emissions for an inserted vehicle")
            results.append(dict(seed=seed,arm=arm,vehicle=vehicle,scheduled_s=float(original[vehicle]["depart"]),
                depart_s=float(item.get("depart")),arrival_s=float(item.get("arrival")),duration_s=float(item.get("duration")),
                depart_delay_s=float(item.get("departDelay")),waiting_s=float(item.get("waitingTime")),
                time_loss_s=float(item.get("timeLoss")),co2_mg=float(emission.get("CO2_abs")) if emission is not None else 0.,
                vaporized=item.get("vaporized","")))
        if len(results)!=len(original) or {r["vehicle"] for r in results}!=original.keys():
            raise ValueError("Tripinfo coverage differs")
        # A control step can continue a few empty seconds past the last completion.
        end=next((i+1 for i,r in enumerate(monitor.rows) if r["arrived"]==len(original)
                  and r["time_s"]>=P["cutoff_s"]),len(monitor.rows))
        return monitor.rows[:end],actions,results,route_sha


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    fetch(args.source)
    args.output.mkdir(parents=True,exist_ok=False)
    seconds,decisions,trips,checks,route_hashes=[],[],[],{},set()
    for seed in P["seeds"]:
        for arm in P["arms"]:
            s,a,v,h=evaluate(args.source,seed,arm,False)
            route_hashes.add(h)
            seconds+=s
            decisions+=a
            trips+=v
            if seed==P["seeds"][0]:
                ss,aa,_,hh=evaluate(args.source,seed,arm,True)
                shared=s[:len(ss)]
                checks[arm]=dict(seconds=len(ss),control_decisions=len(aa),
                    route_identity=h==hh,action_observation_matches=sum(x==y for x,y in zip(a,aa)),
                    applied_signal_matches=sum(x["displayed_state"]==y["displayed_state"] for x,y in zip(shared,ss)),
                    full_step_matches=sum(x==y for x,y in zip(shared,ss)))
            print(arm,seed,s[-1]["arrived"],flush=True)
    run.compressed_csv(args.output/"seconds.csv.gz",seconds)
    run.compressed_csv(args.output/"decisions.csv.gz",decisions)
    run.compressed_csv(args.output/"trips.csv.gz",trips)
    summary=run.summarize(args.output)
    def save(name,obj):
        (args.output/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    save("summary.json",summary)
    save("parity.json",checks)
    save("environment.json",dict(stock_sha256=run.sha(Path(__file__)),accounting_sha256=run.sha(Path(run.__file__)),
        stock_protocol_sha256=run.sha(run.HERE/"stock_protocol.json"),protocol_sha256=run.sha(run.HERE/"protocol.json"),
        processed_route_sha256=sorted(route_hashes),python=run.sys.version,platform=run.platform.platform(),
        packages={k:importlib.metadata.version(k) for k in ["gymnasium","libsumo","traci","sumolib","sumo-data","numpy","PyYAML"]}))
    if len(route_hashes)!=1 or not all(c["route_identity"] and c["action_observation_matches"]==c["control_decisions"]
            and c["applied_signal_matches"]==c["seconds"] and c["full_step_matches"]==c["seconds"] for c in checks.values()):
        raise SystemExit("Native versus direct loop prefix differs")
    if not all(r["zero_teleport_gate"] for r in summary["runs"].values()):
        raise SystemExit("Recorded zero-teleport gate failures")


if __name__=="__main__":
    main()
