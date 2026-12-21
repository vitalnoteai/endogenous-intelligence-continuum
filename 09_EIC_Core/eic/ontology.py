"""BCSO as the mechanisms read it: classes, relations and the links between them."""
from dataclasses import dataclass
from functools import lru_cache
import json
from pathlib import Path
import random

GRAPH = Path(__file__).resolve().parents[2] / "08_BCSO_Class_Baseline" / "graph" / "bcso_graph.json"


@dataclass(frozen=True)
class Link:
    source: str
    relation: str      # BCSOR id, or "is_a"
    target: str


@dataclass(frozen=True)
class Ontology:
    labels: dict       # class id -> label
    links: tuple

    def out(self, source, relation=None):
        return [k for k in self.links if k.source == source and relation in (None, k.relation)]

    def among(self, classes):
        """Every non-hierarchy link whose two ends are both in `classes`."""
        chosen = set(classes)
        return [k for k in self.links if k.relation != "is_a" and k.source in chosen and k.target in chosen]

    def scrambled(self, seed):
        """The control arm: same classes and relation counts, with every link's ends reassigned."""
        rng = random.Random(seed)
        fixed = [k for k in self.links if k.relation == "is_a"]
        loose = [k for k in self.links if k.relation != "is_a"]
        targets = [k.target for k in loose]
        sources = [k.source for k in loose]
        rng.shuffle(targets)
        rng.shuffle(sources)
        moved = [Link(s, k.relation, t) for s, k, t in zip(sources, loose, targets)]
        return Ontology(self.labels, tuple(fixed + moved))

    def replace(self, old, new):
        """One link swapped for another, for testing that behaviour follows the links."""
        if old not in self.links:
            raise KeyError(old)
        return Ontology(self.labels, tuple(new if k == old else k for k in self.links))


@lru_cache(maxsize=1)
def load():
    graph = json.loads(GRAPH.read_text(encoding="utf-8"))
    return Ontology({n["id"]: n["label"] for n in graph["nodes"]},
                    tuple(Link(e["source"], e["relation"], e["target"]) for e in graph["edges"]))
