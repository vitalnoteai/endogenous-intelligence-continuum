"""The checks published with IFEval, run as they are from the package lm-eval 0.4.13, without loading the rest of it."""
import importlib
import importlib.util
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace


def checks():
    if "lm_eval" not in sys.modules:
        home = Path(importlib.util.find_spec("lm_eval").submodule_search_locations[0])
        for name in ("lm_eval", "lm_eval.tasks", "lm_eval.tasks.ifeval"):      # empty shells, so that nothing else of the package starts
            shell = sys.modules[name] = ModuleType(name)
            shell.__path__ = [str(home.joinpath(*name.split(".")[1:]))]
    return importlib.import_module("lm_eval.tasks.ifeval.utils")


def followed(key, answer):
    """Does an answer follow every instruction, by the strict reading?"""
    wish = SimpleNamespace(instruction_id_list=key["instruction_id_list"], kwargs=key["kwargs"], prompt=key["prompt"])
    return bool(checks().test_instruction_following_strict(wish, answer).follow_all_instructions)


def missed(key, answer):
    """The wishes an answer does not fulfil, by name, as a person might say them."""
    wish = SimpleNamespace(instruction_id_list=key["instruction_id_list"], kwargs=key["kwargs"], prompt=key["prompt"])
    met = checks().test_instruction_following_strict(wish, answer or "").follow_instruction_list
    return [name.split(":")[1].replace("_", " ") for name, ok in zip(key["instruction_id_list"], met) if not ok]
