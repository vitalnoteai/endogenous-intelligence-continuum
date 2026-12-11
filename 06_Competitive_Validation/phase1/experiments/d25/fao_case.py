"""Execute one finite-water controller in the pinned FAO AquaCrop 7.3 engine."""
import argparse
import json
import math
import os
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "construction/crop"))
from weather_contract import validate_climate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--year", type=int, required=True)
    parser.add_argument("--adaptive", type=float, default=1.06)
    parser.add_argument("--soil", choices=["Loam","SandyLoam","ClayLoam"], required=True)
    parser.add_argument("--arm", choices=["native_raw80", "native_raw_tuned", "native_forecast_tuned",
                                          "reserve_shortfall_tuned"], required=True)
    args = parser.parse_args()
    inputs = args.inputs.resolve()
    validate_climate(inputs / "DATA", "Tunis", args.year, (5,1), 150)
    sys.path.insert(0, str(inputs / "src"))
    from modules import _global as g, run, simul, startunit
    start = g.DetermineDayNr(1,5,args.year)
    end = start + 149
    lines = ["Finite irrigation transfer", "7.3", "1", str(start), str(end), str(start), str(end)]
    entries = ["Tunis.CLI","Tunis.Tnx","Tunis.ETo","Tunis.Plu","MaunaLoa.CO2",None,"MaizeGDD.CRO",
               "Igen.IRR",None,args.soil+".SOL",None,None,None,None]
    for name in entries:
        folder = "SIMUL/" if name == "MaunaLoa.CO2" else "DATA/"
        lines.extend(["Project input", name or "(None)", folder if name else "(None)"])
    gross = []
    original = simul.Calculate_irrigation
    def irrigation(subdrain, target_time, target_depth):
        # Calling FAO's installed rule also updates its official root-zone water state.
        result = original(subdrain, 64.375 if args.arm == "native_raw_tuned" else target_time, target_depth)
        actual = g.GetRootZoneWC_Actual()
        field_capacity = g.GetRootZoneWC_FC()
        if args.arm in ("native_raw80", "native_raw_tuned"):
            request = g.GetIrrigation()
        elif args.arm == "native_forecast_tuned":
            projected = actual + g.GetRain() - g.GetRunoff() - subdrain
            deficit = field_capacity - projected
            threshold = 0.60 * (field_capacity-g.GetRootZoneWC_Thresh())
            request = max(0., deficit) if deficit >= threshold else 0.
        else:
            day = run.GetDayNri() - start
            if day < 27:
                kc = .4
            elif day < 65:
                kc = .4 + .75*(day-27)/38
            elif day < 115:
                kc = 1.15
            else:
                kc = 1.15 - .45*(day-115)/35
            wp = g.GetRootZoneWC_WP()
            available = max(0.,actual-wp)
            capacity = max(0.,field_capacity-wp)
            gain = 1. + args.adaptive * min(.4,max(0.,(.52*capacity-available)/max(1.,capacity)))
            request = max(0.,4*g.GetETo()*kc+.5*capacity-available)*gain
        delivered = min(max(0.,request)/.93, 3.6, max(0.,175.-sum(gross)))
        g.SetIrrigation(.93*delivered)
        gross.append(delivered)
        return result
    simul.Calculate_irrigation = irrigation
    previous = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        case = root / "testcase"
        shutil.copytree(inputs / "DATA", case / "DATA")
        shutil.copytree(inputs / "testcase/SIMUL", case / "SIMUL")
        for folder in ["LIST","OUTP","PARAM"]:
            (case/folder).mkdir()
        (case/"LIST/Finite.PRO").write_text("\n".join(lines)+"\n")
        (case/"LIST/ListProjects.txt").write_text("Finite.PRO\n")
        (root/"work").mkdir()
        os.chdir(root/"work")
        try:
            startunit.StartTheProgram()
            if not gross:
                raise ValueError((case/"OUTP/ListProjectsLoaded.OUT").read_text())
            result = dict(arm=args.arm, year=args.year, soil=args.soil,
                yield_part_t_ha=g.GetSumWaBal_YieldPart(), gross_irrigation_mm=sum(gross),
                irrigation_mm=g.GetSumWaBal_Irrigation(), biomass_t_ha=g.GetSumWaBal_Biomass(),
                transpiration_mm=g.GetSumWaBal_Tact(), rain_mm=g.GetSumWaBal_Rain(),
                max_gross_daily_mm=max(gross), irrigation_calls=len(gross))
        finally:
            for name in ("fRun", "fDaily", "fIrrInfo", "fHarvest", "fEval"):
                handle = getattr(run, name, None)
                if handle is not None:
                    handle.close()
            os.chdir(previous)
    if (abs(result["irrigation_mm"]-sum(gross)*.93)>1e-5 or sum(gross)>175.000001 or max(gross)>3.600001
            or not math.isfinite(result["yield_part_t_ha"]) or result["yield_part_t_ha"] < 0):
        raise ValueError(f"Finite-water or yield guard failed: {result}")
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
