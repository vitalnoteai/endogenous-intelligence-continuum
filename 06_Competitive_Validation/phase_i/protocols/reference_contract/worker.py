"""Offline one-arm worker. Its input contains ingredient columns and identifiers only."""
import ctypes as C
from ctypes import wintypes as W
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import sys
import time

from inputs import NATIVE, P, need


def configure_resources():
    need(sys.platform == "win32" and C.sizeof(C.c_void_p) == 8, "frozen worker requires Windows x64")
    k = C.WinDLL("kernel32", use_last_error=True)
    size = C.c_size_t

    def api(name, result, args):
        method = getattr(k, name)
        method.restype, method.argtypes = result, args
        return method

    def checked(value):
        if not value:
            raise C.WinError(C.get_last_error())
        return value

    proc = api("GetCurrentProcess", W.HANDLE, [])()
    current, system = size(), size()
    checked(api("GetProcessAffinityMask", W.BOOL, [W.HANDLE, C.POINTER(size), C.POINTER(size)])(
        proc, C.byref(current), C.byref(system)))
    mask = current.value & -current.value
    checked(api("SetProcessAffinityMask", W.BOOL, [W.HANDLE, size])(proc, mask))

    class Basic(C.Structure):
        _fields_ = [("per_process_time", C.c_int64), ("per_job_time", C.c_int64),
                    ("flags", W.DWORD), ("minimum_working_set", size), ("maximum_working_set", size),
                    ("active_process_limit", W.DWORD), ("affinity", size), ("priority", W.DWORD),
                    ("scheduling_class", W.DWORD)]

    class Limits(C.Structure):
        _fields_ = [("basic", Basic), ("io_counters", C.c_uint64 * 6),
                    ("process_limit", size), ("job_limit", size), ("peak_process", size), ("peak_job", size)]

    job = checked(api("CreateJobObjectW", W.HANDLE, [C.c_void_p, W.LPCWSTR])(None, None))
    limits = Limits()
    limits.basic.flags = 0x100  # JOB_OBJECT_LIMIT_PROCESS_MEMORY
    limits.process_limit = P["worker_memory_limit_bytes"]
    checked(api("SetInformationJobObject", W.BOOL, [W.HANDLE, C.c_int, C.c_void_p, W.DWORD])(
        job, 9, C.byref(limits), C.sizeof(limits)))
    checked(api("AssignProcessToJobObject", W.BOOL, [W.HANDLE, W.HANDLE])(job, proc))
    query = api("QueryInformationJobObject", W.BOOL,
                [W.HANDLE, C.c_int, C.c_void_p, W.DWORD, C.POINTER(W.DWORD)])

    def peak_bytes():
        actual = Limits()
        checked(query(job, 9, C.byref(actual), C.sizeof(actual), None))
        return actual.peak_process
    return mask, peak_bytes


def main(arm, stage, projected):
    mask, peak_bytes = configure_resources()
    for package, expected in P["selected_versions"].items():
        actual = platform.python_version() if package == "python" else version(package)
        need(actual == expected, f"{package} version differs: {actual}")
    def offline(event, args):
        if event in {"socket.connect", "socket.getaddrinfo"}:
            raise RuntimeError("model worker requires offline operation")
    sys.addaudithook(offline)
    os.chdir(stage)
    sys.path.insert(0, str(stage))
    import numpy as np
    import materials_engine as m
    from threadpoolctl import threadpool_limits
    from lightgbm import LGBMRegressor

    data = json.loads(projected.read_bytes())
    need(set(data) == {"rows"} and all(set(r) == {"id", "group", "x"} for r in data["rows"]),
         "worker input contains a forbidden field")
    target = np.asarray([r["x"] for r in data["rows"]], dtype=float)
    need(target.shape == (len(data["rows"]), 7) and np.isfinite(target).all(), "bad predictor input")
    need(Path(m.__file__).resolve() == stage / "materials_engine.py" and m.FEATURES == NATIVE,
         "incorrect native feature binding")
    df = m.dataset()
    train, validation, _ = m.split_groups(df, seed=2031)
    x, y = df[m.FEATURES].to_numpy(), df.strength_mpa.to_numpy()
    start, cpu = time.perf_counter(), time.process_time()
    with threadpool_limits(limits=1):
        if arm == "native":
            estimator, selected, _, _ = m.fit_strength_models(df, train, validation)
            predictions = estimator.predict(target)
        elif arm == "lightgbm":
            fitted, errors = [], []
            for spec in P["reference_presets"]:
                model = LGBMRegressor(**spec, random_state=17, n_jobs=1, verbosity=-1,
                                      deterministic=True, force_col_wise=True)
                model.fit(x[train], y[train])
                estimates = model.booster_.predict(x[validation], num_threads=1)
                errors.append(float(np.mean(np.abs(y[validation] - estimates))))
                fitted.append(model.booster_)
            selected = int(np.argmin(errors))
            predictions = fitted[selected].predict(target, num_threads=1)
        else:
            raise ValueError("unknown arm")
    need(len(predictions) == len(target) and np.isfinite(predictions).all(), "incomplete predictions")
    return {"arm": arm, "selected": selected, "affinity_mask": mask,
            "model_wall_s": time.perf_counter() - start, "model_cpu_s": time.process_time() - cpu,
            "peak_job_process_memory_bytes": peak_bytes(), "fits": 4,
            "training_rows": len(train), "validation_rows": len(validation),
            "predictions_mpa": [float(v) for v in predictions]}


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1], Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve()),
                     allow_nan=False))
