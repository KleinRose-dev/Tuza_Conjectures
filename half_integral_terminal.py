"""Small diagnostic for the rank-two attachment condition.

The fractional test is restricted to covers in half-units. Consequently it is
not an exhaustive rational LP classification, even at the tested orders.
"""

from functools import cache
from itertools import combinations


def wheel_supports():
    """Replay every possible labeling of an ordered cycle of five support edges."""
    def domain(chosen, order):
        if len(chosen) == 5:
            if set(chosen[0]) & set(chosen[-1]):
                yield chosen, order
            return
        for e in combinations(range(order + 2), 2):
            new = [v for v in e if v >= order]
            if (new == list(range(order, order + len(new))) and e not in chosen
                    and set(e) & set(chosen[-1])):
                yield from domain(chosen + (e,), order + len(new))

    count = 0
    for chosen, order in domain(((0, 1),), 2):
        cycle = {tuple(sorted(set(a) | set(b))) for a, b in zip(chosen, chosen[1:] + chosen[:1])}
        if len(cycle) != 5 or any(len(set(combinations(t, 2)) & set(chosen)) != 2 for t in cycle):
            continue
        support = set().union(*(set(combinations(t, 2)) for t in cycle))
        actual = {t for t in combinations(range(order), 3) if set(combinations(t, 2)) <= support}
        if actual != cycle:
            continue
        hub = set.intersection(*(set(edge) for edge in chosen))
        assert len(hub) == 1 and order == 6 and len(support) == 10
        count += 1
    assert count == 2
    print(f"five-edge support: {count} normalized inputs, both wheels")


def check(n):
    edges = tuple(combinations(range(n), 2))
    numbers = {e: 1 << i for i, e in enumerate(edges)}
    triangles = tuple(sum(numbers[e] for e in combinations(t, 2))
                      for t in combinations(range(n), 3))

    @cache
    def family(g):
        return tuple(t for t in triangles if t & g == t)

    @cache
    def packing(ts):
        if not ts:
            return 0
        t, *rest = ts
        return max(packing(tuple(rest)), 1 + packing(tuple(s for s in rest if not s & t)))

    @cache
    def covering(ts):
        if not ts:
            return 0
        return 1 + min(covering(tuple(t for t in ts if not t & edge))
                       for edge in numbers.values() if edge & ts[0])

    @cache
    def half_cover(demands, budget):
        if not demands:
            return True
        if not budget:
            return False
        triangle = demands[0][0]
        return any(half_cover(tuple((t, d - int(bool(t & e)))
                                    for t, d in demands if d > int(bool(t & e))), budget - 1)
                   for e in numbers.values() if e & triangle)

    profiles = attachments = 0
    for graph in range(1 << len(edges)):
        ts = family(graph)
        if len(ts) < 4 or packing(ts) != 2 or covering(ts) != 3:
            continue
        if not half_cover(tuple((t, 2) for t in ts), 5):
            continue
        profiles += 1
        for e in numbers.values():
            if not graph & e and covering(family(graph | e)) >= 4:
                attachments += 1
                print("potential obstruction", n, graph, e)
    return profiles, attachments


if __name__ == "__main__":
    wheel_supports()
    for n in range(4, 7):
        profiles, attachments = check(n)
        print(f"order={n}: {profiles} terminal profiles with half-unit certificates, "
              f"{attachments} cover-raising attachments")
