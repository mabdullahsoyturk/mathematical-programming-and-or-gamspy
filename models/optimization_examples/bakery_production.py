"""Cakes, cookies and muffins with three resources (optimization-examples/bakery_production_pulp.ipynb)."""

import gamspy as gp

PROFIT = {"cakes": 6, "cookies": 1.5, "muffins": 2.5}
STOCK = {"flour": 4800, "sugar": 2060, "baking": 480}
USE = {"flour": [500, 100, 200], "sugar": [200, 50, 80], "baking": [60, 10, 20]}


def solve():
    m = gp.Container()
    j = gp.Set(m, "j", records=list(PROFIT), description="products")
    r = gp.Set(m, "r", records=list(STOCK), description="resources")
    profit = gp.Parameter(m, "profit", domain=j, records=list(PROFIT.items()))
    stock = gp.Parameter(m, "stock", domain=r, records=list(STOCK.items()))
    use = gp.Parameter(
        m,
        "use",
        domain=[r, j],
        records=[(name, product, v) for name, row in USE.items() for product, v in zip(PROFIT, row)],
    )
    x = gp.Variable(m, "x", type="integer", domain=j, description="quantity")
    limit = gp.Equation(m, "limit", domain=r)
    limit[r] = gp.Sum(j, use[r, j] * x[j]) <= stock[r]
    model = gp.Model(m, "bakery", equations=[limit], problem="MIP", sense="max", objective=gp.Sum(j, profit[j] * x[j]))
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
