"""Export anonymous first-LP numeric coefficients from an authenticated original kernel."""
import argparse
from contextlib import redirect_stdout
import gzip
import hashlib
import importlib.util
import inspect
import io
import json
import math
from pathlib import Path, PurePosixPath
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "protocol.json").read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def matrix(mat):
    from scipy.sparse import csr_matrix
    a = csr_matrix(mat)
    a.sum_duplicates()
    a.eliminate_zeros()
    a.sort_indices()
    return {"shape": list(a.shape), "ptr": a.indptr.tolist(), "col": a.indices.tolist(), "values": a.data.tolist()}


def kernel(path):
    with path.open("rb") as f:
        identity = hashlib.file_digest(f, "sha256").hexdigest()
    if identity == P["owner_sha256"]:
        with ZipFile(path) as z:
            names = [n for n in z.namelist() if PurePosixPath(n).name == P["archive"]]
            if len(names) != 1:
                raise ValueError("ambiguous domain package")
            inner = z.read(names[0])
        if sha(inner) != P["archive_sha256"]:
            raise ValueError("domain package identity differs")
        path = io.BytesIO(inner)
    elif identity != P["archive_sha256"]:
        raise ValueError("unknown package identity")
    with ZipFile(path) as z:
        raw = z.read(P["kernel"])
    if sha(raw) != P["kernel_sha256"]:
        raise ValueError("native module differs")
    return raw


class Captured(Exception):
    pass


def collect(module):
    grid = module.build_grid(module.node_data(), "homeostatic", seed=2419)
    cases = []
    for hour in P["hours"]:
        for factor in P["load_multipliers"]:
            def capture(c, **kwargs):
                state = inspect.currentframe().f_back.f_locals
                if kwargs["method"] != "highs" or kwargs["options"] != {"time_limit": 6}:
                    raise ValueError("unexpected native solver interface")
                bounds = [[float(v) for v in pair] for pair in kwargs["bounds"]]
                if any(not math.isfinite(v) for pair in bounds for v in pair):
                    raise ValueError("certificate requires finite bounds")
                cases.append({"id": f"h{hour}-load{factor}", "c": c.tolist(),
                              "eq": matrix(kwargs["A_eq"]), "beq": kwargs["b_eq"].tolist(),
                              "ub": matrix(kwargs["A_ub"]), "bub": kwargs["b_ub"].tolist(),
                              "bounds": bounds, "blocks": {k: int(state[k]) for k in
                                  ("n", "offset_shed", "offset_bat", "offset_th", "offset_dc")},
                              "native_method": kwargs["method"], "native_options": kwargs["options"]})
                raise Captured()
            with patch.object(module, "linprog", capture):
                try:
                    module.dispatch(grid, {"type":"routine", "load_multiplier": factor}, time_h=hour, seed=4291)
                except Captured:
                    continue
                raise ValueError("no native solver call captured")
    return cases


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    with TemporaryDirectory(prefix="native-d13-lp-") as tmp:
        target = Path(tmp)/"original"/"code"/"grid_engine.py"
        target.parent.mkdir(parents=True)
        target.write_bytes(kernel(args.source))
        spec = importlib.util.spec_from_file_location("original_d13_grid", target)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        with redirect_stdout(io.StringIO()):
            spec.loader.exec_module(module)
            cases = collect(module)
    raw = canonical({"protocol_sha256": sha((HERE/"protocol.json").read_bytes()),
                     "generator_sha256": sha(Path(__file__).read_bytes()), "cases": cases})
    with args.output.open("xb") as stream:
        stream.write(gzip.compress(raw, mtime=0))
    print(json.dumps({"instances": len(cases), "raw_sha256": sha(raw), "solves": 0,
                      "shapes": [[len(c["c"]),len(c["beq"]),len(c["bub"])] for c in cases]}))


if __name__ == "__main__":
    main()
