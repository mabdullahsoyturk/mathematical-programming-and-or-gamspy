"""Point with the smallest total distance to given points (optimization-examples/absolute_value_pulp.ipynb).

The absolute values are linearised with one variable per point; the solution is the median.
"""

import gamspy as gp

POINTS = [2, 5, 9]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"p{k}" for k in range(len(POINTS))], description="points")
    p = gp.Parameter(m, "p", domain=i, records=[(f"p{k}", v) for k, v in enumerate(POINTS)])
    x = gp.Variable(m, "x", description="chosen point")
    z = gp.Variable(m, "z", type="positive", domain=i, description="distance to point i")
    above = gp.Equation(m, "above", domain=i)
    above[i] = x - p[i] <= z[i]
    below = gp.Equation(m, "below", domain=i)
    below[i] = p[i] - x <= z[i]
    model = gp.Model(m, "median", equations=[above, below], problem="LP", sense="min", objective=gp.Sum(i, z[i]))
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": float(x.toValue())}


if __name__ == "__main__":
    print(solve())
