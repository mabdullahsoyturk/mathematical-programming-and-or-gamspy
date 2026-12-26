"""Diet of four foods with minimum contents, shared by two examples."""

import gamspy as gp

FOODS = ["green", "blue", "yellow", "red"]
COST = [1.25, 1.05, 0.85, 0.65]
CONTENT = {"iron": [6, 4, 5, 3], "vitaminB": [6, 5, 2, 6], "vitaminC": [7, 4, 5, 3], "vitaminD": [4, 9, 6, 2]}
NEED = {"iron": 20, "vitaminB": 25, "vitaminC": 30, "vitaminD": 15}


def diet(content, need, integer=False, total=None):
    """Cheapest diet; `total` optionally fixes the total amount."""
    m = gp.Container()
    f = gp.Set(m, "f", records=FOODS, description="foods")
    n = gp.Set(m, "n", records=list(need), description="nutrients")
    cost = gp.Parameter(m, "cost", domain=f, records=list(zip(FOODS, COST)))
    least = gp.Parameter(m, "least", domain=n, records=list(need.items()))
    a = gp.Parameter(
        m, "a", domain=[n, f], records=[(k, food, v) for k, row in content.items() for food, v in zip(FOODS, row)]
    )
    x = gp.Variable(m, "x", type="integer" if integer else "positive", domain=f, description="amount")
    enough = gp.Equation(m, "enough", domain=n)
    enough[n] = gp.Sum(f, a[n, f] * x[f]) >= least[n]
    equations = [enough]
    if total is not None:
        mass = gp.Equation(m, "mass")
        mass[...] = gp.Sum(f, x[f]) == total
        equations.append(mass)
    model = gp.Model(
        m,
        "diet",
        equations=equations,
        problem="MIP" if integer else "LP",
        sense="min",
        objective=gp.Sum(f, cost[f] * x[f]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0) if integer else None)
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value, x.toDict()
