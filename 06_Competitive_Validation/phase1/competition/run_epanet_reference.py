"""Run the unmodified Net3 hydraulic case with its distributed controls."""

import ctypes as ct
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import sys
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile


BASE = "https://github.com/OpenWaterAnalytics/EPANET/releases/download/v2.3.5/"
NETWORK = (
    "https://raw.githubusercontent.com/OpenWaterAnalytics/EPANET/"
    "444725fbf16ab28b0470ef0ed281dc4849d49583/example-networks/Net3.inp"
)
NETWORK_HASH = "d95b068194ba747605bea851d608333e577ac667658aaa1680cf1c07e43faf53"
BINARIES = {
    "Windows": ("EPANET_2_3_5_WIN_32_64.zip", "64bit/epanet2.dll",
                "6f88b46310713a05856e7323b5ec5da93a074d3d64e80eec6949afb1d265d55d"),
    "Linux": ("EPANET_2_3_5_LINUX_x86_64.zip", "EPANET_2_3_5_LINUX_x86_64/libepanet2.so",
              "da6fd7c488f0b784b243a99a8977af59c858022bc5519a44d9d92e38332b81b7"),
}


def download(url, expected):
    with urlopen(url, timeout=40) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected bytes from {url}")
    return data


def simulate(binary, network, report):
    library = ct.CDLL(str(binary))
    project = ct.c_void_p()

    def call(name, *args):
        status = getattr(library, "EN_" + name)(*args)
        if status:
            raise RuntimeError(f"EPANET {name} returned code {status}")

    def query(name, *args, value_type=ct.c_int):
        value = value_type()
        call(name, project, *args, ct.byref(value))
        return value.value

    version = ct.c_int()
    call("getversion", ct.byref(version))
    call("createproject", ct.byref(project))
    rows = []
    try:
        call("open", project, os.fsencode(network), os.fsencode(report), b"")
        if query("getflowunits") != 1:
            raise ValueError("Expected US gallons/minute")
        node_types = [query("getnodetype", i) for i in range(1, query("getcount", 0) + 1)]
        link_types = [query("getlinktype", i) for i in range(1, query("getcount", 2) + 1)]
        # All quantities below use the published 2.3.5 toolkit enumeration.
        def node_values(code):
            values = (ct.c_double * len(node_types))()
            call("getnodevalues", project, code, values)
            return list(values)

        call("openH", project)
        call("initH", project, 0)
        while True:
            time = query("runH", value_type=ct.c_long)
            full_demand = node_values(32)
            consumption = node_values(31)
            pressure = node_values(11)
            volume = node_values(24)
            customers = [i for i, kind in enumerate(node_types) if kind == 0 and full_demand[i] > 0]
            pump_kw = sum(query("getlinkvalue", i, 13, value_type=ct.c_double)
                          for i, kind in enumerate(link_types, 1) if kind == 2)
            rows.append({
                "start_second": time,
                "requested_gpm": sum(full_demand[i] for i in customers),
                "delivered_gpm": sum(consumption[i] for i in customers),
                "minimum_customer_pressure_psi": min(pressure[i] for i in customers),
                "total_tank_ft3": sum(v for v, kind in zip(volume, node_types) if kind == 2),
                "pump_kw": pump_kw,
            })
            step = query("nextH", value_type=ct.c_long)
            rows[-1]["duration_seconds"] = step
            if step == 0:
                break
        call("closeH", project)
        call("close", project)
    finally:
        call("deleteproject", project)
        if sys.platform == "win32":
            from _ctypes import FreeLibrary
            FreeLibrary(library._handle)
    elapsed = sum(row["duration_seconds"] for row in rows)
    if elapsed != 86400 or rows[-1]["start_second"] != elapsed:
        raise ValueError("Incomplete 24-hour hydraulic run")
    def integral(field):
        return sum(row[field] * row["duration_seconds"] for row in rows)
    return {
        "toolkit_version_integer": version.value,
        "junction_count": node_types.count(0),
        "tank_count": node_types.count(2),
        "pump_count": link_types.count(2),
        "simulated_hours": elapsed / 3600,
        "delivered_m3": integral("delivered_gpm") * 0.003785411784 / 60,
        "requested_m3": integral("requested_gpm") * 0.003785411784 / 60,
        "reservoir_injections_excluded_from_customer_demand": True,
        "pump_kwh": integral("pump_kw") / 3600,
        "minimum_customer_pressure_psi": min(row["minimum_customer_pressure_psi"] for row in rows),
        "terminal_tank_change_m3": (rows[-1]["total_tank_ft3"] - rows[0]["total_tank_ft3"]) * 0.028316846592,
        "intervals_including_terminal_snapshot": rows,
    }


def main():
    system = platform.system()
    if system not in BINARIES or platform.machine().lower() not in {"amd64", "x86_64"} or ct.sizeof(ct.c_void_p) != 8:
        raise RuntimeError("This runner pins the official x86-64 Windows and Linux builds.")
    archive, member, archive_hash = BINARIES[system]
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        network = root / "Net3.inp"
        network.write_bytes(download(NETWORK, NETWORK_HASH))
        with ZipFile(io.BytesIO(download(BASE + archive, archive_hash))) as package:
            binary = root / Path(member).name
            binary.write_bytes(package.read(member))
        receipt = {
            "domain": "D04",
            "scope": "External simulator reference execution, default Net3 controls, demand-driven hydraulics.",
            "evidence_type": "executed_public_simulation_reference_only",
            "matched_bcso_execution": False,
            "binary_url": BASE + archive,
            "binary_archive_sha256": archive_hash,
            "binary_member": member,
            "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
            "network_url": NETWORK,
            "network_sha256": NETWORK_HASH,
            "results": simulate(binary, network, root / "hydraulics.rpt"),
        }
    json.dump(receipt, sys.stdout, indent=2, allow_nan=False)
    print()


if __name__ == "__main__":
    main()
