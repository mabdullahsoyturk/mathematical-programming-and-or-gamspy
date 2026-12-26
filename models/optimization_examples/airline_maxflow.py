"""Passengers through a transfer network, a maximum flow (optimization-examples/airline_maxflow_pulp.ipynb)."""

import gamspy as gp

CAPACITY = {
    ("s", "a"): 4,
    ("s", "b"): 2,
    ("s", "c"): 8,
    ("a", "c"): 5,
    ("a", "d"): 2,
    ("b", "c"): 6,
    ("b", "e"): 9,
    ("c", "d"): 1,
    ("c", "e"): 3,
    ("c", "t"): 4,
    ("d", "e"): 7,
    ("e", "t"): 5,
}


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=["s", "a", "b", "c", "d", "e", "t"], description="airports")
    w = gp.Alias(m, "w", v)
    inner = gp.Set(m, "inner", domain=v, records=["a", "b", "c", "d", "e"])
    arc = gp.Set(m, "arc", domain=[v, v], records=list(CAPACITY))
    u = gp.Parameter(m, "u", domain=[v, v], records=[(*key, value) for key, value in CAPACITY.items()])
    x = gp.Variable(m, "x", type="positive", domain=[v, v], description="flow")
    x.up[arc] = u[arc]
    balance = gp.Equation(m, "balance", domain=v)
    balance[inner[v]] = gp.Sum(arc[v, w], x[v, w]) == gp.Sum(arc[w, v], x[w, v])
    model = gp.Model(
        m, "maxflow", equations=[balance], problem="LP", sense="max", objective=gp.Sum(arc["s", w], x["s", w])
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
