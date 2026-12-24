"""Check the finite instances accompanying the block-extension reduction."""

from functools import lru_cache
from itertools import combinations, permutations, product
import json
from pathlib import Path
import sys


def triangle_edges(triangle):
    return frozenset(combinations(sorted(triangle), 2))


class Instance:
    def __init__(self, order, edges):
        self.order = order
        self.edges = frozenset(edges)
        self.triangles = {
            t: triangle_edges(t)
            for t in combinations(range(order), 3)
            if triangle_edges(t) <= self.edges
        }

    def affected(self, removed):
        return tuple(t for t, edges in self.triangles.items() if edges & removed)

    @lru_cache(None)
    def packing(self, family):
        if not family:
            return ()
        first, *rest = family
        keep = tuple(t for t in rest if not self.triangles[first] & self.triangles[t])
        return max(self.packing(tuple(rest)), (first, *self.packing(keep)), key=len)

    @lru_cache(None)
    def cover(self, family):
        if not family:
            return ()
        return min(
            (
                (edge, *self.cover(tuple(t for t in family if edge not in self.triangles[t])))
                for edge in sorted(self.triangles[family[0]])
            ),
            key=len,
        )

    def all_maximum(self):
        family = tuple(self.triangles)
        rank = len(self.packing(family))
        for pack in combinations(family, rank):
            if len(self.support(pack)) == 3 * rank:
                yield pack

    def support(self, pack):
        return frozenset().union(*(self.triangles[t] for t in pack))

    def domains(self, roots):
        removed = self.support(roots)
        singletons = {
            next(iter(used))
            for edges in self.triangles.values()
            if len(used := edges & removed) == 1
        }
        return [sorted(self.triangles[t] - singletons) for t in roots]

    def selections(self, roots, strong=False):
        removed = self.support(roots)
        footprints = [self.triangles[t] & removed for t in self.affected(removed)]
        for selection in product(*self.domains(roots)):
            omitted = set(selection)
            if strong:
                if any(len(omitted & trace) >= 2 for trace in footprints):
                    continue
            elif any(trace <= omitted for trace in footprints):
                continue
            yield tuple(sorted(removed - omitted))

    def clear_cache(self):
        self.packing.cache_clear()
        self.cover.cache_clear()


def rooted_graph(roots, extra=()):
    order = max(max(t) for t in roots) + 1
    edges = frozenset(extra).union(*(triangle_edges(t) for t in roots))
    return Instance(order, edges)


def report(graph, roots):
    all_triangles = tuple(graph.triangles)
    maximum = graph.packing(all_triangles)
    removed = graph.support(roots)
    assert len(removed) == 3 * len(roots)
    affected = graph.affected(removed)
    residual = tuple(t for t in all_triangles if t not in affected)
    bought = graph.cover(affected)
    residual_pack = graph.packing(residual)
    residual_cover = graph.cover(residual)
    assert len(roots) + len(residual_pack) == len(maximum)
    assert all(not (set(a) & set(b)) for a, b in product(roots, residual_pack))
    assert len(bought) <= 2 * len(roots)
    assert all(set(bought) & graph.triangles[t] for t in affected)
    assert len(graph.support((*roots, *residual_pack))) == 3 * (len(roots) + len(residual_pack))
    assert all((set(bought) | set(residual_cover)) & edges for edges in graph.triangles.values())
    return {
        "adjacency": [sorted(b if a == v else a for a, b in graph.edges if v in (a, b))
                      for v in range(graph.order)],
        "roots": roots,
        "affected": affected,
        "domains": graph.domains(roots),
        "strong_selections": sum(1 for _ in graph.selections(roots, strong=True)),
        "exact_selections": sum(1 for _ in graph.selections(roots)),
        "certificate": {"F": sorted(removed), "P_F": roots, "C_F": bought},
        "parameters": [len(maximum), len(graph.cover(all_triangles))],
        "residual_parameters": [len(residual_pack), len(residual_cover)],
    }


def book_cover(graph, packing, spine):
    u, v = spine
    tips = {x for x in set(range(graph.order)) - set(spine)
            if triangle_edges((u, v, x)) <= graph.edges}
    bought = set(graph.support(packing)) | {spine}
    occupied = set(graph.support(packing))
    tip_graph = {x: set() for x in tips}
    wedges = {}
    z = 0
    for triangle in packing:
        centre = set(triangle).intersection(spine)
        on_tips = set(triangle) & tips
        if not (centre and on_tips):
            z += 1
        elif len(on_tips) == 2:
            a, b = sorted(on_tips)
            tip_graph[a].add(b)
            tip_graph[b].add(a)
            wedges[(a, b)] = triangle
    bare_paths = 0
    switchable_fives = 0
    seen = set()
    for start in sorted(tips):
        if start in seen or len(tip_graph[start]) != 1:
            continue
        path = [start]
        previous = None
        while following := tip_graph[path[-1]] - {previous}:
            following = min(following)
            previous = path[-1]
            path.append(following)
        seen.update(path)
        if any(sum(tuple(sorted((h, x))) in occupied for h in spine) != 1
               for x in (path[0], path[-1])):
            continue
        bare_paths += 1
        first = tuple(sorted(path[:2]))
        last = tuple(sorted(path[-2:]))
        if len(path) == 2:
            bought.difference_update(graph.triangles[wedges[first]] - {first})
        elif len(path) == 3 and (
            chord := tuple(sorted((path[0], path[-1])))
        ) in graph.edges - occupied:
            switchable_fives += 1
            bought.difference_update(graph.triangles[wedges[first]] | graph.triangles[wedges[last]])
            bought.update(triangle_edges((u, v, path[0])) | {last})
        else:
            bought.difference_update((first, last))
    slack = len(packing) - z + bare_paths - len(tips)
    assert slack >= 0
    assert len(bought) == 3 * len(packing) + 1 - 2 * bare_paths - switchable_fives
    assert all(bought & edges for edges in graph.triangles.values())
    return len(tips), z, switchable_fives, slack


def exchange_check(graph, first, second):
    common = set(first) & set(second)
    p = sorted(set(first) - common)
    q = sorted(set(second) - common)
    order = next(
        order for order in permutations(q)
        if all(graph.triangles[a] & graph.triangles[b] for a, b in zip(p, order))
    )
    arcs = [(i, j) for i, b in enumerate(order) for j, a in enumerate(p)
            if graph.triangles[a] & graph.triangles[b]]
    predicted = set()
    for choices in product((False, True), repeat=len(p)):
        if all(not choices[i] or choices[j] for i, j in arcs):
            predicted.add(tuple(sorted(common | {
                order[i] if yes else p[i] for i, yes in enumerate(choices)
            })))
    actual = {
        pack for pack in combinations(sorted(set(first) | set(second)), len(first))
        if len(graph.support(pack)) == 3 * len(first)
    }
    assert actual == predicted


def small_checks():
    complete = list(combinations(range(5), 2))
    counts = {"graphs": 0, "singleton_components": 0, "k4_free_clique_components": 0,
              "exchange_pairs": 0, "fixed_spine_covers": 0}
    for bits in product((False, True), repeat=len(complete)):
        graph = Instance(5, (e for e, take in zip(complete, bits) if take))
        counts["graphs"] += 1
        maxima = list(graph.all_maximum())
        for a, b in combinations(maxima, 2):
            exchange_check(graph, a, b)
            counts["exchange_pairs"] += 1
        for pack in maxima:
            if pack and (0, 1) in graph.edges - graph.support(pack):
                w, z, c, r = book_cover(graph, pack, (0, 1))
                assert 2 * w + len(graph.cover(tuple(graph.triangles))) <= 5 * len(pack) + 1 - 2*z - c - 2*r
                counts["fixed_spine_covers"] += 1
            if len(pack) == 1:
                assert len(graph.cover(graph.affected(graph.support(pack)))) <= 2
                counts["singleton_components"] += 1
            if not pack or not set.intersection(*(set(t) for t in pack)):
                continue
            if any(
                all(edge in graph.edges for edge in combinations(vertices, 2))
                for vertices in combinations(range(5), 4)
                if any(set(t) <= set(vertices) for t in pack)
            ):
                continue
            assert next(graph.selections(pack, strong=True), None) is not None
            counts["k4_free_clique_components"] += 1
        graph.clear_cache()
    return counts


def examples():
    branching = ((0, 1, 2), (0, 3, 4), (1, 5, 6), (2, 7, 8))
    common_hubs = ((0, 1, 2), (0, 3, 4), (0, 5, 6), (1, 7, 8), (1, 9, 10))
    cycle_branch = ((0, 1, 4), (1, 2, 5), (2, 3, 6), (0, 3, 7), (4, 8, 9))
    three_way = ((0, 1, 3), (1, 2, 4), (0, 2, 5))
    cactus = (
        (0, 1, 4), (1, 2, 5), (2, 3, 6), (0, 3, 7),
        (4, 8, 9), (8, 10, 11), (10, 12, 13), (9, 12, 14),
    )
    # Identifying vertices only along these declared roots creates the test graphs.
    cases = {name: report(rooted_graph(roots), roots) for name, roots in (
        ("branching_tree", branching), ("two_hub_blocks", common_hubs),
        ("unicyclic_with_branch", cycle_branch), ("three_way_trace", three_way),
        ("cactus_two_cycles", cactus),
    )}
    hub = ((0, 1, 2), (0, 3, 4), (0, 5, 6))
    graph = rooted_graph((*hub, (7, 8, 9)), ((1, 3),))
    cases["attached_pages_with_nonempty_residual"] = report(graph, hub)
    assert cases["attached_pages_with_nonempty_residual"]["residual_parameters"] == [1, 1]
    assert cases["three_way_trace"]["strong_selections"] < cases["three_way_trace"]["exact_selections"]
    k4 = Instance(4, combinations(range(4), 2))
    cases["K4_singleton"] = report(k4, ((0, 1, 2),))
    assert cases["K4_singleton"]["exact_selections"] == 0
    k5 = Instance(5, combinations(range(5), 2))
    cases["K5"] = report(k5, ((0, 1, 2), (0, 3, 4)))
    assert cases["K5"]["exact_selections"] == 0
    family = tuple(k5.triangles)
    maxima = list(k5.all_maximum())
    assert all(any(not (set(pair) & k5.support(p)) for p in maxima)
               for pair in combinations(k5.edges, 2))
    for t in family:
        assert len(k5.packing(tuple(s for s in family if not k5.triangles[s] & k5.triangles[t]))) == 1
        for e in k5.triangles[t]:
            assert any(k5.support(p) & k5.triangles[t] == {e} for p in maxima)
    assert all(len(k5.cover(tuple(t for t in family if e not in k5.triangles[t]))) == 3
               for e in k5.edges)
    first = {(0, 1), (0, 2)}
    second = {(0, 3), (0, 4)}
    left = [set(p) for p in maxima if not first & k5.support(p)]
    right = [set(p) for p in maxima if not second & k5.support(p)]
    assert left and right
    assert all(a != b for a, b in product(left, right))
    assert min(len(a - b) for a, b in product(left, right)) == 2
    p, q = ((1, 2, 3), (0, 3, 4)), ((0, 1, 2), (1, 3, 4))
    arcs = [(i, j) for (i, a), (j, b) in product(enumerate(q), enumerate(p))
            if k5.triangles[a] & k5.triangles[b]]
    assert arcs == [(0, 0), (1, 0), (1, 1)]
    cases["K5"]["nearest_exchange"] = {"P": p, "Q": q, "SCC_sizes": [1, 1],
                                       "nontrivial_arcs": [[1, 0]]}
    p, q = ((0, 1, 2), (0, 3, 4)), ((0, 1, 4), (0, 2, 3))
    third = ((0, 1, 3), (0, 2, 4))
    assert all(k5.triangles[a] & k5.triangles[b] for a, b in product(p, q))
    assert set(third) in [set(pack) for pack in maxima]
    assert not {(1, 2), (3, 4), (1, 4), (2, 3)} & k5.support(third)
    cases["K5"]["indivisible_but_bypassable"] = {"P": p, "Q": q, "SCC_sizes": [2],
                                               "joint_avoider": third}
    cases["K5"]["checks"] = {"double_avoidance": True, "prescribed_edges": True,
                             "triangle_deletion_rank_loss": 1, "edge_cover_loss": 1}
    return cases


if __name__ == "__main__":
    data = {"finite_checks": small_checks(), "examples": examples()}
    output = json.dumps(data, indent=2, sort_keys=True) + "\n"
    path = Path(__file__).with_name("certificates.json")
    if "--write" in sys.argv:
        path.write_text(output, encoding="utf-8")
    else:
        assert json.loads(path.read_text(encoding="utf-8")) == json.loads(output)
    print(data["finite_checks"])
    for name, case in data["examples"].items():
        print(name, case["parameters"], case["residual_parameters"], case["exact_selections"])
