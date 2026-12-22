import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from eic.compiler import LAWS, equations
from eic.ontology import load

SEEN = ("BCSO:0025", "BCSO:0026", "BCSO:0027", "BCSO:0042")


def held(ontology):
    return {r: frozenset((e.shape, e.sign) for e in equations(ontology, r)) for r in SEEN}


def test_a_swap_keeps_the_amount_of_structure_and_moves_all_of_it():
    intact = held(load())
    for seed in range(20):
        swapped = held(load().swapped(SEEN, seed))
        assert sorted(map(len, swapped.values())) == sorted(map(len, intact.values()))
        assert all(swapped[r] != intact[r] for r in SEEN)


def test_a_scramble_leaves_almost_nothing_so_it_cannot_stand_alone_as_the_control():
    totals = [sum(map(len, held(load().scrambled(s)).values())) for s in range(30)]
    assert sum(totals) / len(totals) < 3 < sum(map(len, held(load()).values()))


def test_rewording_keeps_who_is_linked_to_whom():
    was, now = load(), load().reworded(LAWS, 1)
    assert [(k.source, k.target) for k in was.links] == [(k.source, k.target) for k in now.links]
    assert held(was) != held(now)
