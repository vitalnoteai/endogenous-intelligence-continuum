"""Parent-side Windows resource measurements for complete native paired runs."""

import argparse
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time


HERE = Path(__file__).resolve().parent
MODELS = HERE.parent
DOMAINS = ["D13", "D14", "D15", "D16", "D17", "D18", "D28", "D30"]
THREAD_BUDGET = {key: "1" for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")}
TIMEOUT = 120
BUNDLE = "74b1c9c19e1a2265e4ca54453982bb721131d1413297cdd6d581332a8c2890f3"
# Hold the interpreter at stdin until its parent registers it in an accounting job.
GATE = (
    "import sys; assert sys.stdin.buffer.readline() == b'run\\n'; "
    "import pathlib,runpy; sys.argv=sys.argv[1:]; "
    "sys.path.insert(0,str(pathlib.Path(sys.argv[0]).parent)); "
    "runpy.run_path(sys.argv[0],run_name='__main__')"
)


class ProcessMemory(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("page_faults", wintypes.DWORD)] + [
        (key, ctypes.c_size_t) for key in (
            "peak_working_set", "working_set", "peak_paged", "paged",
            "peak_nonpaged", "nonpaged", "pagefile", "peak_pagefile")]


class JobAccounting(ctypes.Structure):
    _fields_ = [("cpu", ctypes.c_int64 * 4), ("page_faults", wintypes.DWORD),
                ("total_processes", wintypes.DWORD), ("active_processes", wintypes.DWORD),
                ("terminated_processes", wintypes.DWORD)]


def checked(ok):
    if not ok:
        raise ctypes.WinError(ctypes.get_last_error())
    return ok


def api():
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = wintypes.HANDLE
    return k


def host(k):
    cpu = json.loads(subprocess.check_output([
        "powershell.exe", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors | ConvertTo-Json -Compress",
    ]))
    ram = int(subprocess.check_output([
        "powershell.exe", "-NoProfile", "-Command", "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory",
    ]))
    allowed = ctypes.c_size_t()
    system = ctypes.c_size_t()
    checked(k.GetProcessAffinityMask(wintypes.HANDLE(-1), ctypes.byref(allowed), ctypes.byref(system)))
    return dict(processor=cpu, physical_memory_bytes=ram, os_build=platform.version(),
                python=platform.python_version(), architecture=platform.machine(),
                inherited_affinity_mask=hex(allowed.value), inherited_logical_processors=allowed.value.bit_count())


def ticks(filetime):
    return (filetime.dwHighDateTime << 32) + filetime.dwLowDateTime


def measure(k, cmd, environment):
    handle = wintypes.HANDLE(checked(k.CreateJobObjectW(None, None)))
    try:
        start = time.perf_counter_ns()
        with subprocess.Popen(cmd, env=environment, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                              stderr=subprocess.PIPE) as child:
            process = wintypes.HANDLE(int(child._handle))
            try:
                checked(k.AssignProcessToJobObject(handle, process))
                _, error = child.communicate(b"run\n", timeout=TIMEOUT)
            except BaseException:
                child.kill()
                child.wait()
                raise
            wall = time.perf_counter_ns() - start
            if child.returncode:
                raise RuntimeError(f"Native probe exited {child.returncode}: {error.decode(errors='replace')[-1200:]}")
            begin, end, kernel, user = [wintypes.FILETIME() for _ in range(4)]
            checked(k.GetProcessTimes(process, ctypes.byref(begin), ctypes.byref(end),
                                      ctypes.byref(kernel), ctypes.byref(user)))
            mem = ProcessMemory()
            mem.cb = ctypes.sizeof(mem)
            checked(k.K32GetProcessMemoryInfo(process, ctypes.byref(mem), mem.cb))
            accounting = JobAccounting()
            checked(k.QueryInformationJobObject(handle, 1, ctypes.byref(accounting),
                                                ctypes.sizeof(accounting), None))
            if accounting.total_processes != 1 or accounting.active_processes:
                raise ValueError("Direct-process counters do not cover the observed job")
            u, s = ticks(user), ticks(kernel)
            return dict(wall_ns=wall, user_cpu_100ns=u, kernel_cpu_100ns=s,
                        cpu_seconds=(u+s)/10_000_000, wall_seconds=wall/1_000_000_000,
                        peak_working_set_bytes=mem.peak_working_set, job_process_count=accounting.total_processes)
    finally:
        checked(k.CloseHandle(handle))


def paths(domain):
    if domain in ("D28", "D30"):
        return MODELS/"normal_pair.py", MODELS/"normal"/(domain+".json")
    return MODELS/"central/sample.py", MODELS/"central/records"/(domain+".json")


def checksum(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("new_receipt", type=Path)
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("The recorded meter requires Windows process counters")
    if args.new_receipt.exists():
        parser.error("Choose a new receipt path")
    bundle = args.bundle.resolve()
    if checksum(bundle) != BUNDLE:
        parser.error("Owner bundle SHA-256 differs")
    k = api()
    meta = host(k)
    env = dict(os.environ, **THREAD_BUDGET)
    rows = []
    with tempfile.TemporaryDirectory(prefix="domain-meter-") as temp:
        for repeat, order in enumerate((DOMAINS, reversed(DOMAINS)), 1):
            for domain in order:
                runner, frozen = paths(domain)
                output = Path(temp)/f"{domain}-{repeat}.json"
                cmd = [sys.executable,"-B","-c",GATE,str(runner),str(bundle),domain,str(output)]
                usage = measure(k, cmd, env)
                if output.read_bytes() != frozen.read_bytes():
                    raise ValueError(f"{domain} numerical output bytes differ from the frozen comparison")
                rows.append(dict(domain=domain, repetition=repeat, execution_order=len(rows)+1,
                                 native_output_sha256=checksum(output), **usage))
    receipt = dict(tool_sha256=checksum(Path(__file__)), bundle_sha256=BUNDLE, host=meta,
                   launch_thread_limits=THREAD_BUDGET, per_child_wall_timeout_s=TIMEOUT,
                   concurrency_within_meter=1, launches=rows, measured_electrical_energy_kwh=None,
                   supervised_runners_sha256={p.name:checksum(p) for p in {paths(d)[0] for d in DOMAINS}},
                   timing_window="Parent monotonic wall clock from before process creation through exit and pipe completion. CPU and peak working set include the entire child lifetime. Includes source verification, extraction, imports, both native runs, temporary source cleanup and output serialization. Parent host discovery, outer archive preflight and post-run output comparison are outside the timed window.",
                   scope="Each launch is one complete reference-plus-contrast pair. Job membership checked before either probe. No other workload launched by this meter overlapped. OS affinity was inherited. Other host activity, filesystem cache, CPU frequency, default library thread pools and operating-system scheduling were uncontrolled.")
    args.new_receipt.parent.mkdir(parents=True, exist_ok=True)
    args.new_receipt.write_bytes((json.dumps(receipt, sort_keys=True, indent=2)+"\n").encode())
    print(f"{len(rows)} complete fresh probe pairs passed byte-level identity checks")


if __name__ == "__main__":
    main()
