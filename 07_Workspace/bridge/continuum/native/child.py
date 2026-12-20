"""One fixed, hash-verified archive per offline process. Never import learned code."""
from contextlib import redirect_stdout
import csv
import hashlib
import importlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import sys
import time
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[3] / "06_Competitive_Validation"
REGISTRY = RESEARCH / "provenance/domain_smoke/execution_registry.csv"


def offline(event, args):
    if event.startswith(("socket.connect", "socket.bind", "socket.getaddrinfo", "subprocess.Popen", "os.system")):
        raise RuntimeError("The native instrument is offline.")


def stage(data, row, work):
    if hashlib.sha256(data).hexdigest() != row["archive_sha256"]:
        raise ValueError("Unrecognized archive.")
    with ZipFile(io.BytesIO(data)) as archive:
        kernel = PurePosixPath(row["kernel"])
        if hashlib.sha256(archive.read(str(kernel))).hexdigest() != row["kernel_sha256"]:
            raise ValueError("Unrecognized kernel.")
        for entry in archive.infolist():
            name = PurePosixPath(entry.filename)
            if (name.is_absolute() or ".." in name.parts or "\\" in entry.filename or
                    any(":" in part for part in name.parts) or entry.external_attr >> 28 == 10):
                raise ValueError("Invalid member path.")
            if (entry.is_dir() or "__pycache__" in name.parts or
                    name.suffix.lower() in (".dll", ".exe", ".pyd", ".so", ".pyc", ".pyo", ".nbc", ".nbi")):
                continue
            if len(kernel.parts) > 1 and name.parts[0] != kernel.parts[0]:
                continue
            # D23 carries a deeply nested, unrelated research history. The
            # entire executable package for this case is in the code folder.
            if row["domain_id"] == "D23" and not name.is_relative_to(kernel.parent):
                continue
            target = work.joinpath(*name.parts)
            if not target.resolve().is_relative_to(work):
                raise ValueError("Invalid target.")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(entry))
    return work.joinpath(*kernel.parts)


def run(d, batch, reverse=False):
    root = Path.cwd().resolve()
    with REGISTRY.open(encoding="utf-8-sig", newline="") as stream:
        row = next(r for r in csv.DictReader(stream) if r["domain_id"] == d)
    sys.addaudithook(offline)
    sys.path[:0] = [str(HERE), str(RESEARCH / "phase_i/models")]
    from instruments import observe, SWITCHES
    import bindings, care, late  # resolve verified adapters before any archive-local modules
    path = stage((root / "source.zip").read_bytes(), row, root)
    home = root / Path(row["kernel"]).parts[0] if "/" in row["kernel"] else root
    sys.path[:0] = [str(path.parent), str(home)]
    os.chdir(path.parent if "D13" <= d <= "D18" or d in ("D28", "D30") else home)
    name = path.stem
    if (path.parent / "__init__.py").is_file():
        name = ".".join(path.relative_to(home).with_suffix("").parts)
    m = importlib.import_module(name)
    if Path(m.__file__).resolve() != path:
        raise ValueError("Unexpected kernel origin.")
    results = []
    for seed, dose in batch:
        if not 0 < seed < 10**8 or dose not in (.5, 1, 1.5) or (d in SWITCHES and dose != 1):
            raise ValueError("Unregistered controls.")
        start = time.monotonic()
        first = int((seed % 2 == 0) != reverse)
        arms = {str(arm): observe(d, m, seed, dose if arm else 0) for arm in (first, 1 - first)}
        results.append(dict(seed=seed, dose=dose, reference=arms["0"], probe=arms["1"],
                            seconds=round(time.monotonic() - start, 4)))
    return dict(domain=d, kernel=row["kernel_sha256"], results=results)


if __name__ == "__main__":
    with open(os.devnull, "w") as devnull, redirect_stdout(devnull):
        output = run(sys.argv[1], json.load(sys.stdin), "--reverse" in sys.argv)
    print(json.dumps(output, allow_nan=False, separators=(",", ":")))
