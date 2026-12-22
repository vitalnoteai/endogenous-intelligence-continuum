"""A finished design as steps a person can follow, read off the design itself. Nothing is added and nothing is judged here."""
import re

ENTRY = re.compile(r"(not\s+)?(\w+)\[([\w,\s]*)\](\s*(?:==|!=|<=|>=|<|>)\s*)?")
SIGNS = {"==": "is", "!=": "is not", "<=": "is at most", ">=": "is at least", "<": "is less than", ">": "is more than"}
START = dict(all="yes for every one", first="the first one", empty="empty")


def words(name):
    return str(name).replace("_", " ").strip()


class Steps:
    def __init__(self, design):
        self.design = design
        self.stores = {s["name"]: s for s in design["stores"]}
        self.made = [s for s in design["stores"] if s["name"] in design.get("made", ())]
        self.new = [m["name"] for m in design["moves"] if m["name"] in design.get("made", ())]
        self.called = {s["name"]: f"note {i}" for i, s in enumerate(self.made, 1)}

    def member(self, param, params):
        """How one member is called: by its kind, and by its own name as well where two of a kind take part."""
        kind = params.get(param)
        same = [p for p in params if params[p] == kind]
        return param if kind is None else words(kind) if len(same) == 1 or self.only(kind) else f"{words(kind)} {same.index(param) + 1}"

    def only(self, kind):
        return self.design["kinds"].get(kind) == 1 and kind in self.design.get("exact", ())

    def entry(self, name, at, params):
        who = [self.member(p.strip(), params) for p in at.split(",") if p.strip()]
        if name in self.called:
            return f"{self.called[name]}{' of ' if who else ''}{' for '.join(who)}"
        return " ".join([who[0], words(name), *who[1:]]) if who else words(name)

    def condition(self, text, params):
        """A condition in words. What this does not know how to say stays as it is written in the design."""
        def one(m):
            says = f"“{self.entry(m[2], m[3], params)}”"
            if m[4]:
                return f"{says} {SIGNS[m[4].strip()]} "
            return f"{says} is {'no' if m[1] else 'yes'}" if self.stores.get(m[2], {}).get("value") == "bool" else says
        out = ENTRY.sub(one, text)
        return re.sub(r"\bNone\b", "nobody", " ".join(out.split()))

    def change(self, entry, value, params):
        name, at = re.fullmatch(r"(\w+)\[([\w,\s]*)\]", entry).groups()
        new = {"True": "yes", "False": "no", "None": "nobody"}.get(str(value)) or (self.member(value, params) if value in params else self.condition(str(value), params))
        return f"“{self.entry(name, at, params)}” becomes {new}"

    def notes(self):
        """What has to be written down that was not there before, and who keeps it."""
        for s in self.made:
            kinds, held = [words(k) for k in s["index"]], s["held"]
            alone = [self.only(k) for k in s["index"]]
            keeper = "agreed beforehand and never changed" if held == "fixed" else "kept where nobody has to look" if held == "nobody" else f"kept with {'the' if alone[held] else 'each'} {kinds[held]}"
            about = [k for i, k in enumerate(kinds) if i != held and not alone[i]]
            what = "yes or no" if s["value"] == "bool" else f"a number, {s['value']}" if ".." in str(s["value"]) else f"which {words(s['value'])}"
            start = str(s.get("start", "empty"))
            if start.startswith("at:"):
                begins = "yes" if alone[int(start[3:])] else f"yes for the first {kinds[int(start[3:])]} and no for the rest"
            else:
                begins = START.get(start, start) if s["value"] != "bool" or start == "all" else "no"
            yield f"{self.called[s['name']]}: {what}, {keeper}{', one for each ' + ' and '.join(about) if about else ''}. At the start: {begins}."

    def moves(self):
        for m in self.design["moves"]:
            params = m["params"]
            who = [self.member(p, params) for p in m["by"]]
            others = [x for x in (self.member(p, params) for p in params if p not in m["by"]) if x not in who]
            twice = [words(k) for k in dict.fromkeys(params.values()) if not self.only(k) and sum(params[p] == k for p in m["by"]) < 2 <= list(params.values()).count(k)]
            new = m["name"] in self.new
            yield dict(name=f"new step {self.new.index(m['name']) + 1}" if new else words(m["name"]), new=new, who=who, may_be_one=twice, about=others, only_if=[self.condition(n, params) for n in m.get("needs", ())],
                       then=[self.change(k, v, params) for k, v in m.get("sets", {}).items()])


    def says(self, text):
        """One of EIC's own conditions, with the names used here."""
        for name, new in [*self.called.items(), *((n, f"new step {i}") for i, n in enumerate(self.new, 1))]:
            text = re.sub(rf"\b{re.escape(name)}\b", new, text)
        text = re.sub(r"\breads (True|False)\b", lambda m: "reads " + ("yes" if m[1] == "True" else "no"), text).replace("_", " ")
        return "it never happens that " + text.removesuffix(" never happens") if text.endswith(" never happens") else text


def steps(design, only_if=()):
    """dict(notes, moves, only_if): what to write down, for every action who must be there, when it may be done and what
    changes, and what the whole relies on."""
    s = Steps(design)
    return dict(notes=list(s.notes()), moves=list(s.moves()), only_if=[s.says(x) for x in only_if])


def told(design):
    """The same as lines of text."""
    s, out = steps(design), ["How it is done:"]
    out += [f"- Write down {n}" for n in s["notes"]]
    for m in s["moves"]:
        out += [f"- {m['name']}: " + (" and ".join(m["who"]) + (" together" if len(m["who"]) > 1 else "") if m["who"] else "happens by itself") + (f", about {' and '.join(m['about'])}" if m["about"] else "")]
        out += [f"    the {k}s with a number may be one and the same" for k in m["may_be_one"]]
        out += ["    only if " + x for x in m["only_if"]] + ["    then " + x for x in m["then"]]
    return out
