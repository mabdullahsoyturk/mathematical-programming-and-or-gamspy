"""Five projects, one budget (optimization-examples/knapsack-capital-allocation-pulp.ipynb)."""

from _knapsack import knapsack

INVESTMENT = {"A": 20000, "B": 30000, "C": 50000, "D": 10000, "E": 40000}
RETURN = {"A": 30000, "B": 40000, "C": 75000, "D": 15000, "E": 60000}


def solve():
    value, _ = knapsack(RETURN, INVESTMENT, 100000)
    return {"objective": value}


if __name__ == "__main__":
    print(solve())
