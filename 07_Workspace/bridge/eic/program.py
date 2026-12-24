"""A sealed room in which EIC runs programs it has written.

A program can compute and nothing else: no files, no network, no other programs, and only so much time and memory. It is
looked over before it runs, and runs in a process of its own. That process refuses whatever is not known to be harmless, and
on Linux the kernel is told to refuse it other programs and the network as well.

A piece of work that comes with files gets a folder of its own. A program may read data/ in it, may write everywhere else in
it, and sees no other file of the person's. On Linux the kernel holds it to that.
"""
import ast
import json
import os
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path

MODULES = frozenset("abc array base64 binascii bisect calendar cmath collections copy dataclasses datetime decimal enum fractions functools graphlib hashlib heapq itertools json math "
                    "numbers numpy operator random re scipy statistics string struct sympy textwrap time typing unicodedata zlib zoneinfo".split())
BARRED = frozenset("open exec eval compile input breakpoint help exit quit globals locals vars getattr setattr delattr memoryview __import__ __builtins__ __loader__ __spec__".split())
SPARED = frozenset("__init__ __name__ __main__ __repr__ __str__ __eq__ __lt__ __le__ __gt__ __ge__ __hash__ __len__ __iter__ __next__ __getitem__ __setitem__ __contains__ __call__ __add__ __sub__ "
                   "__mul__ __truediv__ __floordiv__ __mod__ __neg__ __abs__ __post_init__ __enter__ __exit__ __slots__ __radd__ __rmul__ _replace _asdict _fields _make __bool__".split())
WAYS_OUT = frozenset("sys os io builtins importlib ctypes ctypeslib posix nt subprocess shutil pickle marshal codecs pathlib inspect gc threading multiprocessing socket runpy pkgutil modules environ f2py attrgetter methodcaller get_type_hints".split())
WITH_FILES = MODULES | {m for m in "os sys io ast csv glob pathlib shutil signal warnings logging argparse traceback contextlib tempfile platform secrets pprint pandas matplotlib sklearn networkx mpl_toolkits".split() if m in sys.stdlib_module_names or find_spec(m)}
LARGEST = 200_000_000               # bytes that a program may write into one file
MOST = 20000                        # letters of output kept

INSIDE = r'''
import io, json, sys
order = json.loads(sys.stdin.read())
work, data = order.get("work"), order.get("data")
try:
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (order["seconds"], order["seconds"] + 1))
    resource.setrlimit(resource.RLIMIT_AS, (order["memory"], order["memory"]))
    resource.setrlimit(resource.RLIMIT_FSIZE, (order["largest"],) * 2)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
except (ImportError, ValueError, OSError):
    pass
sys.setrecursionlimit(20000)
real, told, roots = sys.stdout, io.StringIO(), tuple({sys.prefix, sys.base_prefix, sys.exec_prefix, *[p for p in sys.path if p], "/usr/share/zoneinfo"})
HARMLESS = frozenset("import compile exec builtins.id marshal.loads marshal.load array.__new__ object.__getattr__ object.__setattr__ object.__delattr__ sys._getframe sys._getframemodulename function.__new__ time.sleep "
                     "sys.excepthook sys.unraisablehook gc.get_objects gc.get_referents gc.get_referrers ctypes.addressof cpython.PyInterpreterState_New".split())
def inside(path, *tops):
    path = os.path.realpath(path.decode("utf-8", "replace") if isinstance(path, bytes) else path)
    return any(path == t or path.startswith(t + os.sep) for t in tops)
def guard(event, args):
    if event in HARMLESS:
        return
    if work:
        if event in ("open", "os.listdir", "os.scandir", "os.mkdir", "os.remove", "os.rmdir", "os.rename", "os.truncate", "os.utime", "os.chmod"):
            path, mode, flags = (*args, None, 0, 0)[:3] if event == "open" else (args[0], None, 0)
            writes = event == "open" and (mode and set(str(mode)) & set("wax+") or isinstance(flags, int) and flags & 0o3103) or event not in ("open", "os.listdir", "os.scandir")
            paths = [p for p in ((path, args[1]) if event == "os.rename" else (path,)) if isinstance(p, (str, bytes))]
            if all(inside(p, work) if writes else inside(p, work, data, *order["readable"]) or str(p).startswith(roots) for p in paths):
                return
            raise PermissionError(f"{'data/ is only for reading, and nothing is written outside the working folder' if writes else 'There is no such file for this program'}: {paths[0] if paths else ''}")
        if event.split(".")[0] in ("glob", "pathlib", "shutil", "tempfile", "mmap", "code", "cpython", "weakref", "csv", "logging", "array", "time", "signal") or event in ("os.putenv", "os.unsetenv", "os.walk", "os.fwalk", "sys.setrecursionlimit", "builtins.breakpoint"):
            return
        raise PermissionError(f"programs may only compute and use the files of their folder ({event})")
    if event in ("open", "os.listdir", "os.scandir"):       # libraries read their own files as they go
        path, mode, flags = (*args, None, 0, 0)[:3] if event == "open" else (args[0], None, 0)
        path = path.decode("utf-8", "replace") if isinstance(path, bytes) else path
        if not (mode and set(str(mode)) & set("wax+")) and not (isinstance(flags, int) and flags & 0o3103) and isinstance(path, str) and ".." not in path and path.startswith(roots):
            return
        raise PermissionError("programs may not use files")
    raise PermissionError("programs may only compute")
def seal():
    """On Linux the kernel refuses this process other programs and the network, whatever happens in here."""
    import ctypes, platform, struct
    calls = {"x86_64": (0xC000003E, (41, 42, 43, 49, 50, 53, 56, 57, 58, 59, 62, 101, 200, 234, 288, 310, 311, 322, 425, 434, 435)),
             "aarch64": (0xC00000B7, (117, 129, 130, 131, 198, 199, 200, 201, 202, 203, 220, 221, 242, 270, 271, 281, 425, 434, 435))}.get(platform.machine())
    if not sys.platform.startswith("linux") or not calls:
        return
    kind, barred = calls
    steps = [(0x20, 0, 0, 4), (0x15, 0, len(barred) + 3, kind), (0x20, 0, 0, 0), (0x35, len(barred) + 1, 0, 0x40000000)]
    steps += [(0x15, len(barred) - i, 0, n) for i, n in enumerate(barred)] + [(0x06, 0, 0, 0x7FFF0000), (0x06, 0, 0, 0x00050001)]
    body = ctypes.create_string_buffer(b"".join(struct.pack("HBBI", *s) for s in steps))
    class Filter(ctypes.Structure):
        _fields_ = [("len", ctypes.c_ushort), ("filter", ctypes.c_void_p)]
    libc = ctypes.CDLL(None, use_errno=True)
    libc.prctl.argtypes = [ctypes.c_int, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong]
    libc.prctl(38, 1, None, 0, 0)
    libc.prctl(22, 2, ctypes.cast(ctypes.pointer(Filter(len(steps), ctypes.addressof(body))), ctypes.c_void_p), 0, 0)
def fence():
    """On Linux the kernel also refuses this process every file that does not belong to its work."""
    import ctypes, struct
    libc = ctypes.CDLL(None, use_errno=True)
    libc.syscall.restype, number = ctypes.c_long, ctypes.c_long
    version = libc.syscall(number(444), None, number(0), number(1)) if sys.platform.startswith("linux") else 0
    if version < 1:
        return False
    every = (1 << 13) - 1 | (1 << 13) * (version >= 2) | (1 << 14) * (version >= 3)
    attr, reads, writes = struct.pack("Q", every), 1 | 4 | 8, every & ~(1 << 6 | 1 << 9 | 1 << 10 | 1 << 11 | 1 << 12)
    rules = libc.syscall(number(444), attr, number(len(attr)), number(0))
    for path, may in [*((p, reads) for p in (*roots, *order["readable"], data, "/usr/lib", "/usr/lib64", "/lib", "/lib64", "/usr/share/fonts", "/usr/share/zoneinfo", "/etc/ld.so.cache", "/etc/localtime", "/dev/urandom", "/dev/null", "/proc/cpuinfo", "/proc/meminfo", "/sys/devices/system/cpu")), (work, writes)]:
        try:
            at = os.open(path, os.O_PATH | os.O_CLOEXEC)
        except OSError:
            continue
        libc.syscall(number(445), number(rules), number(1), struct.pack("=Qi", may if os.path.isdir(path) else may & (1 | 2 | 4 | 1 << 14), at), number(0))
        os.close(at)
    libc.prctl(38, 1, None, 0, 0)
    return libc.syscall(number(446), number(rules), number(0)) == 0
def plain(v, deep=0):
    if v is None or isinstance(v, (bool, int, str)):
        return v
    if isinstance(v, float):
        return v if v == v and abs(v) != float("inf") else repr(v)
    if deep < 6 and isinstance(v, dict):
        return {str(k): plain(x, deep + 1) for k, x in list(v.items())[:2000]}
    if deep < 6 and isinstance(v, (list, tuple, set, frozenset)):
        return [plain(x, deep + 1) for x in list(v)[:2000]]
    if deep < 6 and hasattr(v, "tolist"):
        return plain(v.tolist(), deep + 1)
    return str(v)
name = order["name"]
reply, space = {"ok": False}, {"__name__": "__main__", **order["given"]}
if work:
    import os
    os.chdir(work)
    space["__file__"] = os.path.join(work, name)
sys.argv, sys.stdin = [name], io.StringIO("")
code = compile(order["source"], name, "exec")
for module in order["modules"]:                 # libraries set themselves up before the door is closed
    try:
        __import__(module)
    except ImportError:
        pass
try:
    if work:
        fence()
    seal()
except Exception:                               # where the kernel cannot help, the guard below still stands
    pass
sys.addaudithook(guard)
sys.stdout = told
try:
    exec(code, space)
    if order.get("call"):
        reply["values"] = []
        for args in order["inputs"]:
            try:
                reply["values"].append([True, plain(space[order["call"]](*args))])
            except Exception as error:
                reply["values"].append([False, f"{type(error).__name__}: {error}"[:300]])
    elif "answer" in space and not callable(space["answer"]):
        reply["value"] = plain(space["answer"])
    reply["ok"] = True
except SystemExit:
    reply["ok"] = True
except BaseException as error:
    line, t = None, error.__traceback__
    while t:
        line = t.tb_lineno if t.tb_frame.f_code.co_filename == name else line
        t = t.tb_next
    said = order["source"].split("\n")[line - 1].strip() if work and line else ""
    reply["error"] = f"{type(error).__name__}: {error}"[:600] + (f" (line {line}{': ' + said[:200] if said else ''})" if line else "")
finally:
    sys.stdout = real
reply["out"] = told.getvalue()[:order["most"]]
print("\n" + json.dumps(reply))
'''


def vet(source, files=False):
    """What speaks against running a program, or None. files: it has a folder of its own to work in."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError, RecursionError, MemoryError) as error:
        return f"SyntaxError: {error}"[:300]
    if files:
        used = {n for node in ast.walk(tree) for n in ([a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else [])}
        missing = sorted(n for n in used if n.split(".")[0] not in WITH_FILES)
        return f"The module {missing[0] or '(relative)'} is not available. Available: {', '.join(sorted(WITH_FILES))}." if missing else None
    for node in ast.walk(tree):
        names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else []
        for name in names:
            if name.split(".")[0] not in MODULES or WAYS_OUT & set(name.split(".")):
                return f"The module {name or '(relative)'} is not available. Available: {', '.join(sorted(MODULES))}."
        if isinstance(node, ast.ImportFrom) and any(a.name in WAYS_OUT for a in node.names) or isinstance(node, ast.Attribute) and node.attr in WAYS_OUT and isinstance(node.value, (ast.Name, ast.Attribute)) and (node.value.id if isinstance(node.value, ast.Name) else node.value.attr) != "self":
            return f"{next((a.name for a in node.names if a.name in WAYS_OUT), '') if isinstance(node, ast.ImportFrom) else node.attr} is not available in here. A program can only compute."
        if isinstance(node, ast.Name) and node.id in BARRED:
            return f"{node.id} is not available in here. Put the data into the program itself."
        if isinstance(node, ast.Attribute) and node.attr.startswith("_") and node.attr not in SPARED:
            return f"The attribute {node.attr} is not available in here."
    return None


def needed(source):
    """The modules a program uses, by their full names."""
    out = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            out |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            out |= {node.module, *(f"{node.module}.{a.name}" for a in node.names if (node.module or "").split(".")[0] in ("scipy", "sympy", "matplotlib"))}
    return sorted(out)


def drawing(home):
    """Where matplotlib keeps its list of fonts. It has to look for them once, which no program in the room could do."""
    place = Path(home) / "drawing"
    if not place.exists() and find_spec("matplotlib"):
        place.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, "-I", "-B", "-c", "import matplotlib.font_manager"], env={**os.environ, "MPLCONFIGDIR": str(place), "MPLBACKEND": "Agg"}, capture_output=True, timeout=120)
    return str(place.resolve())


def run(source, call=None, inputs=(), seconds=10, memory=1_500_000_000, given=None, folder=None, name="program", shared=None):
    """Run a program, which finds what is `given` in variables of those names. Returns {"ok", "out": what it printed, "value": its variable `answer`} or, for a call, "values": [[worked, value]]; "error" if it failed.
    folder: where it finds data/ to read and work/ to write in, if it works with files. shared: where the list of fonts is kept for all of them."""
    fault = vet(source, bool(folder))
    if fault:
        return {"ok": False, "out": "", "error": fault}
    order = {"source": source, "call": call, "inputs": [list(i) for i in inputs], "seconds": max(1, int(seconds)), "modules": needed(source), "memory": memory, "most": MOST, "given": given or {}, "largest": 0, "name": name}
    env = {"OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0", **{k: os.environ[k] for k in ("SYSTEMROOT",) if k in os.environ}}
    if folder:
        home, fonts = Path(folder).resolve(), drawing(shared or Path(folder).resolve().parent)
        (home / "work").mkdir(parents=True, exist_ok=True)
        (home / "data").mkdir(exist_ok=True)
        if not (home / "work" / "data").is_symlink():
            (home / "work" / "data").symlink_to(home / "data", target_is_directory=True)
        order.update(work=str(home / "work"), data=str((home / "data").resolve()), readable=[fonts], largest=LARGEST)
        env.update(MPLCONFIGDIR=fonts, MPLBACKEND="Agg", HOME=str(home / "work"), TMPDIR=str(home / "work"))
    try:
        done = subprocess.run([sys.executable, "-I", "-B", "-c", INSIDE], input=json.dumps(order), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=seconds + 5, env=env)
    except subprocess.TimeoutExpired:
        return {"ok": False, "out": "", "error": f"It did not finish within {seconds} seconds."}
    try:
        return json.loads(done.stdout.rsplit("\n", 2)[-2])
    except (ValueError, IndexError):
        return {"ok": False, "out": "", "error": f"It was stopped after {seconds} seconds of computing." if done.returncode in (-9, -24, 137, 152) else "It ran out of memory or time." if done.returncode else "It said nothing."}
