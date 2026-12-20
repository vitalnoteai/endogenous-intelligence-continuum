"""Measure library reconstruction separately. A replay cannot recover unlogged original CPU time."""
from pathlib import Path
import sys
import time
import json
import ctypes

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from trial import library,digest,read,require


def peak():
    if sys.platform=="win32":
        class Counters(ctypes.Structure):
            _fields_=[("size",ctypes.c_uint32),("faults",ctypes.c_uint32),("resident",ctypes.c_size_t),
                      ("other",ctypes.c_size_t*7)]
        c=Counters()
        c.size=ctypes.sizeof(c)
        require(ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),
                ctypes.byref(c),c.size),"Missing replay meter.")
        return c.resident
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=="darwin" else 1024)


if __name__=="__main__":
    records={}
    for letter in "ABC":
        start=time.perf_counter_ns()
        cpu=time.process_time_ns()
        bodies=library()
        elapsed_cpu=time.process_time_ns()-cpu
        elapsed_wall=time.perf_counter_ns()-start
        receipt=read(HERE/"results"/letter/"ledger.json")
        require(digest(bodies)==receipt["source"],"Source drift.")
        records[letter]=dict(original_elapsed_us=receipt["source_us"],original_cpu_us=None,
                             replay_elapsed_us=elapsed_wall//1000,replay_cpu_us=elapsed_cpu//1000,
                             replay_process_peak_bytes=peak())
    print(json.dumps(records,sort_keys=True,indent=2))
