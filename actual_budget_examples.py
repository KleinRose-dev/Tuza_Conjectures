"""Exact small witnesses and a finite, targeted near-tight diagnostic."""

import argparse
from fractions import Fraction
from itertools import combinations

from atlas_diagnostic import cover, fractional, pack


def encoded(n, edges):
    pair = {e: 1 << i for i, e in enumerate(combinations(range(n), 2))}
    graph_edges = {tuple(sorted(e)) for e in edges}
    masks = tuple(pair[e] for e in sorted(graph_edges))
    support = sum(masks)
    triangles = tuple(sorted(mask for verts in combinations(range(n), 3)
                             for mask in [sum(pair[e] for e in combinations(verts, 2))]
                             if mask & support == mask))
    return pair, masks, triangles


def replay_examples():
    # Rims 0,1,2,3 and 5,6,7,8; hubs 4 and 9. Marked rims 01,56.
    cliques = tuple(combinations((0, 1, 5, 6), 2))
    wheels = {(i, (i + 1) % 4) for i in range(4)} | {(i, 4) for i in range(4)}
    wheels |= {(5 + i, 5 + (i + 1) % 4) for i in range(4)} | {(5 + i, 9) for i in range(4)}
    pair, _, ts = encoded(10, wheels | set(cliques))
    units = pair[0, 5] | pair[1, 6]
    rs = tuple(t for t in ts if not t & units)
    assert len(ts) == 12 and len(rs) == 8
    assert (pack(ts), cover(ts), fractional(ts)) == (5, 6, Fraction(6))
    assert (pack(rs), cover(rs), fractional(rs)) == (4, 4, Fraction(4))
    residual_support = 0
    for t in rs:
        residual_support |= t
    assert all((t & residual_support).bit_count() == 1 for t in ts if t & units)
    assert all(t & s for t, s in combinations((t for t in ts if t & units), 2))
    print('paired-site obstruction: (nu, tau, nu*) = (5, 6, 6); B_U = -4; max charge 1 < 2')

    pair, _, ts = encoded(5, combinations(range(5), 2))
    order = tuple(pair[tuple(sorted((i, (i + 1) % 5)))] for i in range(5))
    shared = sum(order)
    hole = tuple(sum(pair[e] for e in combinations(sorted((i, (i + 1) % 5, (i + 2) % 5)), 2))
                 for i in range(5))
    assert all(bool(hole[i] & hole[j]) == (j - i in (1, 4)) for i, j in combinations(range(5), 2))
    assert all(t & shared for t in ts)
    for s in order:
        remain = tuple(t for t in ts if not t & (shared ^ s))
        assert pack(remain) == 1
        pairs = [(a, b) for a, b in combinations(hole, 2) if not (a & b or (a | b) & s)]
        assert len(pairs) == 1 and len(remain) == 1
        assert all(remain[0] & t & ~shared for t in pairs[0])
    assert (pack(ts), cover(ts), fractional(ts)) == (2, 4, Fraction(10, 3))
    print('K5 pentagonal hole: every shared-edge near-restoration keeps a blocking triangle')

    # Root 012, pages 013 and 024, residual clique on 0345.
    root = set(combinations((0, 1, 2), 2))
    residual = set(combinations((0, 3, 4, 5), 2)) | {(1, 3), (2, 4)}
    pair, _, ts = encoded(6, root | residual)
    residual_mask = sum(pair[e] for e in root)
    rs = tuple(t for t in ts if not t & residual_mask)
    assert len(rs) == 4 and pack(rs) == 1 and cover(rs) == 2
    chosen = tuple(sum(pair[e] for e in combinations(t, 2)) for t in ((0, 1, 3), (0, 2, 4), (3, 4, 5)))
    assert all(t in ts for t in chosen)
    assert all(not (a & b) for a, b in combinations(chosen, 2))
    assert pack(ts) == 3 and cover(ts) <= 5
    print('triangle deletion: two distinct-tip pages and a full residual block packing coexist')


def graph_corpus():
    """All roots in this construction and at most one arbitrary edge edit."""
    seen = set()
    for left, right in ((4, 4), (4, 5), (5, 5)):
        for overlap in (0, 1, 2, 3):
            n = left + right - overlap
            edges = set(combinations(range(left), 2)) | set(combinations(range(left - overlap, n), 2))
            for edit in (None, *combinations(range(n), 2)):
                result = edges if edit is None else edges.symmetric_difference({edit})
                key = n, frozenset(result)
                if key not in seen:
                    seen.add(key)
                    yield key


def search_corpus():
    graph_count = tested_budget_sets = fractional_tests = overcharges = interface_a = interface_b = 0
    for n, graph_edges in graph_corpus():
        graph_count += 1
        _, masks, ts = encoded(n, graph_edges)
        k, tau = pack(ts), cover(ts)

        def deleted(mask):
            return tuple(t for t in ts if not t & mask)

        # Check all unit subsets of size at most three with positive actual budget.
        for size in range(1, 4):
            if size + tau <= 2 * k:
                continue
            for units in combinations(masks, size):
                tested_budget_sets += 1
                rs = deleted(sum(units))
                if size + cover(rs) <= 2 * k:
                    continue
                fractional_tests += 1
                if fractional(rs) + size == fractional(ts):
                    overcharges += 1
                    print('actual overcharge', n, sorted(graph_edges), units, k, tau, fractional(ts))

        if tau == 2 * k:
            candidates = [e for e in masks if cover(deleted(e)) == tau]
            for es in combinations(candidates, 3):
                rs = deleted(sum(es))
                if pack(rs) == k-1 and cover(rs) == tau-2 and all(
                        pack(deleted(e | f)) == k for e, f in combinations(es, 2)):
                    interface_a += 1
                    print('interface A', n, sorted(graph_edges), es)
        if tau == 2 * k-1:
            candidates = [e for e in masks if pack(deleted(e)) == k-1]
            for es in combinations(candidates, 3):
                if sum(es) in ts:
                    continue
                rs = deleted(sum(es))
                if pack(rs) == k-1 and cover(rs) == tau-1 and all(
                        cover(deleted(e | f)) == tau-1 for e, f in combinations(es, 2)):
                    interface_b += 1
                    print('interface B', n, sorted(graph_edges), es)
    print(f'edited clique corpus: {graph_count} graphs, {tested_budget_sets} sets after size filter, '
          f'{fractional_tests} positive-budget rational checks, {overcharges} overcharges, '
          f'interface A/B {interface_a}/{interface_b}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--corpus', action='store_true')
    args = parser.parse_args()
    replay_examples()
    if args.corpus:
        search_corpus()
