"""Audit frozen native limit witnesses, or replay their numerical expressions from original bytes."""
import argparse
import ast
from collections import Counter
import gzip
import hashlib
import io
import json
import math
import operator
from pathlib import Path, PurePosixPath
import sys
import zipfile

sys.dont_write_bytecode = True
from rules import CONTROL_MEANINGS, FIELD_REQUIREMENTS, R, gate

HERE = Path(__file__).resolve().parent
INVENTORY = HERE.parent / "source_inventory" / "inventory.json"
FIELD = HERE.parent / "field_anchors" / "observations.json.gz"
RESULTS = HERE / "results.json"
BUNDLE_SHA = "74b1c9c19e1a2265e4ca54453982bb721131d1413297cdd6d581332a8c2890f3"
EXPECTED_RECEIPT_DIGEST = "f10f47498ecb9178dc6de7f971b21bb5436a82aa1a53a8741b4f6422875922f5"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode()


def load_data(path):
    return json.loads(path.read_bytes())


def source_key(kernel, sibling):
    return str(PurePosixPath(kernel).with_name(sibling)) if sibling else kernel


def expression(tree, line, column, kind):
    matches = [n for n in ast.walk(tree) if type(n).__name__ == kind and
               getattr(n, "lineno", -1) == line and n.col_offset == column]
    require(matches, f"No {kind} at {line}:{column}")
    return max(matches, key=lambda n: (n.end_lineno, n.end_col_offset))


BINARY = {ast.Add: "add", ast.Sub: "sub", ast.Mult: "mul", ast.Div: "div"}
COMPARE = {ast.Lt: "lt", ast.LtE: "le", ast.Gt: "gt", ast.GtE: "ge", ast.Eq: "eq"}


def arithmetic(node, replacements, path="", used=None):
    """Translate only numeric arithmetic; never import or execute source files."""
    if used is None:
        used = set()
    if path in replacements:
        used.add(path)
        return replacements[path]

    def visit(name, item):
        return arithmetic(item, replacements, ".".join(filter(None, (path, name))), used)

    def children(name, nodes):
        return [visit(f"{name}.{i}", child) for i, child in enumerate(nodes)]

    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        result = node.value
    elif isinstance(node, ast.BinOp):
        result = [BINARY[type(node.op)], visit("left", node.left), visit("right", node.right)]
    elif isinstance(node, ast.Compare) and len(node.ops) == 1:
        result = [COMPARE[type(node.ops[0])], visit("left", node.left), visit("comparators.0", node.comparators[0])]
    elif isinstance(node, ast.Tuple):
        result = ["interval", *children("elts", node.elts)]
    elif isinstance(node, ast.Call) and not node.keywords:
        func = ast.unparse(node.func)
        names = {"min": "min", "max": "max", "np.minimum": "min", "np.maximum": "max", "range": "range"}
        require(func in names, f"Unsupported call at line {node.lineno}")
        result = [names[func], *children("args", node.args)]
    else:
        raise ValueError(f"Unbound {type(node).__name__} at {node.lineno}:{node.col_offset}")
    if not path:
        require(used == set(replacements), f"Unconsumed bindings at line {node.lineno}: {set(replacements) - used}")
    return result


OPERATORS = {"add": operator.add, "sub": operator.sub, "mul": operator.mul, "div": operator.truediv,
             "lt": operator.lt, "le": operator.le, "gt": operator.gt, "ge": operator.ge, "eq": operator.eq,
             "min": min, "max": max, "range": range, "interval": lambda low, high: (low, high)}


def evaluate(program, x, n):
    if program == "x":
        return x
    if program == "n":
        return n
    if type(program) in (int, float):
        return program
    require(isinstance(program, list) and program and program[0] in OPERATORS, "Unsupported scalar program")
    return OPERATORS[program[0]](*(evaluate(v, x, n) for v in program[1:]))


def trial_values(program, test, value):
    answers = []
    for x, expected in zip(test["inputs"], test["expected"], strict=True):
        result = evaluate(program, x, value)
        if test["mode"] == "index_in_range":
            result = x in result
        if test["mode"] == "closed_interval":
            result = result[0] <= x <= result[1]
        same = ((type(result) is bool and result is expected) if type(expected) is bool
                else type(result) in (int, float) and math.isclose(result, expected, rel_tol=1e-12, abs_tol=1e-10))
        require(same, f"Control mismatch at line {test['line']} for x={x}: {result} versus {expected}")
        answers.append(result)
    return answers


def original_slices(archive, profile, rule):
    kernel = profile["kernel_member"]
    files = {}
    witnesses = set(tuple(w) for w in rule["witnesses"])
    line, col, expected, *kind = rule["declaration"]
    witnesses.add((rule["declaration_member"], line, line))
    for test in rule["controls"]:
        witnesses.add((test["member"], test["line"], test["line"]))
    for member, _, _ in witnesses:
        path = source_key(kernel, member)
        if path in files:
            continue
        require(archive.namelist().count(path) == 1, "Ambiguous source member")
        raw = archive.read(path)
        if path == kernel:
            require(sha(raw) == profile["kernel_sha256"], "Historical kernel digest mismatch")
        files[path] = (raw, ast.parse(raw), raw.splitlines(keepends=True))
    decl = files[source_key(kernel, rule["declaration_member"])][1]
    literal = expression(decl, line, col, kind[0] if kind else "Constant")
    value = evaluate(arithmetic(literal, {}), None, None)
    require(value == expected, f"Source quantity differs for {profile['domain_id']}")
    observations = []
    domain_number = int(profile["domain_id"][1:])
    meanings = rule.get("meanings", CONTROL_MEANINGS[domain_number])
    for test, meaning in zip(rule["controls"], meanings, strict=True):
        src = source_key(kernel, test["member"])
        selected = expression(files[src][1], test["line"], test["column"], test["kind"])
        program = arithmetic(selected, test["bindings"])
        observations.append({"member": src, "line": test["line"], "column": test["column"],
                             "mode": test["mode"], "interpretation":meaning,
                             "input": test["inputs"], "observed": trial_values(program,test,value),
                             "scalar_program": program, "native_expression_sha256": sha(ast.dump(selected).encode())})
    hashes = []
    for member, begin, end in sorted(witnesses, key=lambda w: (source_key(kernel,w[0]), w[1], w[2])):
        p = source_key(kernel, member)
        lines = files[p][2]
        require(1 <= begin <= end <= len(lines), "Witness lines unavailable")
        hashes.append({"member":p, "first_line":begin, "last_line":end,
                       "exact_line_bytes_sha256":sha(b"".join(lines[begin-1:end]))})
    return {"domain_id":profile["domain_id"], "domain":profile["domain"], "quantity":rule["quantity"], "value":value,
            "unit":rule["unit"], "classification":rule["category"], "applicability":rule["scope"],
            "frozen_scope":"Specific source definition under its stated configuration and domain",
            "externally_validated_same_limit":"UNKNOWN", "competitive_materiality":"UNKNOWN",
            "outstanding_field_evidence":FIELD_REQUIREMENTS[int(profile["domain_id"][1:])],
            "source_archive_member":profile["archive_member"],"source_archive_sha256":profile["archive_sha256"],
            "registered_kernel_sha256":profile["kernel_sha256"], "witnesses":hashes,
            "source_member_sha256":{p:sha(f[0]) for p,f in sorted(files.items())},
            "declaration":{"member":source_key(kernel,rule["declaration_member"]),"line":line,"column":col},
            "controls":observations}


def field_links():
    published = json.loads(gzip.decompress(FIELD.read_bytes()))
    return {"D05":{"field_site":"Lake Mead at Hoover Dam","calendar_year":2022,
                   "actual_decision":published["D05"]["annual_decision"],"native_rule_match":"UNKNOWN",
                   "reason":"The native Nile model works in storage volume. The Bureau uses a dated elevation forecast. Matching site, datum and bathymetry remain unresolved."},
            "D24":{"field_site":"DC0021199 outfall 002","calendar_year":2022,
                   "protected_limit_mg_L":sorted({float(r["applicable_upper_mg_L"]) for r in published["D24"]["monthly"]}),
                   "verified_months":published["D24"]["resolved_TSS"],"native_rule_match":"UNKNOWN",
                   "reason":"The 6.1 mg/L monthly average of daily composites and 15 mg/L native hourly simulated goal have different sites, sample bases and time windows."}}


def scoring_control(z, profile):
    rule = {"declaration":(179,50,.025), "declaration_member":None, "witnesses":[(None,177,179)],
            "quantity":"Backlog contribution to semiconductor design score","unit":"score units per 100,000 backlog wafers",
            "category":"scoring_weight","scope":"Source objective term increases continuously with backlog. It has no rejection predicate.",
            "meanings":["Backlog wafers → contribution to the design score"],
            "controls":[gate(179,50,"BinOp",{"left.right":"x"},[0,100000,200000],[0,.025,.05])]}
    return original_slices(z,profile,rule)


def original_replay(path, inv):
    with path.open("rb") as f:
        require(hashlib.file_digest(f, "sha256").hexdigest() == BUNDLE_SHA, "Wrong owner bundle digest")
    rows = []
    with zipfile.ZipFile(path) as bundle:
        for idx, profile in enumerate(inv["domains"],1):
            require(profile["domain_id"] == f"D{idx:02}", "Source inventory order differs")
            member = profile["archive_member"]
            require(bundle.namelist().count(member) == 1, "Ambiguous registered domain archive")
            inner = bundle.read(member)
            require(sha(inner) == profile["archive_sha256"], "Registered archive changed")
            with zipfile.ZipFile(io.BytesIO(inner)) as z:
                rows.append(original_slices(z,profile,R[idx]))
                if idx == 16:
                    contrast = scoring_control(z,profile)
    return {"scope":"One source-bound limit or resource basis per system. Conformance depends on the stated configuration.",
            "owner_bundle_sha256":BUNDLE_SHA,"domains":rows,"signed_field_rules":field_links(),
            "classification_control":contrast,"source_count":len(rows),
            "counts_by_class":dict(Counter(r["classification"] for r in rows)),
            "native_control_inputs":sum(len(t["input"]) for row in rows for t in row["controls"])}


def public_replay(data, inv):
    require(data["owner_bundle_sha256"] == inv["bundle_sha256"] == BUNDLE_SHA, "Bundle reference mismatch")
    require([r["domain_id"] for r in data["domains"]] == [f"D{i:02}" for i in range(1,31)], "Coverage gap")
    require(data["signed_field_rules"] == field_links(), "Public field anchors changed")
    require(data["classification_control"]["classification"] == "scoring_weight", "Missing scoring-weight control")
    for i,(row,profile) in enumerate(zip(data["domains"],inv["domains"], strict=True), 1):
        spec = R[i]
        require(row["value"] == spec["declaration"][2] and row["unit"] == spec["unit"]
                and row["classification"] == spec["category"] and row["applicability"] == spec["scope"]
                and row["outstanding_field_evidence"] == FIELD_REQUIREMENTS[i], "Quantity, scope or category changed")
        require(row["source_archive_sha256"] == profile["archive_sha256"]
                and row["registered_kernel_sha256"] == profile["kernel_sha256"], "Historical reference changed")
        require(row["externally_validated_same_limit"] == row["competitive_materiality"] == "UNKNOWN",
                "Unsupported external validation")
        for witness in row["witnesses"]:
            require(witness["member"] in row["source_member_sha256"] and len(witness["exact_line_bytes_sha256"])==64,
                    "Incomplete original source witness")
        root = row["controls"][0]["scalar_program"][0]
        if spec["category"] in ("hard_gate","qualification_threshold"):
            require(root in ("le","lt","ge","gt","interval"), "A decision needs a comparison or variable bound")
        if spec["category"] == "hard_clamp":
            require(root in ("min","max"), "Missing clamp")
        if spec["category"] == "finite_pool":
            require(root in ("range","le"), "Resource indices have no identified finite bound")
        for record,test,meaning in zip(row["controls"], spec["controls"], CONTROL_MEANINGS[i], strict=True):
            require(record["input"] == test["inputs"] and record["interpretation"] == meaning, "Control inputs changed")
            require(record["observed"] == trial_values(record["scalar_program"],test,row["value"]),
                    "Scalar program replay differs")
    decoy = data["classification_control"]
    score = decoy["controls"][0]
    require([evaluate(score["scalar_program"], x, decoy["value"]) for x in score["input"]]
            == [0,.025,.05], "Score-only classification control failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path,help="explicit original owner ZIP to verify by digest and analyze")
    parser.add_argument("--write",action="store_true",help="recreate the receipt from the authenticated source archive")
    args = parser.parse_args()
    inv = load_data(INVENTORY)
    if args.write:
        require(args.archive is not None, "--write requires --archive")
    if args.archive:
        recovered = original_replay(args.archive,inv)
        if args.write:
            RESULTS.write_bytes((json.dumps(recovered,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode())
    data=load_data(RESULTS)
    if args.archive:
        require(canonical(recovered) == canonical(data), "Native receipt differs from original-source replay")
    public_replay(data,inv)
    digest=sha(canonical(data))
    if not args.write:
        require(digest == EXPECTED_RECEIPT_DIGEST, "Stored receipt digest differs")
    print(f"{data['source_count']} domains, {data['native_control_inputs']} original expression controls plus "
          f"3 score controls; {'original archive and public' if args.archive else 'public'} replay; digest {digest}")


if __name__ == "__main__":
    main()
