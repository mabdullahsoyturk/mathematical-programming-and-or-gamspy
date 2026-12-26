"""Production over ten days (optimization-examples/production_10period_pulp.ipynb)."""

from _production import plan

COST = [10, 12, 14, 16, 18, 20, 22, 24, 26, 28]
DEMAND = [8, 6, 9, 7, 10, 5, 8, 6, 4, 7]


def solve():
    return {"objective": plan(COST, DEMAND, holding=5, start=5)}


if __name__ == "__main__":
    print(solve())
