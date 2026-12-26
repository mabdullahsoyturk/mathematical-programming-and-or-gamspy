"""Two commodities on shared arcs (optimization-examples/multicommodity_flow_pulp.ipynb)."""

import gamspy as gp

CAPACITY = {("1", "2"): 20, ("1", "3"): 15, ("2", "4"): 25, ("3", "4"): 20}
COST = {("1", "2"): (2, 3), ("1", "3"): (3, 2), ("2", "4"): (1, 2), ("3", "4"): (2, 1)}  # per commodity
DEMAND = {("1", "k1"): -10, ("1", "k2"): -5, ("4", "k1"): 10, ("4", "k2"): 5}  # negative: supply


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=["1", "2", "3", "4"], description="nodes")
    w = gp.Alias(m, "w", v)
    k = gp.Set(m, "k", records=["k1", "k2"], description="commodities")
    arc = gp.Set(m, "arc", domain=[v, v], records=list(CAPACITY))
    capacity = gp.Parameter(m, "capacity", domain=[v, v], records=[(*a, u) for a, u in CAPACITY.items()])
    cost = gp.Parameter(
        m,
        "cost",
        domain=[v, v, k],
        records=[(*a, name, c) for a, row in COST.items() for name, c in zip(["k1", "k2"], row)],
    )
    demand = gp.Parameter(m, "demand", domain=[v, k], records=[(*key, d) for key, d in DEMAND.items()])
    f = gp.Variable(m, "f", type="positive", domain=[v, v, k], description="flow")
    shared = gp.Equation(m, "shared", domain=[v, w])
    shared[arc[v, w]] = gp.Sum(k, f[v, w, k]) <= capacity[v, w]
    balance = gp.Equation(m, "balance", domain=[v, k])
    balance[v, k] = gp.Sum(arc[v, w], f[v, w, k]) - gp.Sum(arc[w, v], f[w, v, k]) == -demand[v, k]
    model = gp.Model(
        m,
        "multicommodity",
        equations=[shared, balance],
        problem="LP",
        sense="min",
        objective=gp.Sum([arc[v, w], k], cost[v, w, k] * f[v, w, k]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
