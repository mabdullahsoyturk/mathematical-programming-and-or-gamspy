"""Shortest path from a to g (instructive-code/networkx example - Dijkstra's Algorithm.ipynb).

The notebook traces Dijkstra's algorithm on an undirected graph; here the path is a flow of one unit.
"""

import gamspy as gp

EDGES = {
    ("a", "b"): 2,
    ("a", "c"): 6,
    ("b", "d"): 5,
    ("c", "d"): 8,
    ("d", "e"): 10,
    ("d", "f"): 15,
    ("e", "f"): 6,
    ("e", "g"): 2,
    ("f", "g"): 6,
}


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=list("abcdefg"), description="nodes")
    w = gp.Alias(m, "w", v)
    arcs = {arc: d for (a, b), d in EDGES.items() for arc in ((a, b), (b, a))}
    arc = gp.Set(m, "arc", domain=[v, v], records=list(arcs))
    d = gp.Parameter(m, "d", domain=[v, v], records=[(*a, value) for a, value in arcs.items()])
    net = gp.Parameter(m, "net", domain=v, records=[("a", 1), ("g", -1)])
    x = gp.Variable(m, "x", type="binary", domain=[v, v], description="arc is on the path")
    balance = gp.Equation(m, "balance", domain=v)
    balance[v] = gp.Sum(arc[v, w], x[v, w]) - gp.Sum(arc[w, v], x[w, v]) == net[v]
    model = gp.Model(m, "path", equations=[balance], problem="MIP", sense="min", objective=gp.Sum(arc, d[arc] * x[arc]))
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    follow = {a: b for (a, b), level in x.toDict().items() if level > 0.5}
    path = ["a"]
    while path[-1] != "g":
        path.append(follow[path[-1]])
    return {"objective": model.objective_value, "path": path}


if __name__ == "__main__":
    print(solve())
