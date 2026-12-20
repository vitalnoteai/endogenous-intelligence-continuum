"""Data normalization and observable checks shared by the registered probes."""

from dataclasses import asdict, is_dataclass
import hashlib
import json
import math


def plain(x):
    if is_dataclass(x):
        return plain(asdict(x))
    if isinstance(x,dict):
        return {str(k):plain(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):
        return [plain(v) for v in x]
    if isinstance(x,(set,frozenset)):
        return sorted(plain(v) for v in x)
    if hasattr(x,"tolist"):
        return plain(x.tolist())
    return x


def encoded(x):
    return (json.dumps(plain(x),sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()


def fingerprint(x):
    return hashlib.sha256(encoded(x)).hexdigest()


def close(a,b,tol=1e-7):
    if not math.isclose(a,b,rel_tol=0,abs_tol=tol):
        raise ValueError(f"Numerical identity failed: {a} versus {b} (tolerance {tol})")


def select(obj,keys):
    return {k:obj[k] for k in keys.split()}


def cell(factors,workload,opening,metrics,trace):
    return dict(factors=factors,workload_sha256=workload,initial_state_or_fixture_sha256=opening,
                metrics=plain(metrics),trace=plain(trace))
