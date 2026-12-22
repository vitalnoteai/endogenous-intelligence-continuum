"""Runs beside EIC in a process of its own. It is copied out alone, knows one problem and one arm, and judges nothing.

    python child.py job.json out.json

It imports nothing of the evaluator, so EIC in the same process finds no verdict, no truth and no other problem here.
"""
import importlib
import json
import sys
import traceback


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        job = json.load(f)
    sys.path[:0] = job["paths"]
    links(job.get("bcso", "as it is"))
    module, name = job["maker"].split(":")
    eic = getattr(importlib.import_module(module), name)(**job["constructor"])
    try:
        eic.ask(job["id"], job["asked"])
        got = eic.pursue(job["id"], **job["pursue"])
        out = handed(eic, job["id"], got)
    except Exception as e:
        out = dict(crashed=f"{type(e).__name__}: {e}", trace=traceback.format_exc()[-1500:])
    text = json.dumps(out)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write(text)


def links(how):
    """Give EIC another BCSO than its own, before any of it has read one: with no links, or with every link's ends dealt out again."""
    if how == "as it is":
        return
    if isinstance(how, dict) and "scrambled" not in how:         # each use of BCSO by itself: {"search": "off", "checks": {"by": "all"}}
        importlib.import_module("eic.foundation.uses").switch(**how)
        return
    ontology = importlib.import_module("eic.ontology")
    whole = ontology.load()
    other = ontology.Ontology(whole.labels, ()) if how == "off" else whole.scrambled(how["scrambled"])
    ontology.load = lambda *_, **__: other


def handed(eic, id, got):
    """What EIC hands in, as plain data."""
    design = got.get("design") or eic.record.open(id).value("design") or {}
    question = got.get("question")
    question = question if isinstance(question, dict) else dict(says=str(question or ""))
    return dict(met=bool(got.get("met")), why=str(got.get("why", "")), effort=got.get("effort"), proven=bool(question.get("proven")),
                claim={k: question.get(k, []) for k in ("limits", "purposes")}, system=design.get("system") if got.get("met") else None,
                given_up=design.get("given_up") or [], methods=design.get("kept") or [])


if __name__ == "__main__":
    main()
