"""Packing for a camping trip (optimization-examples/knapsack-three-two-one-pulp.ipynb)."""

from _knapsack import knapsack

WEIGHTS = {"A": 4, "B": 2, "C": 3, "D": 1, "E": 5, "F": 1, "G": 4, "H": 0.5}
VALUES = {"A": 10, "B": 9, "C": 8, "D": 7, "E": 9, "F": 6, "G": 5, "H": 7}


def solve():
    value, items = knapsack(VALUES, WEIGHTS, 20)
    return {"objective": value, "items": items}


if __name__ == "__main__":
    print(solve())
