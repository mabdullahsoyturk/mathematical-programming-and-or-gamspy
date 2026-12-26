"""Production and inventory over several days, shared by three examples."""

import gamspy as gp


def plan(regular, demand, holding, start, overtime=None):
    """Cheapest plan. Costs are per unit and day; overtime is an optional second source."""
    m = gp.Container()
    days = [f"day{k}" for k in range(1, len(demand) + 1)]
    t = gp.Set(m, "t", records=days, description="days")
    k = gp.Set(m, "k", records=["regular"] + (["overtime"] if overtime else []), description="kinds of production")
    costs = {"regular": regular, **({"overtime": overtime} if overtime else {})}
    cost = gp.Parameter(
        m, "cost", domain=[k, t], records=[(n, day, c) for n, row in costs.items() for day, c in zip(days, row)]
    )
    d = gp.Parameter(m, "d", domain=t, records=list(zip(days, demand)), description="demand")
    x = gp.Variable(m, "x", type="positive", domain=[k, t], description="production")
    s = gp.Variable(m, "s", type="positive", domain=t, description="inventory at the end of the day")
    balance = gp.Equation(m, "balance", domain=t)
    balance[t] = gp.Number(start).where[gp.Ord(t) == 1] + s[t.lag(1)] + gp.Sum(k, x[k, t]) == d[t] + s[t]
    model = gp.Model(
        m,
        "production",
        equations=[balance],
        problem="LP",
        sense="min",
        objective=gp.Sum([k, t], cost[k, t] * x[k, t]) + holding * gp.Sum(t, s[t]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value
