"""The Rosenbrock function in 40 variables (instructive-code/Nonlinear Programming - Algorithm Comparison.ipynb).

The notebook compares Nelder-Mead, BFGS and Newton-CG from random starting points without a seed; one point is
stored in data/rosenbrock_start.json. Here the function is minimized with the NLP solvers IPOPT and CONOPT. The minimum
is 0, with all variables equal to 1.
"""

import json
from pathlib import Path

import gamspy as gp

START = json.loads((Path(__file__).parents[2] / "data" / "rosenbrock_start.json").read_text())


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"i{k}" for k in range(1, len(START) + 1)], description="variables")
    start = gp.Parameter(m, "start", domain=i, records=[(f"i{k}", v) for k, v in enumerate(START, 1)])
    x = gp.Variable(m, "x", domain=i)
    rosen = gp.Sum(
        i.where[gp.Ord(i) < gp.Card(i)], 100 * gp.math.sqr(x[i.lead(1)] - gp.math.sqr(x[i])) + gp.math.sqr(1 - x[i])
    )
    model = gp.Model(m, "rosenbrock", problem="NLP", sense="min", objective=rosen)
    values = {}
    for solver in ("IPOPT", "CONOPT"):
        x.l[i] = start[i]
        model.solve(solver=solver)
        assert model.status in (gp.ModelStatus.OptimalLocal, gp.ModelStatus.OptimalGlobal)
        values[solver] = (model.objective_value, x.toDict())
    return {"objective": values["IPOPT"][0], "conopt": values["CONOPT"][0], "x": list(values["IPOPT"][1].values())}


if __name__ == "__main__":
    print(solve())
