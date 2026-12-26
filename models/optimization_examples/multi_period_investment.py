"""Investments whose payouts fund the next period (optimization-examples/multi_period_investment_pulp.ipynb).

As in the notebook, cash that is not invested in a period is lost and only the last payouts count.
"""

import gamspy as gp

START = 50000
INVESTMENTS = {  # period, cost, payout
    "A": (1, 10000, 15000),
    "B": (1, 20000, 30000),
    "C": (1, 15000, 22000),
    "D": (2, 12000, 18000),
    "E": (2, 25000, 35000),
    "F": (2, 18000, 26000),
    "G": (3, 15000, 20000),
    "H": (3, 10000, 14000),
    "I": (3, 20000, 28000),
    "J": (4, 8000, 10000),
    "K": (4, 16000, 22000),
    "L": (4, 12000, 16000),
}


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=["1", "2", "3", "4"], description="periods")
    i = gp.Set(m, "i", records=list(INVESTMENTS), description="investments")
    offered = gp.Set(m, "offered", domain=[i, t], records=[(k, str(v[0])) for k, v in INVESTMENTS.items()])
    cost = gp.Parameter(m, "cost", domain=i, records=[(k, v[1]) for k, v in INVESTMENTS.items()])
    payout = gp.Parameter(m, "payout", domain=i, records=[(k, v[2]) for k, v in INVESTMENTS.items()])
    x = gp.Variable(m, "x", type="binary", domain=i, description="investment is made")
    budget = gp.Equation(m, "budget", domain=t)
    budget[t] = gp.Sum(offered[i, t], cost[i] * x[i]) <= gp.Number(START).where[gp.Ord(t) == 1] + gp.Sum(
        offered[i, t.lag(1)], payout[i] * x[i]
    )
    model = gp.Model(
        m,
        "investment",
        equations=[budget],
        problem="MIP",
        sense="max",
        objective=gp.Sum(offered[i, "4"], payout[i] * x[i]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
