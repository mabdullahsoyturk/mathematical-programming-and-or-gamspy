"""Weekly staffing of a restaurant, shared by two examples."""

import gamspy as gp

NEED = [6, 4, 5, 4, 3, 7, 7]


def staff(full_cost=1, part_cost=None, part_limit=None, relaxed=False):
    """Full-time workers work five days in a row, part-time workers (if part_cost is given) two."""
    m = gp.Container()
    t = gp.Set(m, "t", records=["mon", "tue", "wed", "thu", "fri", "sat", "sun"], description="days")
    s = gp.Alias(m, "s", t)
    need = gp.Parameter(m, "need", domain=t, records=list(zip(t.toList(), NEED)))
    ago = gp.Parameter(m, "ago", domain=[s, t], description="days between the first working day s and day t")
    ago[s, t] = gp.math.mod(gp.Ord(t) - gp.Ord(s) + 7, 7)
    x = gp.Variable(m, "x", type="integer", domain=t, description="full-time workers starting on day t")
    y = gp.Variable(m, "y", type="integer", domain=t, description="part-time workers starting on day t")
    enough = gp.Equation(m, "enough", domain=t)
    enough[t] = gp.Sum(s.where[ago[s, t] < 5], x[s]) + gp.Sum(s.where[ago[s, t] < 2], y[s]) >= need[t]
    equations = [enough]
    if part_cost is None:
        y.fx[t] = 0
    if part_limit is not None:
        few = gp.Equation(m, "few")
        few[...] = gp.Sum(t, y[t]) <= part_limit
        equations.append(few)
    model = gp.Model(
        m,
        "staffing",
        equations=equations,
        problem="RMIP" if relaxed else "MIP",
        sense="min",
        objective=gp.Sum(t, full_cost * x[t] + (part_cost or 0) * y[t]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value
