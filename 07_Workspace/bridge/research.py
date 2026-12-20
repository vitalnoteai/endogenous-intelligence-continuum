"""Read the EIC evidence and run two bounded, development-only operators."""
import csv
import gzip
import hashlib
import io
import json
import math
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
from types import SimpleNamespace
from typing import Literal

from pydantic import Field

from .contracts import Inputs, Result, Skill

ROOT = Path(__file__).resolve().parents[2]
PHASE = "06_Competitive_Validation/phase_i"
REGISTRY = f"{PHASE}/mechanisms/registry"
RESERVE = f"{PHASE}/matched_tests/reserve_dispatch/feasibility"
ATLAS = "03_Data/Thirty_Domain_Atlas.csv"
DEVELOPMENT = "Development evidence only. No promotion, field validation or whole-system simulation."


def _read(relative: str) -> bytes:
    manifest = json.loads((ROOT / "FILE_MANIFEST.json").read_bytes())
    expected = next((f["sha256"] for f in manifest["files"] if f["path"] == relative), None)
    path = (ROOT / relative).resolve()
    if not expected or not path.is_relative_to(ROOT):
        raise ValueError(f"Unregistered research source {relative}")
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != expected:
        raise ValueError(f"Research source checksum mismatch for {relative}")
    return content


class _ResearchLoader(SourceFileLoader):
    """Compile the verified bytes directly, bypassing bytecode caches in the research tree."""

    def get_code(self, fullname):
        return self.source_to_code(_read(Path(self.path).relative_to(ROOT).as_posix()), self.path)


def _load(relative):
    # Only fixed repository paths below are loadable. Never import a caller-supplied name.
    loader = _ResearchLoader("eic_" + Path(relative).stem, str(ROOT / relative))
    module = module_from_spec(spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


def _registry():
    registry = _load(f"{REGISTRY}.py")
    entries = json.loads(_read(f"{REGISTRY}.json"))
    if registry.build() != entries:
        raise ValueError("Mechanism definitions, sources or evidence differ from the registry.")
    return registry, entries


class Atlas(Inputs):
    query: str = Field("", max_length=200, description="Domain ID or words in the domain, result or comparison. Blank lists all.")


def atlas(args: Atlas) -> Result:
    terms = args.query.casefold().split()
    records = csv.DictReader(io.StringIO(_read(ATLAS).decode("utf-8-sig")))
    rows = []
    for row in records:
        entry = dict(id=row["domain_id"], domain=row["domain"],
                     result=row["primary_modeled_result_from_table_5"],
                     comparison=row["secondary_result_or_comparator_from_table_5"])
        searchable = " ".join(entry.values()).casefold()
        if all(term in searchable for term in terms):
            rows.append(entry)
    return Result(
        summary=f"Found {len(rows)} matching domains in the published atlas.",
        data={"rows": rows}, sources=[ATLAS, "03_Data/Domain_Source_Crosswalk.csv"],
        limitations=["Reported model results use different units and comparators. Each comparison applies only to its own study."],
    )


class Mechanisms(Inputs):
    mechanism: str = Field("", max_length=80, description="Registered name, e.g. projection. Blank browses the registry.")
    domain: str = Field("", max_length=8, description="Domain ID, e.g. D03. Required to resolve a mechanism.")


def mechanisms(args: Mechanisms) -> Result:
    registry, entries = _registry()
    name, domain = args.mechanism.strip().lower(), args.domain.strip().upper()
    if name:
        if name not in entries:
            raise ValueError("Unknown mechanism. Leave the name blank to browse the registry.")
        if domain not in entries[name]["domains"]:
            raise ValueError(f"Select a registered domain for {name} from {', '.join(entries[name]['domains'])}.")
        names = registry.resolve(entries, name, domain, "development")
        summary = f"Resolved {name} for {domain} in dependency order."
    else:
        names = [n for n, op in entries.items() if not domain or domain in op["domains"]]
        summary = f"Found {len(names)} development mechanisms."
    rows = [
        dict(mechanism=n, domains=", ".join(entries[n]["domains"]), stage=entries[n]["stage"],
             requires=", ".join(entries[n]["requires"]), invariant=entries[n]["invariant"],
             limit=entries[n]["limit"]) for n in names
    ]
    sources = [f"{REGISTRY}.json", f"{REGISTRY}.py"]
    if name:
        sources.extend(f"{PHASE}/{entries[n][key]}" for n in names for key in ("source", "evidence"))
    return Result(summary=summary, data={"rows": rows}, sources=sources,
                  limitations=[DEVELOPMENT, "Resolution checks scope and dependencies without running those operators."])


def _operator(name, domain, relative):
    registry, entries = _registry()
    registry.resolve(entries, name, domain, "development")
    op = entries[name]
    if op["admitted"] or f"{PHASE}/{op['source']}" != relative:
        raise ValueError("Unexpected implementation or admission status.")
    return _load(relative), op


class Racks(Inputs):
    work: float = Field(ge=0, le=64, description="Total node equivalents to distribute among eight racks.")
    peak: float = Field(ge=0, le=8, description="Highest eligible equal share observed so far per rack, including this step.")
    step: int = Field(0, ge=0, le=2**31 - 1, description="Interval index for rotating the allocation.")


def racks(args: Racks) -> Result:
    if args.work > 8 * args.peak:
        raise ValueError("The per-rack peak cannot accommodate the requested work on eight racks.")
    path = f"{PHASE}/cooling/dispatch.py"
    module, op = _operator("rack_slots", "D14", path)
    equal = [args.work / 8] * 8
    assigned, status = module.project(equal, args.peak, args.step)
    if abs(math.fsum(assigned) - args.work) > 1e-9 or max(assigned) > args.peak + 1e-10:
        raise ValueError("Allocation failed the work or peak constraint.")
    before, after = module.slots(equal), module.slots(assigned)
    rows = [{"rack": i + 1, "equal": equal[i], "assigned": x} for i, x in enumerate(assigned)]
    return Result(
        summary=f"D14 allocated {args.work:g} node equivalents across eight racks. Active slots changed from {before} to {after}.",
        data=dict(rows=rows, status=status, stage=op["stage"], source_sha256=op["source_sha256"],
                  equal_slots=before, assigned_slots=after),
        sources=[path, f"{PHASE}/cooling/README.md", f"{REGISTRY}.json"],
        limitations=[DEVELOPMENT, op["limit"], "Assumes powered racks, full battery, no events and no backlog."],
    )


class Dispatch(Inputs):
    domain: Literal["D02", "D03", "D04"] = Field(description="D02 requests, D03 MWh or D04 cubic metres.")
    critical: float = Field(ge=0, le=1e9, description="Critical demand in the selected profile's units.")
    routine: float = Field(ge=0, le=1e9, description="Routine demand in the same units.")
    stock: float = Field(ge=0, le=1e9, description="Opening reserve in the same units.")
    source: float = Field(1, ge=0, le=1, description="Available fraction of rated production, from 0 to 1.")
    wear: float = Field(0, ge=0, le=1e9, description="Opening burden in model units.")


def dispatch_instrument(domain):
    """Pin one verified operator and equipment profile for a measurement series."""
    path, traces = f"{RESERVE}/boundary.py", f"{RESERVE}/traces.json.gz"
    _read(f"{RESERVE}/protocol.json")
    module, op = _operator("dispatch", domain, path)
    # Only the shared equipment parameters come from the recorded cases.
    cases = json.loads(gzip.decompress(_read(traces)))["cases"]
    profiles = [c["profile"] for c in cases if c["domain"] == domain]
    if not profiles or any(p != profiles[0] for p in profiles):
        raise ValueError("A single consistent equipment profile is required.")
    return module, op, SimpleNamespace(**profiles[0])


def dispatch(args: Dispatch) -> Result:
    return measure_dispatch(args, dispatch_instrument(args.domain))


def measure_dispatch(args, instrument):
    path, traces = f"{RESERVE}/boundary.py", f"{RESERVE}/traces.json.gz"
    module, op, p = instrument
    if args.stock > p.reserve_cap:
        raise ValueError(f"Opening stock exceeds the {args.domain} capacity of {p.reserve_cap:g} {p.unit}.")
    state = (0.0, 0.0, args.stock, args.wear)
    release, charge = module.continuous(p, state, (args.critical, args.routine, args.source))
    available = max(0.0, p.capacity * args.source - p.capacity_loss * args.wear)
    shortfall = max(0.0, args.critical + args.routine - available - release)
    close = args.stock - release + p.charge_eff * charge
    wear = p.decay * args.wear + p.burden_per_m * release
    return Result(
        summary=(f"{p.name} released {release:g} {p.unit} and charged {charge:g} {p.unit} before conversion. "
                 f"Immediate shortfall was {shortfall:g} {p.unit}. Closing reserve was {close:g} {p.unit}."),
        data=dict(domain=args.domain, stage=op["stage"], source_sha256=op["source_sha256"], unit=p.unit,
                  available=available, release=release, charge=charge, shortfall=shortfall,
                  closing_stock=close, closing_wear=wear),
        sources=[path, traces, f"{RESERVE}/protocol.json", f"{REGISTRY}.json"],
        limitations=[DEVELOPMENT, op["limit"], "One interval with no opening queue. Recovery and future demand are untested."],
    )


SKILLS = [
    Skill("eic.atlas", "Search the domain atlas", "Find reported results and comparisons across 30 studies.",
          ["Research", "Discover"], Atlas, atlas),
    Skill("eic.mechanisms", "Explore mechanisms", "Browse the development registry or resolve dependencies for one domain.",
          ["Discover", "Research", "Validate"], Mechanisms, mechanisms),
    Skill("eic.racks", "Allocate rack work", "Compare equal sharing with the D14 bounded allocation.",
          ["Analyze", "Invent"], Racks, racks),
    Skill("eic.dispatch", "Test reserve dispatch", "Calculate release, recharge and unmet demand for one interval.",
          ["Analyze", "Validate"], Dispatch, dispatch),
]
