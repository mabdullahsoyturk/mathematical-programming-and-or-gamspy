"""Linear assignment problem, shared by three examples."""

import gamspy as gp


def assign(cost, rows, columns):
    """Cheapest assignment; cost is a matrix. Returns the total cost and the chosen pairs."""
    m = gp.Container()
    i = gp.Set(m, "i", records=rows)
    j = gp.Set(m, "j", records=columns)
    table = [(a, b, cost[p][q]) for p, a in enumerate(rows) for q, b in enumerate(columns)]
    c = gp.Parameter(m, "c", domain=[i, j], records=table)
    x = gp.Variable(m, "x", type="binary", domain=[i, j], description="i is assigned to j")
    row = gp.Equation(m, "row", domain=i)
    row[i] = gp.Sum(j, x[i, j]) == 1
    column = gp.Equation(m, "column", domain=j)
    column[j] = gp.Sum(i, x[i, j]) == 1
    model = gp.Model(
        m,
        "assignment",
        equations=[row, column],
        problem="MIP",
        sense="min",
        objective=gp.Sum([i, j], c[i, j] * x[i, j]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value, [pair for pair, level in x.toDict().items() if level > 0.5]
