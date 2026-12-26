"""Two commodities with one source and sink each (optimization-examples/multicommodity_sourcesink_pulp.ipynb).

The variables are the fractions of the demand of a commodity on an arc.
"""

import gamspy as gp

ARCS = {("1", "2"): (10, 1), ("1", "3"): (8, 2), ("2", "3"): (4, 1), ("2", "4"): (7, 3), ("3", "4"): (9, 1)}
COMMODITIES = {"k1": ("1", "4", 10), "k2": ("1", "4", 5)}  # source, sink, demand


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=["1", "2", "3", "4"], description="nodes")
    w = gp.Alias(m, "w", v)
    k = gp.Set(m, "k", records=list(COMMODITIES), description="commodities")
    arc = gp.Set(m, "arc", domain=[v, v], records=list(ARCS))
    capacity = gp.Parameter(m, "capacity", domain=[v, v], records=[(*a, data[0]) for a, data in ARCS.items()])
    cost = gp.Parameter(m, "cost", domain=[v, v], records=[(*a, data[1]) for a, data in ARCS.items()])
    demand = gp.Parameter(m, "demand", domain=k, records=[(name, data[2]) for name, data in COMMODITIES.items()])
    net = gp.Parameter(m, "net", domain=[v, k], description="1 at the source, -1 at the sink")
    for name, (source, sink, _) in COMMODITIES.items():
        net[source, name], net[sink, name] = 1, -1
    f = gp.Variable(m, "f", type="positive", domain=[k, v, v], description="fraction of commodity k on the arc")
    f.up[k, arc] = 1
    shared = gp.Equation(m, "shared", domain=[v, w])
    shared[arc[v, w]] = gp.Sum(k, demand[k] * f[k, v, w]) <= capacity[v, w]
    balance = gp.Equation(m, "balance", domain=[k, v])
    balance[k, v] = gp.Sum(arc[v, w], f[k, v, w]) - gp.Sum(arc[w, v], f[k, w, v]) == net[v, k]
    model = gp.Model(
        m,
        "sourcesink",
        equations=[shared, balance],
        problem="LP",
        sense="min",
        objective=gp.Sum([k, arc[v, w]], cost[v, w] * demand[k] * f[k, v, w]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
