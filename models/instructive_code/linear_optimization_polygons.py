"""Linear objectives over polygons (instructive-code/linear-optimization-gifs-function.ipynb and related notebooks).

The notebooks animate contour lines and simplex steps over polygons that are given by their corner points. The same
linear programs are written here with weights on the corner points.
"""

import gamspy as gp

QUADRILATERAL = [(0, 0), (3, 0), (2, 3), (0, 4)]
PENTAGON = [(0, 0), (3, 0), (4, 1), (2, 3), (0, 4)]
CASES = {  # corner points, objective
    "quadrilateral_1_1": (QUADRILATERAL, (1, 1)),
    "pentagon_1_1": (PENTAGON, (1, 1)),
    "pentagon_2_1": (PENTAGON, (2, 1)),
    "pentagon_2_3": (PENTAGON, (2, 3)),
}


def maximize(corners, objective):
    m = gp.Container()
    v = gp.Set(m, "v", records=[f"v{k}" for k in range(len(corners))], description="corner points")
    axis = gp.Set(m, "axis", records=["x1", "x2"])
    place = gp.Parameter(
        m,
        "place",
        domain=[v, axis],
        records=[(f"v{k}", a, c) for k, p in enumerate(corners) for a, c in zip(["x1", "x2"], p)],
    )
    c = gp.Parameter(m, "c", domain=axis, records=list(zip(["x1", "x2"], objective)))
    x = gp.Variable(m, "x", type="positive", domain=axis)
    weight = gp.Variable(m, "weight", type="positive", domain=v)
    convex = gp.Equation(m, "convex")
    convex[...] = gp.Sum(v, weight[v]) == 1
    inside = gp.Equation(m, "inside", domain=axis)
    inside[axis] = x[axis] == gp.Sum(v, place[v, axis] * weight[v])
    model = gp.Model(
        m, "polygon", equations=[convex, inside], problem="LP", sense="max", objective=gp.Sum(axis, c[axis] * x[axis])
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def solve():
    return {name: maximize(*case) for name, case in CASES.items()}


if __name__ == "__main__":
    print(solve())
