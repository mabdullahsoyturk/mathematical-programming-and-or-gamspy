"""Five items, 15 kg (optimization-examples/knapsack_pulp.ipynb)."""

from _knapsack import knapsack

WEIGHTS = {"1": 12, "2": 2, "3": 1, "4": 1, "5": 4}
VALUES = {"1": 4, "2": 2, "3": 2, "4": 1, "5": 10}


def solve():
    value, items = knapsack(VALUES, WEIGHTS, 15)
    return {"objective": value, "items": items}


if __name__ == "__main__":
    print(solve())
