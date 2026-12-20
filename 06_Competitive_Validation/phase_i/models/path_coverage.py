"""Count source-line sites and entered functions in the registered primary kernel."""
import contextlib
import dis
import os
import sys
from types import CodeType


def sites(code):
    return {i.positions.lineno for i in dis.get_instructions(code)
            if i.opname not in {"RESUME", "CACHE", "RETURN_GENERATOR"} and i.positions.lineno}


def descendants(code):
    for item in code.co_consts:
        if isinstance(item, CodeType):
            yield item
            yield from descendants(item)


@contextlib.contextmanager
def measure(path):
    module = compile(path.read_bytes(), str(path), "exec", dont_inherit=True)
    inventory = {}
    for code in descendants(module):
        key = code.co_qualname, code.co_firstlineno
        inventory.setdefault(key, set()).update(sites(code))
    active, hits = set(), set()
    target = os.path.normcase(str(path.resolve()))
    monitor = sys.monitoring
    tool = next(i for i in range(6) if monitor.get_tool(i) is None)
    monitor.use_tool_id(tool, "phase_i_path_coverage")

    def first_entry(code, offset):
        if os.path.normcase(code.co_filename) == target:
            key = code.co_qualname, code.co_firstlineno
            if key in inventory:
                active.add(key)
                monitor.set_local_events(tool, code, monitor.events.LINE)
        return monitor.DISABLE

    def first_line(code, line):
        key = code.co_qualname, code.co_firstlineno
        if line in inventory.get(key, ()):
            hits.add((*key, line))
        return monitor.DISABLE

    result = {}
    monitor.register_callback(tool, monitor.events.PY_START, first_entry)
    monitor.register_callback(tool, monitor.events.LINE, first_line)
    monitor.set_events(tool, monitor.events.PY_START)
    try:
        yield result
    finally:
        monitor.set_events(tool, 0)
        monitor.free_tool_id(tool)
        result.update(primary_code_objects=len(inventory), entered_code_objects=len(active),
                      primary_line_sites=sum(map(len, inventory.values())), observed_line_sites=len(hits))
