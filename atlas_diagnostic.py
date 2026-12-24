"""Small graph diagnostics, not a finite reduction for the open cases.

Requires NetworkX's unlabeled graph atlas. Optional unit search uses exact
Z3 rational LPs, with a machine-readable graph and objective if it finds a hit.
"""

import argparse
from functools import cache
from itertools import combinations
from fractions import Fraction

import networkx as nx


def bits(mask):
    while mask:
        edge = mask & -mask
        yield edge
        mask ^= edge


@cache
def cover(triangles):
    if not triangles:
        return 0
    return 1 + min(cover(tuple(t for t in triangles if not t & e))
                   for e in bits(triangles[0]))


@cache
def pack(triangles):
    if not triangles:
        return 0
    first, *rest = triangles
    return max(pack(tuple(rest)), 1 + pack(tuple(t for t in rest if not t & first)))


@cache
def fractional(triangles):
    if not triangles:
        return Fraction(0)
    import z3
    edges = set(e for t in triangles for e in bits(t))
    x = {e: z3.Real(f"x{e}") for e in edges}
    lp = z3.Optimize()
    lp.add(*(v >= 0 for v in x.values()))
    lp.add(*(sum(x[e] for e in bits(t)) >= 1 for t in triangles))
    objective = lp.minimize(sum(x.values()))
    assert lp.check() == z3.sat
    return Fraction(str(objective.lower()))


def audit(try_units, try_extension):
    tested = [0, 0]
    unit_count = extension_count = 0
    for graph in nx.graph_atlas_g():
        n = len(graph)
        pairs = tuple(combinations(range(n), 2))
        index = {e: 1 << i for i, e in enumerate(pairs)}
        support = sum(index[tuple(sorted(e))] for e in graph.edges())
        triangles = tuple(sorted(mask for t in combinations(range(n), 3)
                                 for mask in [sum(index[e] for e in combinations(t, 2))]
                                 if mask & support == mask))
        if not triangles:
            continue
        rank, cost = pack(triangles), cover(triangles)

        def residual(mask):
            return tuple(t for t in triangles if not t & mask)

        if try_extension:
            not_extendable = tuple(t for t in triangles if 1+pack(residual(t)) < rank)
            if (len(not_extendable) > rank
                and fractional(not_extendable) == fractional(triangles)):
                extension_count += 1
                print("optimal dual without extendable triangle", sorted(graph.edges()))

        if cost == 2 * rank:
            eligible = [e for e in bits(support) if cover(residual(e)) == cost]
            for es in combinations(eligible, 3):
                shared = sum(es)
                if (pack(residual(shared)) == rank-1
                    and cover(residual(shared)) == cost-2
                    and all(pack(residual(e | f)) == rank for e, f in combinations(es, 2))):
                    tested[0] += 1
                    print("exact A side", sorted(graph.edges()),
                          [pairs[e.bit_length()-1] for e in es])
        if cost == 2 * rank - 1:
            eligible = [e for e in bits(support) if pack(residual(e)) == rank-1]
            for es in combinations(eligible, 3):
                shared = sum(es)
                if shared in triangles:
                    continue
                if (pack(residual(shared)) == rank-1
                    and cover(residual(shared)) == cost-1
                    and all(cover(residual(e | f)) == cost-1 for e, f in combinations(es, 2))):
                    tested[1] += 1
                    print("exact B side", sorted(graph.edges()),
                          [pairs[e.bit_length()-1] for e in es])
        if try_units:
            for p in (1, 2, 3):
                for es in combinations(tuple(bits(support)), p):
                    rem = residual(sum(es))
                    if p + cover(rem) <= 2 * rank:
                        continue
                    if fractional(rem) + p == fractional(triangles):
                        unit_count += 1
                        print("overcharged optimum unit set", sorted(graph.edges()),
                              [pairs[e.bit_length()-1] for e in es],
                              (rank, cost, pack(rem), cover(rem)), fractional(triangles))
    print("exact atlas side counts A/B", tested)
    if try_units:
        print("overcharged unit sets", unit_count)
    if try_extension:
        print("optimal duals that can avoid all extendable triangles", extension_count)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--units", action="store_true")
    parser.add_argument("--extension", action="store_true")
    args = parser.parse_args()
    audit(args.units, args.extension)
