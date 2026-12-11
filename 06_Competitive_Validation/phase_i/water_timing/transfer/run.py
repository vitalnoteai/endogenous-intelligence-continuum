"""Repeat a paired irrigation experiment in a second independent crop simulator."""
import argparse
import gzip
import hashlib
from importlib.metadata import version
import json
import warnings
from pathlib import Path

import pandas as pd
from aquacrop import AquaCropModel, Soil, Crop, IrrigationManagement, InitialWaterContent
from aquacrop.utils import prepare_weather, get_filepath
from schedule import schedule

HERE = Path(__file__).resolve().parent
P = json.loads((HERE/"protocol.json").read_bytes())
COLS = ["dap","IrrDay","Runoff","DeepPerc","TileDrain","CR","GwIn","Es","Tr","surface_storage"]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def season(w, year, crop, arm, climate):
    start = str(year)+"/"+P["plant"]
    schedule_df = pd.DataFrame({"Date":pd.date_range(start, periods=P["window"]),
                                "Depth":schedule(P,year,arm,climate)})
    irr = IrrigationManagement(irrigation_method=3, Schedule=schedule_df)
    model = AquaCropModel(start, str(year)+"/"+P["end"], w.copy(), Soil(P["soil"]),
                          Crop(crop, planting_date=P["plant"]), InitialWaterContent(value=[P["initial"]]),
                          irrigation_management=irr)
    with warnings.catch_warnings(record=True) as notices:
        warnings.simplefilter("once")
        try:
            model.run_model(till_termination=True)
        except AssertionError as exc:
            if "not enough growing degree days" not in str(exc):
                raise
            return {"initialization_failure":str(exc)}
    summary = model.get_simulation_results()
    soil = model._param_struct.Soil.profile
    store = model.get_water_storage().filter(regex=r"^th[0-9]+$").to_numpy() @ soil.dz.to_numpy()*1000
    flux = model.get_water_flux()[COLS].copy()
    flux["soil_mm"] = store
    growth = model.get_crop_growth()
    for name in ["gdd_cum","canopy_cover","biomass","harvest_index_adj","DryYield"]:
        flux[name] = growth[name]
    data = {"warnings":sorted({str(w.message) for w in notices}),
            "opening":float(soil.th_fc @ soil.dz)*1000,
            "days":flux.loc[flux.dap>0].to_numpy().tolist()}
    if len(summary) == 1:
        row = summary.iloc[0]
        data.update(harvest_step=int(row.iloc[3]), dry=float(row.iloc[4]), irrigation=float(row.iloc[7]))
    return data


def run():
    src = Path(get_filepath(P["weather"]))
    w = prepare_weather(str(src))
    versions = {lib:version(lib) for lib in ["aquacrop","numpy","pandas"]}
    if versions["aquacrop"] != "3.1.2":
        raise ValueError(versions)
    data = {"versions":versions,"weather_sha256":digest(src),
            "code":{f:digest(HERE/f) for f in ["protocol.json","schedule.py","run.py"]},
            "columns":COLS+["soil_mm","gdd_cum","canopy_cover","biomass","harvest_index_adj","DryYield"],
            "weather":{}, "cases":[]}
    for year in P["years"]:
        hist = w[w.Date.between(f"{year}-05-01",f"{year}-11-30")]
        climate = hist[["Precipitation","ReferenceET"]].to_numpy().tolist()
        data["weather"][year] = climate
        for crop in P["profiles"]:
            cases = {a:season(w,year,crop,a,climate) for a in P["arms"]}
            data["cases"].append(dict(year=year,crop=crop,arms=cases))
    return data


if __name__ == "__main__":
    arg = argparse.ArgumentParser()
    arg.add_argument("--capture",type=Path)
    args = arg.parse_args()
    raw = json.dumps(run(),separators=(",",":"),allow_nan=False).encode()
    if args.capture:
        with args.capture.open("xb") as f:
            f.write(gzip.compress(raw,mtime=0))
    elif raw != gzip.decompress((HERE/"seasons.json.gz").read_bytes()):
        raise ValueError("Replay differs")
    print(hashlib.sha256(raw).hexdigest())
