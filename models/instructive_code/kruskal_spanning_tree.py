"""Minimum spanning tree of five nodes (instructive-code/networkx example - Kruskal's algorithm.ipynb).

The notebook calls networkx; here node a sends one unit of flow to every other node along the chosen edges.
"""

import gamspy as gp

DISTANCE = [[0, 4, 3, 6, 1], [0, 0, 8, 5, 4], [0, 0, 0, 2, 12], [0, 0, 0, 0, 11], [0, 0, 0, 0, 0]]


def solve():
    m = gp.Container()
    names = list("abcde")
    v = gp.Set(m, "v", records=names, description="nodes")
    w = gp.Alias(m, "w", v)
    lengths = [(a, b, DISTANCE[p][q]) for p, a in enumerate(names) for q, b in enumerate(names) if p < q]
    edge = gp.Set(m, "edge", domain=[v, v], records=[row[:2] for row in lengths])
    d = gp.Parameter(m, "d", domain=[v, v], records=lengths)
    x = gp.Variable(m, "x", type="binary", domain=[v, v], description="edge is in the tree")
    f = gp.Variable(m, "f", type="positive", domain=[v, v], description="flow from v to w")
    number = gp.Equation(m, "number")
    number[...] = gp.Sum(edge, x[edge]) == gp.Card(v) - 1
    capacity = gp.Equation(m, "capacity", domain=[v, w])
    capacity[edge[v, w]] = f[v, w] + f[w, v] <= (gp.Card(v) - 1) * x[v, w]
    receive = gp.Equation(m, "receive", domain=v)
    receive[v].where[gp.Ord(v) > 1] = (
        gp.Sum(w.where[edge[v, w] | edge[w, v]], f[w, v]) - gp.Sum(w.where[edge[v, w] | edge[w, v]], f[v, w]) == 1
    )
    model = gp.Model(
        m,
        "tree",
        equations=[number, capacity, receive],
        problem="MIP",
        sense="min",
        objective=gp.Sum(edge, d[edge] * x[edge]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "edges": sorted("".join(k) for k, v in x.toDict().items() if v > 0.5)}


if __name__ == "__main__":
    print(solve())
