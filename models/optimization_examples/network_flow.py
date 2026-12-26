"""Two warehouses, two stores, capacitated arcs (optimization-examples/network_flow_pulp.ipynb)."""

import gamspy as gp

ARCS = {("W1", "S1"): (4, 15), ("W1", "S2"): (6, 10), ("W2", "S1"): (5, 20), ("W2", "S2"): (2, 20)}  # cost, capacity
SUPPLY = {"W1": 20, "W2": 30}
DEMAND = {"S1": 25, "S2": 25}


def solve():
    m = gp.Container()
    w = gp.Set(m, "w", records=list(SUPPLY), description="warehouses")
    s = gp.Set(m, "s", records=list(DEMAND), description="stores")
    cost = gp.Parameter(m, "cost", domain=[w, s], records=[(*a, v[0]) for a, v in ARCS.items()])
    capacity = gp.Parameter(m, "capacity", domain=[w, s], records=[(*a, v[1]) for a, v in ARCS.items()])
    supply = gp.Parameter(m, "supply", domain=w, records=list(SUPPLY.items()))
    demand = gp.Parameter(m, "demand", domain=s, records=list(DEMAND.items()))
    x = gp.Variable(m, "x", type="positive", domain=[w, s], description="units shipped")
    x.up[w, s] = capacity[w, s]
    ship = gp.Equation(m, "ship", domain=w)
    ship[w] = gp.Sum(s, x[w, s]) <= supply[w]
    receive = gp.Equation(m, "receive", domain=s)
    receive[s] = gp.Sum(w, x[w, s]) == demand[s]
    model = gp.Model(
        m, "flow", equations=[ship, receive], problem="LP", sense="min", objective=gp.Sum([w, s], cost[w, s] * x[w, s])
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
