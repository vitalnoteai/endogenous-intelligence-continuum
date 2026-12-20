"""Host meters for a fresh offline native invocation."""
import ctypes
import os
import platform
import sys
import time
from importlib import metadata


def peak_process_memory():
    if os.name == "nt":
        from ctypes import wintypes

        class ProcessMemory(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
                (name, ctypes.c_size_t) for name in ("PeakWorkingSetSize", "WorkingSetSize",
                "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]
        value = ProcessMemory()
        value.cb = ctypes.sizeof(value)
        proc = ctypes.windll.kernel32.GetCurrentProcess
        proc.restype = wintypes.HANDLE
        api = ctypes.windll.psapi.GetProcessMemoryInfo
        api.argtypes = [wintypes.HANDLE, ctypes.POINTER(ProcessMemory), wintypes.DWORD]
        if not api(proc(), ctypes.byref(value), value.cb):
            raise ctypes.WinError()
        return int(value.PeakWorkingSetSize)
    import resource
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(peak if sys.platform == "darwin" else peak * 1024)


def environment():
    versions = {}
    for name in ("numpy", "pandas", "scipy", "numba", "networkx"):
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = None
    return {"os": platform.platform(), "arch": platform.machine(), "processor": platform.processor(),
            "logical_cpus_visible": os.cpu_count(), "python": platform.python_version(), "libraries": versions}


def start():
    return time.perf_counter_ns(), time.process_time_ns()


def finish(begin):
    return {"wall_ns": time.perf_counter_ns() - begin[0], "process_cpu_ns": time.process_time_ns() - begin[1],
            "peak_child_working_set_bytes_at_return": peak_process_memory()}
