"""How much memory a piece of work may use, and how much it uses. Read before every move, like effort and time."""
import os
from pathlib import Path

try:
    import resource
except ImportError:                                   # Windows
    resource = None

SHARE = 0.6           # of what the machine has free when the work begins, for all workers together
FULL = "memory used up"


def _windows():
    """(bytes the machine has left, bytes this process holds), as Windows itself gives them."""
    import ctypes
    from ctypes import wintypes

    class Machine(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("load", wintypes.DWORD), *((n, ctypes.c_ulonglong) for n in ("all", "left", "a", "b", "c", "d", "e"))]

    class Process(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("faults", wintypes.DWORD), *((n, ctypes.c_size_t) for n in ("most", "now", "a", "b", "c", "d", "e", "f"))]
    kernel, machine, mine = ctypes.WinDLL("kernel32", use_last_error=True), Machine(), Process()
    machine.size, mine.size = ctypes.sizeof(machine), ctypes.sizeof(mine)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    kernel.K32GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
    if not (kernel.GlobalMemoryStatusEx(ctypes.byref(machine)) and kernel.K32GetProcessMemoryInfo(kernel.GetCurrentProcess(), ctypes.byref(mine), mine.size)):
        raise ctypes.WinError(ctypes.get_last_error())
    return machine.left, mine.now


def free():
    """Bytes that can be used now: what the machine has left, or what is left of the limit this process runs under."""
    if os.name == "nt":
        return _windows()[0]
    left = []
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                left.append(int(line.split()[1]) * 1024)
    except OSError:
        left.append(os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") // 2)
    for most, now in (("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory.current"),
                      ("/sys/fs/cgroup/memory/memory.limit_in_bytes", "/sys/fs/cgroup/memory/memory.usage_in_bytes")):
        try:
            left.append(int(Path(most).read_text()) - int(Path(now).read_text()))
        except (OSError, ValueError):                 # there is no such limit here
            continue
    return max(0, min(left))


def used():
    """Bytes this process holds."""
    if os.name == "nt":
        return _windows()[1]
    try:
        return int(Path("/proc/self/statm").read_text().split()[1]) * os.sysconf("SC_PAGE_SIZE")
    except OSError:
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024


def bound(room):
    """The last resort: past this the process is refused more memory, which it can report, instead of being killed.
    Windows has no such limit for a process of its own. There the reading before every move is all there is."""
    if resource is None:
        return
    try:
        now = int(Path("/proc/self/statm").read_text().split()[0]) * os.sysconf("SC_PAGE_SIZE")
        hard = resource.getrlimit(resource.RLIMIT_AS)[1]
        most = now + int(room)
        resource.setrlimit(resource.RLIMIT_AS, (most if hard == resource.RLIM_INFINITY else min(most, hard), hard))
    except (OSError, ValueError):
        pass
