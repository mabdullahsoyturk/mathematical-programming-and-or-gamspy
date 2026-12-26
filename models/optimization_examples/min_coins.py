"""Fewest coins that add up to 83 cents (optimization-examples/min_coins_pulp.ipynb)."""

import gamspy as gp

COINS = {"penny": 1, "nickel": 5, "dime": 10, "quarter": 25}


def solve():
    m = gp.Container()
    c = gp.Set(m, "c", records=list(COINS), description="coins")
    value = gp.Parameter(m, "value", domain=c, records=list(COINS.items()))
    x = gp.Variable(m, "x", type="integer", domain=c, description="number of coins")
    amount = gp.Equation(m, "amount")
    amount[...] = gp.Sum(c, value[c] * x[c]) == 83
    model = gp.Model(m, "change", equations=[amount], problem="MIP", sense="min", objective=gp.Sum(c, x[c]))
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "coins": x.toDict()}


if __name__ == "__main__":
    print(solve())
