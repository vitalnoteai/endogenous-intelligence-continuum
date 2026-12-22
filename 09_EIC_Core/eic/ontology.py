"""BCSO as the mechanisms read it: classes, relations and the links between them."""
from dataclasses import dataclass
from functools import lru_cache
import json
from pathlib import Path
import random
import re

GRAPH = Path(__file__).resolve().parents[2] / "08_BCSO_Class_Baseline" / "graph" / "bcso_graph.json"

ORDER = "BCSOR:044"        # "precedes / follows"
EVENT_ENDS = "BCSOR:069"          # "starts at / ends at"


@dataclass(frozen=True)
class Link:
    source: str
    relation: str      # BCSOR id, or "is_a"
    target: str


@dataclass(frozen=True, eq=False)      # compared and hashed by identity: thousands of links are slow to hash
class Ontology:
    labels: dict       # class id -> label
    links: tuple

    def out(self, source, relation=None):
        return [k for k in self.links if k.source == source and relation in (None, k.relation)]

    def among(self, classes):
        """Every non-hierarchy link whose two ends are both in `classes`."""
        chosen = set(classes)
        return [k for k in self.links if k.relation != "is_a" and k.source in chosen and k.target in chosen]

    # Three controls. `scrambled` is the flow map's, but it also leaves the Compiler almost nothing to work with:
    # about 1 candidate equation over four signal roles, against 28 intact. Losing to it could mean only that some
    # structure is needed. `swapped` and `reworded` keep the amount of structure and make its content wrong.
    def scrambled(self, seed):
        """Same classes and relation counts, with every link's ends reassigned."""
        rng = random.Random(seed)
        fixed = [k for k in self.links if k.relation == "is_a"]
        loose = [k for k in self.links if k.relation != "is_a"]
        targets = [k.target for k in loose]
        sources = [k.source for k in loose]
        rng.shuffle(targets)
        rng.shuffle(sources)
        moved = [Link(s, k.relation, t) for s, k, t in zip(sources, loose, targets)]
        return Ontology(self.labels, tuple(fixed + moved))

    def swapped(self, classes, seed):
        """Each of `classes` gets another one's place in the graph, and none keeps its own."""
        classes, rng = sorted(set(classes)), random.Random(seed)
        if len(classes) < 2:
            raise ValueError("a swap needs two classes")
        moved = classes[:]
        while any(a == b for a, b in zip(classes, moved)):
            rng.shuffle(moved)
        to = dict(zip(classes, moved))
        return Ontology(self.labels, tuple(Link(to.get(k.source, k.source), k.relation, to.get(k.target, k.target))
                                           for k in self.links))

    def reworded(self, relations, seed):
        """Each of `relations` takes another one's meaning wherever it occurs. Who is linked to whom stays."""
        relations = sorted(set(relations))
        moved = relations[:]
        random.Random(seed).shuffle(moved)
        to = dict(zip(relations, moved))
        return Ontology(self.labels, tuple(Link(k.source, to.get(k.relation, k.relation), k.target) for k in self.links))

    def extended(self, labels, links):
        """With invented classes and links added. An end that is not a class is refused."""
        known = {**self.labels, **labels}
        for k in links:
            if k.source not in known or k.target not in known:
                raise KeyError(k)
        return Ontology(known, self.links + tuple(k for k in links if k not in self.links))

    def replace(self, old, new):
        """One link swapped for another, for testing that behaviour follows the links."""
        if old not in self.links:
            raise KeyError(old)
        return Ontology(self.labels, tuple(new if k == old else k for k in self.links))


@lru_cache(maxsize=1)
def load(path=GRAPH):
    graph = json.loads(Path(path).read_text(encoding="utf-8"))
    return Ontology({n["id"]: n.get("label", n["id"]) for n in graph.get("nodes", ())},
                    tuple(_oriented(e) for e in graph["edges"]))


def _oriented(edge):
    """A relation named both ways, as in "inhibits / inhibited by", stands for either, and the note says which. Here the
    source is always the one the first name is about: "A inhibited by B" becomes "B inhibits A". "starts at / ends at" are
    two statements about the same thing, and neither is the other read from its far end."""
    source, target = edge["source"], edge["target"]
    first, _, second = (edge.get("relation_label") or "").lower().partition(" / ")
    note = (edge.get("note") or "").lower()
    if edge["relation"] == ORDER:
        said = re.search(r"\b(follow|preced)", note)
        turned = bool(said) and said[1] == "follow"
    else:
        turned = bool(second) and edge["relation"] != EVENT_ENDS and second in note and (first not in note or note.startswith(second))
    return Link(target, edge["relation"], source) if turned else Link(source, edge["relation"], target)
