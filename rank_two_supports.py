"""Classify rank-two cover-three triangle supports on at most six vertices.

The four exclusion certificates use integer half-units. The replay needs
only the Python standard library and does not trust an LP solver.
"""

from functools import cache
from itertools import combinations, permutations


EDGES = tuple(combinations(range(6), 2))
EDGE_MASK = {edge: 1 << i for i, edge in enumerate(EDGES)}


def triangle_mask(vertices):
    return sum(EDGE_MASK[edge] for edge in combinations(vertices, 2))


TRIANGLES = tuple(map(triangle_mask, combinations(range(6), 3)))
RELABELLINGS = tuple(
    tuple(EDGE_MASK[tuple(sorted((p[a], p[b])))] for a, b in EDGES)
    for p in permutations(range(6))
)
CERTIFICATES = {
    0x6EF: ((1, (0, 1, 3)), (1, (0, 1, 4)), (1, (0, 2, 3)),
            (1, (0, 2, 4)), (1, (1, 2, 3)), (1, (1, 2, 4))),
    0x171F: ((2, (0, 1, 5)), (1, (0, 2, 3)), (1, (0, 2, 4)),
             (1, (0, 3, 4)), (1, (2, 3, 4))),
    0x173F: ((2, (0, 1, 5)), (1, (0, 2, 3)), (1, (0, 2, 4)),
             (1, (0, 3, 4)), (1, (2, 3, 4))),
    0x19FF: ((1, (0, 1, 3)), (1, (0, 1, 4)), (2, (0, 2, 5)),
             (1, (0, 3, 4)), (1, (1, 3, 4))),
}
WHEEL = 0x1B9F


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


@cache
def packing(triangles):
    if not triangles:
        return 0
    first, *rest = triangles
    return max(packing(tuple(rest)),
               1 + packing(tuple(t for t in rest if not t & first)))


@cache
def cover(triangles):
    if not triangles:
        return 0
    return 1 + min(cover(tuple(t for t in triangles if not t & edge))
                   for edge in bits(triangles[0]))


def audit():
    accounted = set()
    representatives = set()
    labelled = 0
    for graph in range(1 << len(EDGES)):
        if graph in accounted:
            continue
        triangles = tuple(t for t in TRIANGLES if t & graph == t)
        support = 0
        for t in triangles:
            support |= t
        if support != graph or packing(triangles) != 2 or cover(triangles) != 3:
            continue
        representatives.add(graph)
        indices = [b.bit_length() - 1 for b in bits(graph)]
        orbit = {sum(p[i] for i in indices) for p in RELABELLINGS}
        assert graph == min(orbit)
        accounted.update(orbit)
        labelled += len(orbit)
        if graph == WHEEL:
            rim = ((1, 4), (4, 3), (3, 2), (2, 5), (5, 1))
            wheel = sum(EDGE_MASK[tuple(sorted(e))] for e in rim)
            wheel |= sum(EDGE_MASK[0, v] for v in range(1, 6))
            assert wheel == graph
            continue
        chosen = CERTIFICATES[graph]
        assert sum(weight for weight, _ in chosen) == 6
        loads = {}
        for weight, t in chosen:
            mask = triangle_mask(t)
            assert weight > 0 and mask in triangles
            for edge in bits(mask):
                loads[edge] = loads.get(edge, 0) + weight
                assert loads[edge] <= 2
    assert representatives == set(CERTIFICATES) | {WHEEL}
    assert labelled == len(accounted) == 597
    print("597 labelled supports, five isomorphism classes, four checked weight-three certificates")


if __name__ == "__main__":
    audit()
