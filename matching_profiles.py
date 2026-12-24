"""Adversarial exhaustive checks of the  matching deductions."""

import argparse
from functools import cache
from itertools import combinations


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


def check_order(n):
    edges = tuple(combinations(range(n), 2))
    index = {e: 1 << i for i, e in enumerate(edges)}
    triangle_masks = tuple(sum(index[e] for e in combinations(t, 2))
                           for t in combinations(range(n), 3))
    stars = [sum(index[e] for e in edges if v in e) for v in range(n)]
    disjoint = {}
    for i, (a, b) in enumerate(edges):
        disjoint[1 << i] = ~(stars[a] | stars[b])

    @cache
    def matching(g):
        if not g:
            return 0
        e = g & -g
        return max(matching(g ^ e), 1 + matching(g & disjoint[e]))

    @cache
    def vertex_cover(g):
        if not g:
            return 0
        a, b = edges[(g & -g).bit_length() - 1]
        return 1 + min(vertex_cover(g & ~stars[a]), vertex_cover(g & ~stars[b]))

    @cache
    def pack(ts):
        if not ts:
            return 0
        first = ts[0]
        return max(pack(ts[1:]), 1 + pack(tuple(t for t in ts[1:] if not t & first)))

    @cache
    def cover(ts):
        if not ts:
            return 0
        return 1 + min(cover(tuple(t for t in ts if not t & e)) for e in bits(ts[0]))

    private_graphs = near_tight_with_forced_edge = sparse_tight = 0
    for g in range(1 << len(edges)):
        rank = matching(g)
        if rank and vertex_cover(g) == 2 * rank - 1:
            forced = [e for e in bits(g) if matching(g ^ e) < rank]
            if forced:
                assert len(forced) == 1, (n, g, forced)
                endpoints = set(edges[forced[0].bit_length() - 1])
                essential = {v for v in range(n) if matching(g & ~stars[v]) < rank}
                assert endpoints == essential, (n, g, endpoints, essential)
                near_tight_with_forced_edge += 1
        ts = tuple(t for t in triangle_masks if t & g == t)
        if not ts:
            continue
        degrees = {}
        for t in ts:
            for e in bits(t):
                degrees[e] = degrees.get(e, 0) + 1
        if all(any(degrees[e] == 1 for e in bits(t)) for t in ts):
            assert cover(ts) <= 2 * pack(ts) - 1, (n, g)
            private_graphs += 1
        neighbourhoods = {t: {u for u in ts if t != u and t & u} for t in ts}
        if max(map(len, neighbourhoods.values())) <= 3:
            unseen = set(ts)
            all_four_faces = True
            while unseen:
                component = set()
                pending = {unseen.pop()}
                while pending:
                    t = pending.pop()
                    component.add(t)
                    pending.update(neighbourhoods[t] & unseen)
                    unseen.difference_update(pending)
                vertices = set()
                for t in component:
                    for e in bits(t):
                        vertices.update(edges[e.bit_length() - 1])
                all_four_faces &= len(component) == len(vertices) == 4
            tight = cover(ts) == 2 * pack(ts)
            assert tight == all_four_faces, (n, g)
            sparse_tight += tight
    return private_graphs, near_tight_with_forced_edge, sparse_tight


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--maximum-order", type=int, default=6, choices=range(2, 8))
    for order in range(2, parser.parse_args().maximum_order + 1):
        private, forced, sparse_tight = check_order(order)
        print(f"order={order}: {private} nonempty private-edge triangle graphs, "
              f"{forced} near-tight matching graphs with a forced edge, "
              f"{sparse_tight} nonempty tight subcubic triangle systems")
