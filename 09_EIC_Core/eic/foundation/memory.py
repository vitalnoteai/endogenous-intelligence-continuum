"""How much memory a piece of work may use, and how much it uses. Read before every move, like effort and time."""
import os
import resource
from pathlib import Path

SHARE = 0.6           # of what the machine has free when the work begins, for all workers together
FULL = "memory used up"


def free():
    """Bytes that can be used now: what the machine has left, or what is left of the limit this process runs under."""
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
    try:
        return int(Path("/proc/self/statm").read_text().split()[1]) * os.sysconf("SC_PAGE_SIZE")
    except OSError:
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024


def bound(room):
    """The last resort: past this the process is refused more memory, which it can report, instead of being killed."""
    try:
        now = int(Path("/proc/self/statm").read_text().split()[0]) * os.sysconf("SC_PAGE_SIZE")
        hard = resource.getrlimit(resource.RLIMIT_AS)[1]
        most = now + int(room)
        resource.setrlimit(resource.RLIMIT_AS, (most if hard == resource.RLIM_INFINITY else min(most, hard), hard))
    except (OSError, ValueError):
        pass
