"""Read-only flow decomposition and charge-reserve controls on native energies."""

from dataclasses import replace
import inspect
from itertools import product
import sys
from unittest.mock import patch

from common import cell,close,fingerprint,select


def grid_dispatch(m,seed,grid,domain):
    plant=m.build_grid(m.node_data(),"homeostatic",seed=314159)
    opening=fingerprint([table.to_dict("records") for table in (plant.nodes,plant.lines,plant.hvdc)])
    for load,renew in product(*grid.values()):
        scenario=dict(type="routine",load_multiplier=load,renewable_fraction_multiplier=renew)
        r=m.dispatch(plant,scenario,time_h=0,seed=seed,return_detail=True)
        if not r["feasible"]:
            yield cell([load,renew],fingerprint([seed,0,"routine"]),opening,r,[])
            continue
        metrics=select(r,"feasible demand_GW served_GW unserved_GW generation_GW battery_GW operating_cost_MUSD_h fuel_cost_MUSD_h AC_resistive_loss_GW HVDC_converter_loss_GW total_loss_GW hvdc_loss_GW energy_balance_error_GW")
        for vector,total in (("load","demand_GW"),("generation","generation_GW"),("battery","battery_GW"),
                             ("shed","unserved_GW"),("losses","AC_resistive_loss_GW")):
            close(sum(r[vector]),r[total])
        close(r["served_GW"]+r["unserved_GW"],r["demand_GW"])
        close(r["AC_resistive_loss_GW"]+r["HVDC_converter_loss_GW"],r["total_loss_GW"])
        trace=[dict(unit="node",index=i,load_gw=demand,generation_gw=r["generation"][i],shed_gw=r["shed"][i],
                    storage_gw=r["battery"][i],allocated_ac_loss_gw=r["losses"][i]) for i,demand in enumerate(r["load"])]
        resistance=plant.lines.set_index("line")["r_pu"].to_dict()
        actual_loss=0
        for i,flow in zip(r["line_ids"],r["flows_GW"],strict=True):
            loss=flow**2*resistance[i]/(m.BASE_MVA/1000)
            actual_loss+=loss
            trace.append(dict(unit="AC",index=i,flow_gw=flow,abs_flow_gw=abs(flow),final_loss_gw=loss))
        for i,fwd,rev in zip(r["active_hvdc_ids"],r["hvdc_forward_GW"],r["hvdc_reverse_GW"],strict=True):
            trace.append(dict(unit="HVDC",index=i,forward_gw=fwd,reverse_gw=rev))
        close(abs(actual_loss-r["AC_resistive_loss_GW"]),r["energy_balance_error_GW"])
        metrics["final_flow_ac_loss_GW"]=actual_loss
        metrics["final_flow_total_loss_GW"]=actual_loss+r["hvdc_loss_GW"]
        yield cell([load,renew],fingerprint([seed,0,"routine"]),opening,metrics,trace)


def battery(m,seed,grid,domain):
    source,start=inspect.getsourcelines(m.simulate)
    loop=start+next(i for i,line in enumerate(source) if line.strip().startswith("for step in range("))
    for reserve,power in product(*grid.values()):
        trace=[]
        state={}
        monitored=m.simulate.__code__
        def watch(frame,event,arg):
            if frame.f_code is not monitored:
                return None
            if event=="line" and frame.f_lineno==loop:
                v=frame.f_locals
                if "step" not in v:
                    state["opening"]=fingerprint([v["soc"],v["temp"]])
                else:
                    trace.append(dict(index=int(v["step"]),hour=v["t"],soc_mean=float(v["soc"].mean()),
                                      temp_mean_c=float(v["temp"].mean()),temp_max_c=float(v["temp"].max()),
                                      delivered_kwh=v["ac_discharge"],unmet_kwh=v["unserved"],charge_kwh=v["ac_charge"],
                                      cooling_kwh=v["cool_kwh"],electronics_kwh=v["electronics_kwh"]))
            return watch
        before=sys.gettrace()
        with patch.object(m,"P_KW",m.P_KW*power):
            try:
                sys.settrace(watch)
                r=m.simulate(replace(m.BASE,reserve_frac=reserve),scenario="normal",seed=seed,duration_h=24,dt_h=.25)
            finally:
                sys.settrace(before)
        if len(trace)!=96 or len(r["trace"])!=24:
            raise ValueError("Incomplete native battery timing")
        metrics=select(r,"demand_kwh delivered_kwh unserved_kwh charge_ac_kwh aux_kwh cool_kwh electronics_kwh peak_temp_C usable_energy_kwh safety_limit_violations")
        close(r["delivered_kwh"]+r["unserved_kwh"],r["demand_kwh"])
        close(r["cool_kwh"]+r["electronics_kwh"],r["aux_kwh"])
        close(trace[-1]["delivered_kwh"],r["delivered_kwh"])
        close(trace[-1]["unmet_kwh"],r["unserved_kwh"])
        close(trace[-1]["cooling_kwh"],r["cool_kwh"])
        metrics["terminal_mean_soc"]=trace[-1]["soc_mean"]
        metrics["aux_kwh_per_delivered_kwh"]=r["aux_kwh"]/r["delivered_kwh"]
        yield cell([reserve,power],fingerprint([seed,"normal",24,.25,power]),state["opening"],metrics,trace)
