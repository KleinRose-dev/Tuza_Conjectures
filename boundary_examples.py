"""Check the physical examples and atlas diagnostic without an LP solver."""

from fractions import Fraction
from itertools import combinations

import networkx as nx


def edge(a, b):
    return frozenset((a, b))


def meal(vertices):
    return frozenset(edge(a, b) for a, b in combinations(vertices, 2))


def triangles(edges):
    vertices = sorted(set().union(*edges), key=str)
    return {meal(t) for t in combinations(vertices, 3) if meal(t) <= edges}


def packing_witness(items, edges):
    occupied = set()
    for t in items:
        assert len(t) == 3 and t <= edges and not t & occupied
        occupied.update(t)


def dual_witness(family, items):
    capacity = {}
    for t, weight in items:
        assert t in family and weight > 0
        for e in t:
            capacity[e] = capacity.get(e, Fraction(0)) + weight
            assert capacity[e] <= 1
    return sum(weight for _, weight in items)


def wheel():
    rim = ((1, 2), (2, 3), (3, 4), (4, 5), (5, 1))
    old = set(meal((0, u, v)) for u, v in rim)
    new = {meal(t) for t in (("a", 1, 2), ("a", 1, 5), ("b", 2, 3), ("b", 3, 4))}
    family = old | new
    edges = set().union(*family)
    assert triangles(edges) == family
    packing_witness([meal(t) for t in ((0, 1, 2), (0, 3, 4), ("a", 1, 5), ("b", 2, 3))], edges)
    assert dual_witness(family, [(t, Fraction(1, 2)) for t in family]) == Fraction(9, 2)
    unit = {edge("a", 1), edge("b", 3)}
    cover = unit | {edge(0, v) for v in (1, 3, 4)}
    assert all(t & cover for t in family)
    q = min(sum(Fraction(1, 2) for t in new if t & (x | y))
            for x, y in combinations(old, 2) if not x & y)
    assert q == Fraction(1, 2)
    print("wheel: (packing, cover)=(4,5), minimum leakage=1/2")


def clebsch():
    vertices = tuple(v for v in range(32) if v.bit_count() % 2 == 0)
    base = nx.Graph()
    base.add_nodes_from(vertices)
    base.add_edges_from((a, b) for a, b in combinations(vertices, 2) if (a ^ b).bit_count() == 4)
    assert base.number_of_edges() == 40 and set(dict(base.degree()).values()) == {5}
    assert not any(nx.triangles(base).values())
    assert max(len(c) for c in nx.find_cliques(nx.complement(base))) == 5
    old = {meal(("hub", a, b)) for a, b in base.edges()}
    new = {meal(((a, i), a, b)) for a in vertices for i in range(2) for b in base[a]}
    family = old | new
    edges = set().union(*family)
    assert triangles(edges) == family
    assert dual_witness(family, [(t, Fraction(1, 5)) for t in family]) == 40
    perfect = {edge(v, v ^ 15) for v in vertices}
    rest = base.copy()
    rest.remove_edges_from(tuple(e) for e in perfect)
    outgoing = {v: [] for v in vertices}
    for component in nx.connected_components(rest):
        for a, b in nx.eulerian_circuit(rest.subgraph(component)):
            outgoing[a].append(b)
    chosen = [meal(("hub", *e)) for e in perfect]
    for v, neighbours in outgoing.items():
        assert len(neighbours) == 2
        chosen.extend(meal(((v, i), v, w)) for i, w in enumerate(neighbours))
    packing_witness(chosen, edges)
    assert len(chosen) == 40
    assert all(t & {edge(a, b) for a, b in base.edges()} for t in family)
    print("Clebsch restoration: (packing, cover)=(40,40), fixed-dual leakage=32/5")


def cut_gadget():
    blocks = [("p", "q", "r", "s")]
    colours = {"p": 0, "q": 0, "r": 0, "s": 1}
    for gadget, (left, right) in enumerate((("p", "q"), ("q", "r"))):
        internal = {(i, j): (gadget, i, j) for i in range(4) for j in range(4) if (i, j) != (0, 0)}
        for (i, j), v in internal.items():
            colours[v] = int((j-i) % 4 in (1, 2))
        for i in range(4):
            blocks.append(tuple(v for (a, _), v in internal.items() if a == i)
                          + ((left,) if i == 0 else ()))
        for j in range(4):
            blocks.append(tuple(v for (_, b), v in internal.items() if b == j)
                          + ((right,) if j == 0 else ()))
    edges = set().union(*(meal(t) for t in blocks))
    family = {meal(t) for block in blocks for t in combinations(block, 3)}
    assert len(edges) == 102 and len(family) == 68 and triangles(edges) == family
    assert dual_witness(family, [(t, Fraction(1, 2)) for t in family]) == 34
    ncut = sum(len({colours[v] for v in e}) == 2 for e in edges)
    assert ncut == 67
    packing_witness([meal(block[:3]) for block in blocks], edges)
    print("cut gadget: 17 blocks, 34 optimum cover, witnessed 67-edge cut")


if __name__ == "__main__":
    wheel()
    clebsch()
    cut_gadget()
