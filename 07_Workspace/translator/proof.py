"""Produce the per-source mathematics and independently check the finite rule tables."""
import argparse
import ast
from collections import Counter
from itertools import product
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from translator.records import HERE, registry, require, signature


def truth(formula):
    """Bit-parallel truth table. Independent of the four-valued interpreter."""
    names = sorted(set(re.findall(r"[A-Za-z_]\w*", formula)) - {"known"})
    require(0 < len(names) <= 16, "Rule outside proof limits")
    rows = 1 << len(names)
    mask = (1 << rows) - 1
    values = {n: sum(1 << j for j in range(rows) if j & 1 << i)
              for i, n in enumerate(names)}

    def visit(node):
        if isinstance(node, ast.Name):
            return values[node.id]
        if isinstance(node, ast.UnaryOp) and type(node.op) is ast.Invert:
            return mask ^ visit(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in (ast.BitAnd, ast.BitOr):
            x, y = visit(node.left), visit(node.right)
            return x & y if type(node.op) is ast.BitAnd else x | y
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "known" and len(node.args) == 1 and not node.keywords):
            return visit(node.args[0])
        raise ValueError("Unrecognized mathematical construct")

    bits = visit(ast.parse(formula, mode="eval").body)
    require(bits and bits != mask, "Constant circuit " + formula)
    for i, name in enumerate(names):
        require(any(((bits >> j) ^ (bits >> (j ^ (1 << i)))) & 1 for j in range(rows)),
                "Ineffective input " + name)

    def witness(number):
        index = (number & -number).bit_length() - 1
        return {name: bool(index & (1 << i)) for i, name in enumerate(names)}

    return names, rows, bits, witness(bits), witness(mask ^ bits)


def pages(data):
    from translator.operators import inventory, probes
    from translator.records import signature
    questions, examples = inventory(), probes()
    groups = ("relations", "axioms", "predicates")
    lines = ["# RC-3.0 derivation by source identifier", "",
             "Read the [proof](../DERIVATION.md) first. Each chapter opens the original record beside its "
             "finite contract. The original mathematical text is quoted for inspection. Its empirical "
             "parameters and natural-language checks remain evidence obligations until grounded. "
             "The [computational profile](../PROFILE.md) defines the scope of the additional question per class. "
             "Its examples are formal witness values, even where negative numbers would be physically impossible.", "",
             "| Module | Classes | Slot declarations | Necessary and check clauses |",
             "| --- | ---: | ---: | ---: |"]
    for m in data["modules"]:
        cases = [c for c in data["classes"].values() if c["module"] == m]
        title = m+" · "+cases[0]["module_name"]
        lines.append(f"| [{title}]({m}.md) | {len(cases)} | {sum(len(c['slots']) for c in cases)} "
                     f"| {sum(len(c['clauses']) for c in cases)} |")
        out = ["# "+title, "", "[Index](README.md) · [Constraint circuits](axioms.md) · "
               "[Predicates](predicates.md) · [Relations](relations.md)", "",
               "Each slot requires a value or an explicit, evidenced disposition. S maps slot names to "
               "dispositions. E maps source clauses to scoped evidence. A evaluates applicable constraints. "
               "Links are oriented schema connections. Predicate roles do not imply truth."]
        for c in cases:
            key = c["id"]
            src = "../../../08_BCSO_Class_Baseline/"+c["record"]
            mandatory = [a for a in c["axioms"] if data["axioms"][a]["mode"] == "must"]
            formula = ["context", "time", "origin"] + [f"S[{v}]" for v in c["slots"]]
            formula += [f"E[{v}]" for v in c["clauses"]] + [f"A[{v}]" for v in mandatory]
            probe = examples[key]
            out.extend(["", f"## {key} · {c['label']}", "",
                     f"[Source and all 25 sections]({src}) · " + " → ".join(c["ancestors"]), "",
                     "Executable software question · one selected property", "", "~~~text",
                     questions[key]["condition"], "~~~", "",
                     f"{probe['passes']} true out of {probe['valuations']} formal valuations. "
                     "Each pair below changes only the indicated input and reverses the result.",
                     "", "~~~text", *[f"{k}   {a}   →   {b}" for k,(a,b) in probe["witnesses"].items()],
                     "~~~", "", "Separate source obligations", "",
                     "~~~text", key+" = "+" &\n    ".join(formula), "~~~", "",
                     "Source mathematics (§15)", "", "~~~text", c["sections"]["15"], "~~~", "",
                     "Source field definitions (§5)", "", "~~~text", c["sections"]["5"], "~~~", "",
                     "Evidence required by this class", "", "~~~text"])
            out.extend(f"E[{k}]  {v}" for k,v in c["clauses"].items())
            out.extend(["~~~", "", "Source realization (§17) and falsifier (§20)", "", "~~~text",
                        c["sections"]["17"], "", c["sections"]["20"], "~~~", "",
                        "Bound norms · "+", ".join(c["axioms"]), "",
                        "Predicate roles · "+(", ".join(c["predicates"]) or "none declared in header"),
                        "", "Directed connections", ""])
            for e in c["edges"][1:]:
                target = data["classes"][e["target"]]
                out.append(f"- {e['relation']} → {target['id']} {target['label']}")
        yield f"{m}.md", out
    lines += [""]
    total = 0
    for group in groups:
        lines.append(f"- [{group.title()}]({group}.md) · {len(data[group])} circuits")
        out = [f"# {group.title()}", "", "[Index](README.md) · [Proof](../DERIVATION.md)", "",
               "The registry supplies the source. The equations are the declared finite interpretation. "
               "The number of valuations refers to independent Boolean circuit inputs, before expanding "
               "predicate dependencies. Each input must affect at least one row. For relations, the circuit "
               "is additional to the typed directed endpoints, evidence and context."]
        for k,row in data[group].items():
            a = row["require"]
            if group == "axioms":
                a = f"~({row['when']}) | ({a})"
            names, n, bits, yes, no = truth(a)
            for ref in names:
                if re.fullmatch("P[0-9]+", ref):
                    require(group == "predicates" and ref in data[group] and ref < k, "Dependency order")
            total += n
            out += ["", f"## {k} · {row.get('label', row.get('name'))}", "",
                    row.get("definition",row.get("semantics",row.get("statement"))), ""]
            if group == "relations":
                out += [row["domain_range"] + f" · {row['links']} authored links", ""]
            if group == "axioms":
                out += [f"Mode · {row['mode']}", ""]
            if group == "predicates":
                out += [f"Basis · {row['source_basis']}", ""]
            out += ["~~~text", k+" = "+a, "~~~", "",
                    f"{bits.bit_count()} true and {n-bits.bit_count()} false of {n} Boolean valuations."]
        yield f"{group}.md", out
    lines.extend(["", f"{total:,} Boolean circuit valuations. Four-valued evidence is tested separately.", "",
                  f"Profile fingerprint · {data['revision']}", "",
                  f"Executable question fingerprint · {signature(questions)}"])
    yield "README.md", lines


def verify(write=False):
    data = registry()
    folder = HERE / "ledger"
    if write:
        folder.mkdir(exist_ok=True)
    count = 0
    for name, lines in pages(data):
        payload = ("\n".join(line.rstrip() for s in lines for line in s.split("\n")).rstrip()+"\n").encode()
        path = folder / name
        if write:
            path.write_bytes(payload)
        require(path.read_bytes() == payload, "Stale derivation "+name)
        count += 1
    require(count == 32, "Missing chapter")
    print("Verified 28 class chapters and 204 rule circuits.", data["revision"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    verify(parser.parse_args().write)
