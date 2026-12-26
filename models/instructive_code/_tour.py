"""Shortest tour on an undirected graph with subtour elimination constraints added on demand.

The original notebooks add the constraints in a Gurobi callback. Here the model is solved repeatedly: first the
relaxation, cut off by components, minimum cuts and 2-matching inequalities, then the integer program, cut off by its
subtours.

Large instances start with the edges between near neighbors. Reduced costs decide which other edges are needed: all
with a negative one while the relaxation is solved, and all that are not above the gap between the tour and the
relaxation afterwards. The final tour is therefore optimal for the complete graph.
"""

from collections import defaultdict

import gamspy as gp
import numpy as np


def shortest_tour(distance, count, neighbors=None):
    """distance maps (i, j) with i > j to a length; returns the length of the shortest tour and the tour."""
    lengths = np.full((count, count), np.inf)
    for (a, b), value in distance.items():
        lengths[a, b] = value
    m = gp.Container()
    i = gp.Set(m, "i", records=[str(k) for k in range(count)], description="cities")
    j = gp.Alias(m, "j", i)
    edge = gp.Set(m, "edge", domain=[i, i], description="edges in use")
    d = gp.Parameter(m, "d", domain=[i, i], description="length")
    s = gp.Set(m, "s", records=[f"s{k}" for k in range(5000)], description="subtour constraints")
    active = gp.Set(m, "active", domain=s)
    inside = gp.Set(m, "inside", domain=[s, i], description="cities of a subset")
    tooth = gp.Set(m, "tooth", domain=[s, i, i], description="edges that leave the subset of a 2-matching inequality")
    limit = gp.Parameter(m, "limit", domain=s, description="most edges allowed")
    x = gp.Variable(m, "x", type="binary", domain=[i, i], description="edge is used")

    degree = gp.Equation(m, "degree", domain=i)
    degree[i] = gp.Sum(edge[i, j], x[i, j]) + gp.Sum(edge[j, i], x[j, i]) == 2
    subtour = gp.Equation(m, "subtour", domain=s)
    subtour[active[s]] = (
        gp.Sum(edge[i, j].where[inside[s, i] & inside[s, j]], x[i, j]) + gp.Sum(tooth[s, i, j], x[i, j]) <= limit[s]
    )
    total = gp.Sum(edge, d[edge] * x[edge])
    edges, subsets = set(), []

    def add_edges(pairs):
        fresh = {(int(a), int(b)) for a, b in pairs} - edges
        edges.update(fresh)
        edge.setRecords([(str(a), str(b)) for a, b in sorted(edges)])
        d.setRecords([(str(a), str(b), lengths[a, b]) for a, b in sorted(edges)])
        return bool(fresh)

    def add_subsets(groups):
        """Add constraints given as pairs (subset, teeth); a subtour constraint has no teeth."""
        fresh = [group for group in dict.fromkeys(groups) if group not in subsets]
        subsets.extend(fresh)
        names = [(f"s{k}", *group) for k, group in enumerate(subsets)]
        active.setRecords([name for name, _, _ in names])
        limit.setRecords([(name, len(group) + (len(teeth) - 1) // 2) for name, group, teeth in names])
        inside.setRecords([(name, str(city)) for name, group, _ in names for city in group])
        tooth.setRecords([(name, str(a), str(b)) for name, _, teeth in names for a, b in teeth])
        return bool(fresh)

    def solve_model(problem, gap=0):
        equations = [degree, subtour] if subsets else [degree]
        model = gp.Model(m, "tour", equations=equations, problem=problem, sense="min", objective=total)
        model.solve(options=gp.Options(relative_optimality_gap=gap, threads=4))
        proven = gp.ModelStatus.Integer if gap else gp.ModelStatus.OptimalGlobal
        assert model.status in (proven, gp.ModelStatus.OptimalGlobal)
        used = x.records[x.records["level"] > 1e-6]
        return model.objective_value, {
            (int(a), int(b)): level for a, b, level in zip(used.iloc[:, 0], used.iloc[:, 1], used["level"])
        }

    def reduced_costs():
        dual = {int(name): value for name, value in zip(degree.records.iloc[:, 0], degree.records["marginal"])}
        price = np.array([dual[k] for k in range(count)])
        costs = lengths - price[:, None] - price[None, :]
        if subsets:
            for name, value in zip(subtour.records.iloc[:, 0], subtour.records["marginal"]):
                if value:
                    group = np.array(sorted(subsets[int(name[1:])][0]))
                    costs[np.ix_(group, group)] -= value
        return costs

    if neighbors is None:
        add_edges(distance)
    else:
        both = np.minimum(lengths, lengths.T)
        nearest = np.argsort(both, axis=1, kind="stable")[:, :neighbors]
        add_edges((max(a, b), min(a, b)) for a in range(count) for b in nearest[a])

    previous = -np.inf
    while True:
        bound, values = solve_model("RMIP")
        costs = reduced_costs()
        if add_edges(np.argwhere(costs < -1e-7)):
            continue
        cuts = small_components(values, count) or violated_cuts(values, count)
        if not cuts and bound > previous * (1 + 1e-5):  # stop when these cuts no longer help
            cuts, previous = matching_cuts(values), bound
        if not add_subsets(cuts):
            break
    gap = 0.001  # rough solutions are enough to find most subtours
    while True:
        length, values = solve_model("MIP", gap)
        if add_subsets(small_components(values, count)):
            continue
        if gap:
            gap = 0
            continue
        if not add_edges(np.argwhere(costs <= length - bound + 1e-7)):
            return length, walk(values)


def small_components(values, count):
    """Components with at most half of the cities, if the graph is not connected."""
    parts = components(values, count)
    return [(frozenset(part), ()) for part in parts if len(part) <= count / 2] if len(parts) > 1 else []


def components(values, count):
    neighbors = defaultdict(list)
    for a, b in values:
        neighbors[a].append(b)
        neighbors[b].append(a)
    left, parts = set(range(count)), []
    while left:
        part, stack = set(), [left.pop()]
        while stack:
            city = stack.pop()
            part.add(city)
            fresh = [other for other in neighbors[city] if other in left]
            left.difference_update(fresh)
            stack.extend(fresh)
        parts.append(part)
    return parts


def violated_cuts(values, count):
    """Subsets with a cut below 2, from the phases of the Stoer-Wagner minimum cut algorithm."""
    weight = [defaultdict(float) for _ in range(count)]
    for (a, b), level in values.items():
        weight[a][b] += level
        weight[b][a] += level
    merged = {city: {city} for city in range(count)}
    found = []
    while len(merged) > 1:
        reach, order = {city: 0.0 for city in merged}, []
        while reach:
            city = max(reach, key=reach.get)
            cut = reach.pop(city)
            order.append(city)
            for other, level in weight[city].items():
                if other in reach:
                    reach[other] += level
        last, before = order[-1], order[-2]
        if cut < 2 - 1e-6:
            group = merged[last]
            found.append((frozenset(group if len(group) <= count / 2 else set(range(count)) - group), ()))
        merged[before] |= merged.pop(last)
        for other, level in weight[last].items():
            weight[other].pop(last, None)
            if other != before:
                weight[before][other] += level
                weight[other][before] += level
        weight[last].clear()
    return found


def matching_cuts(values):
    """2-matching inequalities x(E(S)) + x(T) <= |S| + (|T| - 1) / 2 for the odd components of the fractional edges."""
    fractional = {pair for pair, level in values.items() if 1e-6 < level < 1 - 1e-6}
    cities = {city for pair in fractional for city in pair}
    label = {city: k for k, city in enumerate(cities)}
    parts = components([(label[a], label[b]) for a, b in fractional], len(cities))
    names = {k: city for city, k in label.items()}
    found = []
    for part in parts:
        handle = {names[k] for k in part}
        while True:
            teeth = [pair for pair in values if pair not in fractional and (pair[0] in handle) != (pair[1] in handle)]
            outside = [b if a in handle else a for a, b in teeth]
            shared = {city for city in outside if outside.count(city) > 1}
            if not shared:
                break
            handle |= shared
        level = sum(v for (a, b), v in values.items() if a in handle and b in handle) + len(teeth)
        if len(teeth) % 2 and len(teeth) > 1 and level > len(handle) + (len(teeth) - 1) // 2 + 1e-6:
            found.append((frozenset(handle), tuple(sorted(teeth))))
    return found


def walk(values):
    neighbors = defaultdict(list)
    for a, b in values:
        neighbors[a].append(b)
        neighbors[b].append(a)
    tour, previous = [0], None
    while True:
        city = next(other for other in neighbors[tour[-1]] if other != previous)
        if city == 0:
            return tour
        previous = tour[-1]
        tour.append(city)
