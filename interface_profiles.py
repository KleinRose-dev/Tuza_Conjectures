"""Verify the loss-function certificate and optionally test small graph sides."""

import argparse
from functools import cache
from itertools import combinations, combinations_with_replacement, product


def signatures(width):
    limit = 1 << width
    for values in product(*(range(mask.bit_count() + 1) for mask in range(1, limit))):
        loss = (0,) + values
        if all(0 <= loss[mask | (1 << bit)] - loss[mask] <= 1
               for mask in range(limit) for bit in range(width)
               if not mask & (1 << bit)):
            yield loss


def slack_bound(loss):
    return max(2 * value - mask.bit_count() for mask, value in enumerate(loss))


def budgets(first, second):
    full = len(first) - 1
    rank_loss = min(first[x] + second[full ^ x] for x in range(full + 1))
    a, b = slack_bound(first), slack_bound(second)
    saving, x, y = max((max(a, 2 * first[i]) + max(b, 2 * second[j])
                        - (i | j).bit_count(), i, j)
                       for i in range(full + 1) for j in range(full + 1))
    return rank_loss, saving, x, y


def audit_interfaces():
    for width, count in enumerate((1, 2, 6, 38)):
        feasible = sorted(signatures(width))
        assert len(feasible) == count
        failures = []
        for first, second in combinations_with_replacement(feasible, 2):
            loss, saving, x, y = budgets(first, second)
            if saving < 2 * loss:
                failures.append((first, second, loss, saving))
            assert 0 <= x < 1 << width and 0 <= y < 1 << width
        expected = [((0, 0, 0, 0, 0, 0, 0, 1), (0, 1, 1, 1, 1, 1, 1, 1), 1, 1)] if width == 3 else []
        assert failures == expected
        print(f"width={width}: {count} profiles, {count*(count+1)//2} unordered pairs, "
              f"{len(failures)} exceptional pairs")
        if width == 2:
            for first in feasible:
                print(" ".join(f"{budgets(first, second)[0]}/{budgets(first, second)[1]}"
                               for second in feasible))


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


def audit_small_sides():
    for order in range(3, 7):
        edges = list(combinations(range(order), 2))
        indicator = {edge: 1 << i for i, edge in enumerate(edges)}
        triangles = {sum(indicator[edge] for edge in combinations(t, 2))
                     for t in combinations(range(order), 3)}

        @cache
        def family(graph):
            return tuple(sorted(t for t in triangles if t & graph == t))

        @cache
        def pack(triangles):
            if not triangles:
                return 0
            first, *rest = triangles
            return max(pack(tuple(rest)), 1 + pack(tuple(t for t in rest if not t & first)))

        @cache
        def cover(graph):
            present = family(graph)
            if not present:
                return 0
            return 1 + min(cover(graph ^ e) for e in bits(present[0]))

        a_count = b_count = 0
        for graph in range(1 << len(edges)):
            rank = pack(family(graph))
            cost = cover(graph)
            if rank and cost == 2 * rank:
                eligible = [e for e in bits(graph) if cover(graph ^ e) == cost]
                for triple in combinations(eligible, 3):
                    residual = graph ^ sum(triple)
                    if (pack(family(residual)) == rank - 1 and cover(residual) == cost - 2
                        and all(pack(family(graph ^ e ^ f)) == rank
                                for e, f in combinations(triple, 2))):
                        a_count += 1
            if rank and cost == 2 * rank - 1:
                forced = [e for e in bits(graph) if pack(family(graph ^ e)) == rank - 1]
                for triple in combinations(forced, 3):
                    shared = sum(triple)
                    if shared in triangles:
                        continue
                    residual = graph ^ shared
                    if (pack(family(residual)) == rank - 1 and cover(residual) == cost - 1
                        and all(cover(graph ^ e ^ f) == cost - 1
                                for e, f in combinations(triple, 2))):
                        b_count += 1
        assert a_count == b_count == 0
        print(f"order={order}: no exceptional first side or nontriangle exceptional second side")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--small-sides", action="store_true")
    audit_interfaces()
    if parser.parse_args().small_sides:
        audit_small_sides()
