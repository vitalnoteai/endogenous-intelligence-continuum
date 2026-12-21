"""Read an English brief as a set of independently sourced obligations."""
import re
from .materials import ensure, cell

NUMERALS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
QTY = r"(?:\d+|" + "|".join(NUMERALS) + r")"
CHOICE = (r"choos\w*|select\w*|pick\w*|retain\w*|keep|take|deliver\w*|return\w*|provid\w*|list|use|"
          r"need\w*|requir\w*|want\w*|contain\w*|includ\w*|find|build|assemble|produce|creat\w*|recommend\w*")
AGG = r"\b(?:overall|sum|total\w*|combined|aggregate|budget|altogether|collective\w*|cumulative)\b"
NEIGHBOR = (r"consecutive|successive|adjacent|neighbors?|neighbours?|neighboring|neighbouring|"
            r"next to|side by side|in a row|back.to.back|adjacency")
LINK = r"arrow\w*|link\w*|diagram\w*|edges?|arcs?|connect\w*|graph|dot|adjacency"
MINIMUM = r"minimi[sz]\w*|least|lowest|smallest|fewest|shortest|minimum|reduce|lower|cheapest"
MAXIMUM = r"maximi[sz]\w*|most|highest|largest|greatest|biggest|maximum|increase|higher"
COMPARISONS = [
    ("ne", r"is not|isn't|not equal to|differs from|!=|<>"),
    ("le", r"at or below|no (?:more|greater|higher|larger) than|at most|not (?:more|greater|higher) than|"
           r"(?:not|never|cannot|can't|may not|mustn't) (?:exceed|surpass|go (?:above|over)|be (?:above|over))|"
           r"(?:capped|limited) at|up to|within|(?:cap|limit|ceiling|budget|maximum)(?: of| is| to| at)?|<="),
    ("ge", r"at or above|no (?:less|fewer|lower|smaller) than|at least|not (?:less|fewer) than|"
           r"(?:not|never|cannot) (?:fall|go|drop) below|(?:minimum|floor)(?: of| is| at)?|>="),
    ("lt", r"less than|fewer than|lower than|smaller than|below|under|<"),
    ("gt", r"greater than|more than|higher than|above|over|exceed\w*|>"),
    ("eq", r"exactly|equal(?:s| to)?|must be|shall be|is|are|be|==|="),
]


def quantity(token):
    return int(token) if token.isdecimal() else NUMERALS.index(token)


def words(text, names):
    result = []
    for match in re.finditer(r"\b[a-z][a-z0-9_]*\b", text):
        term = match.group()
        if term not in names and not isinstance(names, dict):
            term = term[:-3]+"y" if term.endswith("ies") else term.removesuffix("s")
        if term in names:
            result.append((match.start(), term))
    return result


def find_tests(text, fields):
    """Attach comparisons to nearby measurements, matching longer relations first."""
    mentions = words(text, fields)
    if not mentions:
        return
    taken = []
    for op, phrase in COMPARISONS:
        for match in re.finditer(r"(?<!\w)(?:"+phrase+r")(?![a-z])\s*:?\s*(-?\d+|[a-z]\w*)\b", text):
            if any(match.start() < b and match.end() > a for a,b in taken):
                continue
            value = match[1]
            if value in ("at","not","no","a","an","the","below","above","different","under","over","exactly",
                         "limited","most","least","used","less","greater","only","allowed","missing","required",
                         "than","to","on","of","from","is","higher","lower","new","now","capped","distinct",
                         "unique","included","selected","between","in","before","after","first","last","for"):
                continue
            before = [(p,h) for p,h in mentions if p < match.start()]
            after = [(p,h) for p,h in mentions if p >= match.end()]
            if not before and not after:
                continue
            pos, field = before[-1] if before else after[0]
            if abs(pos-match.start()) > 85:
                continue
            local = text[max(0, min(pos, match.start())-32):max(pos+len(field),match.end())]
            if not before and not re.search(AGG, local) and op == "eq":
                continue
            taken.append(match.span())
            target = quantity(value) if value in NUMERALS else cell(value)
            comparison = op
            if op == "eq":
                if re.search(r"\b(?:upper limit|cap|ceiling|maximum|budget)\b",local) or re.match(
                        r"\s+or (?:less|below|fewer|lower)",text[match.end():]):
                    comparison = "le"
                if re.search(r"\b(?:lower limit|floor|minimum)\b",local) or re.match(
                        r"\s+or (?:more|above|higher)",text[match.end():]):
                    comparison = "ge"
            yield field, comparison, target, bool(re.search(AGG, local))


def preferences(text, fields):
    for m in re.finditer(r"\b("+MINIMUM+"|"+MAXIMUM+r")\b", text):
        prior = text[:m.start()]
        if re.search(r"\b(?:at|no|not|upper|new|per|the new)\s*$", prior) or re.match(
                r"\s+(?:than|bound|limit|of \d+)", text[m.end():]):
            continue
        if m[0] in ("lower","higher") and not re.search(r"prefer|tie|break", prior):
            continue
        if re.search(r"(?:maximi[sz]\w*|minimi[sz]\w*)\s+(?:the\s+)?$", prior):
            continue
        part = re.split(r"[,;]|\bthen\b|\band (?:prefer|break|next|use|on|choose|select|keep|return|deliver|write)\b",
                        text[m.start():], maxsplit=1)[0]
        candidates = words(part, fields) or words(prior.split(",")[-1], fields)[-1:]
        if candidates:
            field = candidates[0][1]
        elif re.search(r"\b(?:steps?|rows?|entries|nodes?|hops?|items?|length|path|route)\b", part):
            field = ""
        else:
            continue
        if re.search(r"group|partition", part):
            kind = "peak"
        elif re.search(r"\b(?:change\w*|jumps?|differences?|variation|gap\w*|distance|transition\w*)\b", part):
            kind = "delta"
        else:
            kind = "sum" if field else "count"
        yield [kind, field, 1 if re.fullmatch(MINIMUM, m[0]) else -1]


def clauses(text):
    text = text.lower().replace("’", "'").replace(chr(96), "").replace("≤","<=").replace("≥",">=")
    text = re.sub(r'[*"“”]', "", text)
    text = re.sub(r"\b[a-z0-9_][\w.-]*\.(?:csv|dot|spec|txt|md)\b", " ", text)
    new = (CHOICE + r"|assign|order|sort|exclude|ignore|start|end|finish|require|omit|include|arrange|"
           r"do not|avoid|maximi[sz]\w*|minimi[sz]\w*|then|ensure|no two|the total")
    for clause in re.split(r"(?:,\s*(?:and\s+)?|\s+(?:and|but)\s+)(?=(?:please\s+)?(?:"+new+r")\b)", text):
        if clause.strip(" ,"):
            yield clause.strip(" ,")


def explanatory(text):
    """Identify a role only after the sentence yielded no enforceable condition."""
    safety = (r"must|should|shall|always|never|cannot|can't|not|no|avoid|only|except|without|"
              r"excluded?|forbid\w*|mandatory|at most|at least|prefer\w*|limit to|reject\w*|"
              r"exactly|less than|more than|between|before|after|greater|fewer|higher|lower|"
              r"below|above|where|unless|if|until|instead of|restrict\w*|ensure|per|require[ds]?|"
              r"remove|omit|hide|deny|delete|discard|include|prohibit\w*|obligatory|exceed\w*|"
              r"equal\w*|different from|fail\w*|mandatory|critical|rank by|sort by|filter|"
              r"priority over|earlier than|later than|faster|slower|under|over|limit of|up to")
    if re.search(r"\b(?:"+safety+r")\b|[<>=]", text):
        return None
    if re.search(r"\b\d+\b", text):
        return None
    # A subject, a reporting predicate and its object describe an observation.
    # Use position and inflection, including previously unseen reporting verbs.
    phrase = r"(?:the|a|an|this|these|those|that|our|my|their|your|each|every)"
    token = r"[\w'-]+"
    subject = r"^"+phrase+r"\s+(?:"+token+r"\s+){1,5}?"
    plural = r"^"+phrase+r"\s+(?:"+token+r"\s+){0,3}[a-z]{3,}s\s+[a-z]{3,}\s+"+token
    if (re.search(subject+r"(?:[a-z]{3,}(?:s|ed)|[a-z]{3,}(?=\s+"+phrase+r"\b))\s+"+token, text)
            or re.search(plural, text)):
        return "statement"
    # Introductions often have the form 'verb + article + object + purpose'.
    # A deliverable still requires an independent actionable goal and projection.
    lead = re.sub(r"^(?:(?:please|now|kindly|also|then|so|again)\s+)*","",text.strip())
    if re.match(r"(?:[a-z]+\s+)?[a-z]+\s+"+phrase+r"\s+(?:"+token+r"\s+){1,5}(?:for|of|about|to)\s+",lead):
        return "introduction"
    # A note can identify the role of a row or a file, or announce a change. Neither
    # is a selection instruction. References are resolved against the actual files.
    role = re.search(r"\b(?:represents?|denotes?|describes?|corresponds? to|stands? for|refers? to|"
                     r"records?|captures?|contains?|provides?|means|shows?|lists?|indicates?|maps? to)\b",text)
    if role and role.start():
        return "description"
    explain = re.search(r"\b(?:is|are|was|were|has|have|had|needs?|wants?|asks?|would like|"
                        r"will|sent|received|makes?|uses?|supplies|replaces?|supersedes?|"
                        r"now|remains?|changed|revised|updated|corrected|appl(?:y|ies)|"
                        r"for our|for the|for this|for my)\b",text)
    request = re.match(r"^(?:re)?(?:"+CHOICE+r"|prepare|"
                       r"make|create|build|provide|return|give|issue|write|submit|design|compile|"
                       r"construct|generate|revise|refresh|update|recompute|redo|repeat|adjust|"
                       r"apply|use|read|consult|deliver|report|supply|complete|follow|run|plan|find|"
                       r"see|rework|send back|work out|work from|take account of)\b",lead)
    return "notice" if explain else "request" if request else None


class Brief:
    def __init__(self, fields, rows, edges, trace, files):
        self.fields = fields
        self.files = files
        self.labels = {h:{v.lower() for row in rows.values() if isinstance((v:=row.get(h)), str)}
                       for h in fields if h != "id"}
        self.ids = {k.lower(): k for k in rows}
        self.edges = edges
        self.trace = trace
        self.rules = {}
        self.authority = {}

    def emit(self, key, value):
        new = dict(key=key, value=value, source=self.name, text=self.raw)
        if key in self.rules:
            old = self.rules[key]
            if self.rank == self.authority[key]:
                ensure(value == old["value"], "Equally authoritative requirements disagree about " + key)
            self.trace["discarded"].append(dict(**new, superseded_by=old["source"]))
        else:
            self.rules[key] = new
            self.authority[key] = self.rank
        self.reads += 1

    def interpret(self, messages):
        self.trace["context"] = []
        for self.name, document, self.rank in messages:
            self.criteria = []
            self.reads = 0
            for part in re.split(r"[\n;!?]+|\.(?=\s|$)", document):
                self.raw = part.strip()
                if not self.raw or self.raw.startswith("#"):
                    continue
                before = self.reads
                self.output(self.raw.lower())
                for clause in clauses(self.raw):
                    self.clause(clause)
                if self.reads == before:
                    remaining = self.raw.lower()
                    for ref in re.findall(r"\b[a-zA-Z0-9_][\w.-]*\.(?:txt|md|dot|spec)\b", self.raw):
                        ensure(ref in self.files, "Missing attachment "+ref)
                        remaining = remaining.replace(ref.lower(),"attachment")
                    role = explanatory(remaining)
                    ensure(role, "Unresolved direction in "+self.name+" — "+self.raw[:128])
                    self.trace["context"].append(dict(source=self.name, text=self.raw, role=role))
            if self.criteria:
                self.raw = self.criteria[0][1]
                self.emit("objectives", [p for p,_ in self.criteria])
            if self.name == "@goal":
                ensure(self.reads, "The goal does not specify a project.")
        rules = {k:r["value"] for k,r in self.rules.items()}
        ensure("columns" in rules and "id" in rules["columns"], "Specify the output columns including id.")
        ensure(not self.edges or any(k in rules for k in ("path","precedence","apart","incompatible","separate")),
               "Explain the meaning of the diagram.")
        return rules

    def output(self, text):
        output = re.search(r"\b(?:columns?|fields?|headers?)\b", text)
        for match in re.finditer(r"\b([a-z0-9_][\w.-]{0,71}\.csv)\b", self.raw, re.I):
            context = self.raw[:match.start()].lower().strip()
            if match[0] in self.files:
                self.emit("read:"+match[0], True)
            elif not re.search(r"(?:using|read|from|in|consult|join|use|import|see|given|of)\s*$", context):
                self.emit("filename", match[0])
            else:
                ensure(False, "Missing data file "+match[0])
        if output:
            part = text[output.end():]
            if not re.search(r"\bid\b", part) and re.search(r"\bid\b", text[:output.start()]):
                part = text[:output.start()]
            part = re.split(r"\b(?:where|only if|so that|sorted|sort by|using|ordered|order by|"
                            r"with no|in (?:the )?source|from|for|then|if|while)\b", part)[0]
            fields = []
            for _, key in words(part, self.fields | {"group"}):
                if key not in fields:
                    fields.append(key)
            if "id" in fields:
                self.emit("columns", fields)

    def clause(self, text):
        def has(pattern):
            return re.search(r"\b(?:"+pattern+r")\b", text)
        names = [h for _,h in words(text, self.fields) if h != "id"]
        keys = words(text, self.ids)
        count = re.search(r"\b("+QTY+r")\b", text)
        action = has(CHOICE)
        grouping = has(r"groups?|partitions?|clusters?|buckets?")
        neighbor = has(NEIGHBOR)
        link = has(LINK)
        # Never treat a measured attribute or its literal value as a new action.
        action_text = text
        for field in sorted(set(names)):
            if field in self.labels:
                action_text = re.sub(r"\b"+field+r"\b(?=\s+(?:is|equals?|must|should|=|above|below|"
                                     r"at|in|of|\w+\s*$))", "attribute", action_text)
                for value in sorted(self.labels[field]):
                    action_text = re.sub(r"(?<=\s)"+re.escape(value)+r"\b","category",action_text)
        ordering = re.search(r"\b(?:arrange\w*|sequence\w*|order\w*|permutation|schedule|line up|put in order)\b",
                             action_text)
        sorting = has(r"sort\w*|ascending|descending|source order|input order|original order|file order|"
                      r"smallest to largest|largest to smallest|increasing|decreasing")
        learn = has(r"infer\w*|learn\w*|predict\w*|estimat\w*|reconstruct\w*|imput\w*|derive|deduce|fill\w*|calculate missing")
        if learn and names:
            target = next((name for name in names if re.search(
                r"(?:missing|unknown|blank|unobserved)\s+"+name+r"\b", text)), names[0])
            self.emit("learn", target)
        missing = has(r"missing|incomplete|blank\w*|unknown|unobserved|empty|unfilled|absent|unlabeled|gaps?")
        if missing:
            if has(r"ignore|drop|skip|exclude|omit|discard|remove|without"):
                for field in names:
                    self.emit("omit:"+field, True)
            elif has(r"only|just|return|deliver|report|list|provide|for|output|show|include"):
                self.emit("unknown", True)
        if sorting:
            if has(r"(?:source|input|original|file|table|existing|csv) (?:row )?order"):
                self.emit("sort", ["source", 1])
            elif names or has("id"):
                fields = [h for _,h in words(text, self.fields)]
                picked = re.search(r"\bby\s+(?:the\s+)?(\w+)", text)
                field = picked[1] if picked and picked[1] in self.fields else fields[-1]
                self.emit("sort", [field, -1 if has(r"descend\w*|decreasing|largest to smallest|highest first") else 1])
        elif ordering and not has(r"columns?|fields?|headers?|in order to"):
            self.emit("sequence", True)

        if link and has(r"earlier|later|preced\w*|prior|before|after|order\w*|ahead|first|forward|respect"):
            self.emit("precedence", True)
        if link and grouping and has(r"different|separate\w*|same|apart|split|share|together"):
            self.emit("separate", True)
        elif link and neighbor and has(r"forbid\w*|not|never|no|avoid|cannot|apart|ban\w*|mustn.t"):
            self.emit("apart", True)
        elif link and has(r"both|together|incompatible|at most one|coexist|exclude|conflict\w*|mutual\w*|"
                          r"cannot|never|forbid\w*|not allowed|no (?:two|pair)"):
            self.emit("incompatible", True)
        if neighbor and names and has(r"differ\w*|share|equal|repeat\w*|same|match\w*|distinct") and not has(
                "differences?|distance|change|gap"):
            self.emit("adjacent:"+names[-1], True)
        elif not neighbor and not grouping and names and has(
                r"unique|distinct|no two|at most one per|share|duplicate\w*|no repeat\w*|different"):
            self.emit("distinct:"+names[-1], True)
        if has(r"path|route|walk|chain|itinerary|trail") and (link or has("from|between|follow|along")):
            self.emit("path", True)
        for pos, ref in keys:
            prior = text[:pos]
            if re.search(r"\b(?:begin\w*|start\w*|first|from|origin)(?:\s+(?:with|at|is|on|be|id|node|row|the|must)){0,4}\s*$", prior):
                self.emit("first", self.ids[ref])
            elif re.search(r"\b(?:end\w*|finish\w*|last|to|destination)(?:\s+(?:with|at|is|on|be|id|node|row|the|must)){0,4}\s*$", prior):
                self.emit("last", self.ids[ref])
            elif re.search(r"\b(?:include|exclude|omit|keep|remove|retain|avoid|require|use|drop|discard|ban|must have)\b", prior):
                self.emit("take:"+self.ids[ref], not has(r"exclude|omit|avoid|remove|drop|do not|never|discard|ban|not include"))
        self.amounts(text, count, action, names, missing, ordering, sorting)
        if not sorting and not has(r"exactly one|at most|at least|no more|not exceed|(?:upper|lower) limit"):
            for objective in preferences(text, self.fields-{"id"}):
                if objective not in [p for p,_ in self.criteria]:
                    self.criteria.append((objective,self.raw))
                self.reads += 1
        if not (learn or missing or sorting or neighbor or has(r"columns?|fields?|headers?|unique|distinct|no two|"
                                                               r"per (?:group|category)|different groups?")):
            for name in names:
                m = re.search(r"\b"+name+r"\s+(\w+)\b", text)
                if m and m[1] in self.labels.get(name, ()):
                    self.emit("row:"+name+":eq", ["eq",m[1]])
            for field, op, value, total in find_tests(text, self.fields-{"id"}):
                low = "low" if op in ("ge","gt") else "high" if op in ("le","lt") else op
                self.emit(("total:" if total else "row:")+field+":"+low, [op, value])

    def amounts(self, text, count, action, names, missing, ordering, sorting):
        group = re.search(r"\b("+QTY+r")\s+(?:different |numbered |equal |distinct |balanced )?(?:groups|partitions|buckets|clusters)\b", text)
        if group:
            self.emit("groups", quantity(group[1]))
        per = re.search(r"\b("+QTY+r")\b(?: [a-z_]+){0,3}? (?:per|(?:from|in|of|for) (?:each|every)) (?:distinct |different )?([a-z]\w*)", text)
        if per and per[2] in self.fields | {"group"}:
            self.emit("per:"+per[2], quantity(per[1]))
        elif count and re.search(r"\b(?:each|every|per) (?:group|partition|cluster)\b", text) and not group:
            self.emit("per:group", quantity(count[1]))
        elif count and not (group or missing or sorting or re.search(AGG, text[:count.start()]) or
                            re.search(r"\b(?:cannot|never|incompatible|not|forbid\w*|neither|mutual\w*)\b",text) or
                            re.search(r"\b(?:no two|at most|at least|not exceed|below|under|more than|"
                                      r"less than|adjacent|consecutive|groups? of|first|last|over|above|"
                                      r"ceiling|cap|limit|budget|exactly one per)\b",text)):
            if re.search(r"\b(?:"+CHOICE+r"|arrange\w*|sequence\w*|order\w*|size|exactly|consist|"
                         r"comprise|length|request)\b",text[:count.start()]) and (
                    not names or count.start() < text.index(names[0]) or "instead of" in text):
                self.emit("size", quantity(count[1]))
        if (action or ordering) and re.search(r"\b(?:all|every|each|entire|whole)\b", text) and not per and not count:
            self.emit("size", "all")
        if action and re.search(r"\bsubset\b", text):
            self.emit("subset", True)
