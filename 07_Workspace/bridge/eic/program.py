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
import re
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path

MODULES = frozenset("abc array ast base64 binascii bisect calendar cmath collections copy dataclasses datetime decimal enum fractions functools graphlib hashlib heapq itertools json math "
                    "numbers numpy operator random re scipy statistics string struct sympy textwrap time typing unicodedata zlib zoneinfo".split())
BARRED = frozenset("open exec eval compile input breakpoint help exit quit globals locals vars getattr setattr delattr memoryview __import__ __builtins__ __loader__ __spec__".split())
SPARED = frozenset("__init__ __name__ __main__ __repr__ __str__ __eq__ __lt__ __le__ __gt__ __ge__ __hash__ __len__ __iter__ __next__ __getitem__ __setitem__ __contains__ __call__ __add__ __sub__ "
                   "__mul__ __truediv__ __floordiv__ __mod__ __neg__ __abs__ __post_init__ __enter__ __exit__ __slots__ __radd__ __rmul__ _replace _asdict _fields _make __bool__".split())
WAYS_OUT = frozenset("sys os io builtins importlib ctypes ctypeslib posix nt subprocess shutil pickle marshal codecs pathlib inspect gc threading multiprocessing socket runpy pkgutil modules environ f2py attrgetter methodcaller get_type_hints".split())
WITH_FILES = MODULES | {m for m in "os sys io ast csv glob pathlib shutil signal warnings logging argparse traceback contextlib tempfile platform secrets pprint pandas matplotlib sklearn networkx mpl_toolkits pdfplumber pdfminer".split() if m in sys.stdlib_module_names or find_spec(m)}
LARGEST = 200_000_000               # bytes that a program may write into one file
MOST = 20000                        # letters of output kept

INSIDE = r'''
import io, json, os, sys, time
order = json.loads(sys.stdin.read())
work, data = order.get("work"), order.get("data")
try:
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (order["seconds"] + 2, order["seconds"] + 3))        # for what never comes back to Python. All else is stopped by the watch below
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
rounds, piece = {int(k): v for k, v in (order.get("rounds") or {}).items()}, [None, []]
def say(*words, **more):
    """Keeps apart what the last print has said, or the last loop of them."""
    if more.get("file") is not None:
        return print(*words, **more)
    part, at = io.StringIO(), sys._getframe(1).f_lineno
    print(*words, **{**more, "file": part})
    text, at = part.getvalue(), rounds.get(at, at)
    told.write(text)
    if at != piece[0] and text.strip():
        piece[:] = [at, []]
    if at == piece[0]:
        piece[1].append(text)
reply, space = {"ok": False}, {"__name__": "__main__", "print": say, **order["given"]}
spent, begun, last = {}, time.monotonic(), [time.process_time()]
def watch(_, frame):
    """Every twentieth of a second of computing: in which line of the program is it? When the time is up, that is told together with what it had printed."""
    now = time.process_time()
    while frame is not None and frame.f_code.co_filename != name:
        frame = frame.f_back
    if frame is not None:
        at = frame.f_lineno, frame.f_code.co_name
        spent[at] = spent.get(at, 0) + now - last[0]            # one call into a library can take long, and this only comes round when it is over
    last[0] = now
    if now < order["seconds"] and time.monotonic() - begun < order["seconds"] + 3:
        return
    lines, whole = order["source"].split("\n"), sum(spent.values()) or 1
    most = [(n / whole, line, where) for (line, where), n in sorted(spent.items(), key=lambda t: -t[1])[:4] if n > 0.05 * whole]
    reply["spent"] = [f"{share:.0%} in line {line}{'' if where.startswith('<') else ' in ' + where}: {lines[line - 1].strip()[:160]}" for share, line, where in most]
    reply["error"] = f"It was stopped after {order['seconds']} seconds of computing."
    reply["out"] = told.getvalue()[-order["most"]:]
    real.write("\n" + json.dumps(reply) + "\n")
    real.flush()
    os._exit(0)
if work:
    os.chdir(work)
    space["__file__"] = os.path.join(work, name)
sys.argv, sys.stdin = [name], io.StringIO("")
code = compile(order["source"], name, "exec")
lines, late, closed, values, asked = {}, set(), {}, {}, {int(k): v for k, v in (order.get("asked") or {}).items()}
def passed(at, line):
    """Counts how often each line of the program is reached, and between which values lie what its conditions ask about. After two thousand times enough is known of a function, and it runs on unwatched."""
    if id(at) in closed:
        if line not in lines:
            late.add(line)
        return sys.monitoring.DISABLE
    n = lines[line] = lines.get(line, 0) + 1
    if line in asked:
        here = sys._getframe(1).f_locals
        for key in asked[line]:
            x = here.get(key)
            if hasattr(x, "item") and getattr(x, "ndim", 1) == 0:
                x = x.item()
            if type(x) in (int, float, bool) and x == x and abs(x) != float("inf"):
                least, most = values.setdefault(line, {}).get(key, (x, x))
                values[line][key] = (min(least, x), max(most, x))
    if n >= 2000:
        closed[id(at)] = [line for *_, line in at.co_lines() if line]
def every(at):
    yield at
    for part in at.co_consts:
        if hasattr(part, "co_code"):
            yield from every(part)
if order.get("asked") is not None and hasattr(sys, "monitoring"):
    try:
        sys.monitoring.use_tool_id(4, "ways taken")
        sys.monitoring.register_callback(4, sys.monitoring.events.LINE, passed)
        for part in every(code):
            sys.monitoring.set_local_events(4, part, sys.monitoring.events.LINE)
    except ValueError:
        pass
try:                                            # where a single call never comes back, this still says which one it was
    import faulthandler
    faulthandler.dump_traceback_later(order["seconds"] + 4, exit=True, file=sys.__stderr__)
except (ImportError, RuntimeError, ValueError, AttributeError):
    pass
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
    import signal
    signal.signal(signal.SIGPROF, watch)
    signal.setitimer(signal.ITIMER_PROF, 0.05, 0.05)
except (ImportError, AttributeError, ValueError):
    pass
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
reply["out"], reply["end"] = told.getvalue()[:order["most"]], "".join(piece[1])[:order["most"]]
if lines:
    reply["ways"] = {"lines": lines, "late": sorted(late), "values": values, "closed": sorted({line for part in closed.values() for line in part})}
print("\n" + json.dumps(reply))
'''


def states(source):
    """Does a program only state its result, instead of working it out? Then it is an opinion of whoever wrote it, and no test of one."""
    try:
        tree, known, said = ast.parse(source), set(), []
    except SyntaxError:
        return False

    def fixed(n):
        """Is it written down as it stands?"""
        if isinstance(n, ast.JoinedStr):
            return all(isinstance(v, ast.Constant) or fixed(v.value) for v in n.values)
        parts = [n.operand] if isinstance(n, ast.UnaryOp) else n.elts if isinstance(n, (ast.List, ast.Tuple, ast.Set)) else [*n.keys, *n.values] if isinstance(n, ast.Dict) else None
        return isinstance(n, ast.Constant) or isinstance(n, ast.Name) and n.id in known or parts is not None and all(map(fixed, parts))

    def named(n):
        return {t.id for x in (n.targets if isinstance(n, ast.Assign) else [n.target]) for t in ast.walk(x) if isinstance(t, ast.Name)}
    for n in tree.body:
        if isinstance(n, (ast.Assign, ast.AnnAssign)) and n.value is not None:
            said += [fixed(n.value)] if "answer" in named(n) else []
            known = known | named(n) if fixed(n.value) else known - named(n)
    places = sum(isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.For, ast.NamedExpr)) and "answer" in named(n) for n in ast.walk(tree))

    def always(lines):
        """Does every way through these lines set the answer?"""
        return any(isinstance(n, (ast.Assign, ast.AnnAssign)) and "answer" in named(n) or isinstance(n, ast.If) and always(n.body) and always(n.orelse) or isinstance(n, ast.With) and always(n.body) or
                   isinstance(n, ast.Try) and (always(n.finalbody) or always(n.body + n.orelse) and all(always(h.body) for h in n.handlers)) for n in lines)
    if places:
        # One that stands under a condition was chosen by the program, unless every branch holds the same. A program tried whether a call worked, and set answer = "3.11" if it did and answer = "3.11" if it did not:
        # the run had chosen nothing, and the figure, which was wrong, went on as the finding of a program.
        values = [n.value for n in ast.walk(tree) if isinstance(n, (ast.Assign, ast.AnnAssign)) and n.value is not None and "answer" in named(n)]
        return bool(len(said) == places and said[-1] or len(values) == places and all(map(fixed, values)) and len({ast.dump(v) for v in values}) == 1 and always(tree.body))
    shown = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "print"]
    return bool(shown) and all(any(isinstance(b, ast.Expr) and b.value is n for b in tree.body) and all(map(fixed, n.args)) for n in shown)


RESHAPING = frozenset("lower upper strip lstrip rstrip casefold title capitalize split splitlines join replace format items keys values startswith endswith compile escape str int float bool list tuple set frozenset dict len repr isinstance enumerate".split())
GIVEN = frozenset({"request", "table", "data"})


def believes(source, passed):
    """Does a test only hold a proposal against a result that its writer typed into it? Then what it says is the writer's opinion once more, and no test of it. passed: the proposals that it let through.

    A second nurse who reads the first one's figure back has checked no dose: there was one calculation, and it was counted as two. Of thirteen tests that had let a result through, five did nothing else. One held
    `if '3.11' in norm: return True` under the remark that this was a known fact. It was not, and the answer went out as tested, at 80 in 100.
    A test that works anything out apart from the proposal itself, such as what the request's figures come to or how its exchanges end, or that reads the request, has a measure of its own and is none of these."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        return False
    test = next((n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "holds" and n.args.args), None)
    if test is None:
        return False
    its, before = {test.args.args[0].arg}, None                  # the names of the proposal, and of whatever was made of it
    of_it = lambda n: any(isinstance(x, ast.Name) and x.id in its for x in ast.walk(n))
    while its != before:
        before = set(its)
        for n in ast.walk(tree):
            made = n.value if isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.NamedExpr)) else n.iter if isinstance(n, (ast.For, ast.comprehension)) else None
            if made is not None and of_it(made):
                its |= {x.id for t in (n.targets if isinstance(n, ast.Assign) else [n.target]) for x in ast.walk(t) if isinstance(x, ast.Name)}

    def works(n):
        """Is something worked out here, and not only the proposal read, reshaped and compared?"""
        if isinstance(n, ast.Name):
            return n.id in GIVEN
        if isinstance(n, (ast.BinOp, ast.AugAssign)):
            return not (isinstance(n.op, ast.Add) and of_it(n))            # putting a space around the proposal is no arithmetic
        if of_it(n):
            return False
        if isinstance(n, ast.Call):
            return (n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")) not in RESHAPING
        return isinstance(n, (ast.Subscript, ast.Attribute)) and isinstance(n.ctx, (ast.Store, ast.Del))          # what is moved about in a table of the request's things is worked out as well
    if any(works(n) for n in ast.walk(tree)):
        return False
    plain = lambda text: " ".join(str(text).replace("\\b", " ").replace("\\", "").lower().split())
    typed = [plain(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, (str, int, float)) and not isinstance(n.value, bool)]
    return any(plain(p) and re.search(rf"(?<![^\W_]){re.escape(plain(p))}(?![^\W_])", text) for p in passed for text in typed)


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


def rounds(source):
    """{line: where the outermost loop begins that it stands in}. What one loop prints belongs together."""
    out = {}
    for node in ast.walk(ast.parse(source)):        # outer ones come before inner ones
        if isinstance(node, (ast.For, ast.While)):
            for line in range(node.lineno, node.end_lineno + 1):
                out.setdefault(line, node.lineno)
    return out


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


def deeds(source):
    """A program without the remarks of its writer. They tell what it was meant to do, and that is often not what it does."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return source
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(n, clean=False) is not None:
            n.body = n.body[1:] or [ast.Pass()]
    return ast.unparse(tree)


def run(source, call=None, inputs=(), seconds=10, memory=1_500_000_000, given=None, folder=None, name="program", shared=None, asked=None):
    """Run a program, which finds what is `given` in variables of those names. Returns {"ok", "out": what it printed, "end": what its last print said, or the last loop of them, "value": its variable `answer`} or, for a call, "values": [[worked, value]]; "error" if it failed.
    folder: where it finds data/ to read and work/ to write in, if it works with files. shared: where the list of fonts is kept for all of them. asked: {line: names} of its conditions, if it is to be counted which ways it takes ("ways")."""
    fault = vet(source, bool(folder))
    if fault:
        return {"ok": False, "out": "", "error": fault}
    order = {"source": source, "call": call, "inputs": [list(i) for i in inputs], "seconds": max(1, int(seconds)), "modules": needed(source), "rounds": rounds(source), "asked": asked, "memory": memory, "most": MOST, "given": given or {}, "largest": 0, "name": name}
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
        out = json.loads(done.stdout.rsplit("\n", 2)[-2])
        if out.get("spent"):                    # whoever has to mend it hears where the time went
            out["error"] += f" Most of that went here: {'; '.join(out['spent'])}"
        return out
    except (ValueError, IndexError):
        stuck = re.search(rf'File "{re.escape(name)}", line (\d+)', done.stderr or "") if "Timeout (" in (done.stderr or "") else None
        if stuck:
            here = f"line {stuck[1]}: {source.split(chr(10))[int(stuck[1]) - 1].strip()[:160]}"
            return {"ok": False, "out": "", "error": f"It was stopped after {seconds} seconds, while it was still waiting for one call to come back: {here}", "spent": [f"at the end it was in one call that had not come back: {here}"]}
        return {"ok": False, "out": "", "error": f"It was stopped after {seconds} seconds of computing." if done.returncode in (-9, -24, 137, 152) else "It ran out of memory or time." if done.returncode else "It said nothing."}
