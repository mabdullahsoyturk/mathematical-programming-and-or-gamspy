"""0-1 knapsack, shared by three examples."""

import gamspy as gp


def knapsack(values, weights, capacity):
    """values and weights are dictionaries over the items. Returns the total value and the selected items."""
    m = gp.Container()
    i = gp.Set(m, "i", records=list(values), description="items")
    v = gp.Parameter(m, "v", domain=i, records=list(values.items()))
    w = gp.Parameter(m, "w", domain=i, records=list(weights.items()))
    x = gp.Variable(m, "x", type="binary", domain=i, description="item is selected")
    limit = gp.Equation(m, "limit")
    limit[...] = gp.Sum(i, w[i] * x[i]) <= capacity
    model = gp.Model(m, "knapsack", equations=[limit], problem="MIP", sense="max", objective=gp.Sum(i, v[i] * x[i]))
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value, [item for item, level in x.toDict().items() if level > 0.5]
