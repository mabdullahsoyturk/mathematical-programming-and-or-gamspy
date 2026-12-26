"""Production over ten days with overtime (optimization-examples/production_overtime_pulp.ipynb).

Regular production has no capacity limit in the notebook, so the more expensive overtime is never used.
"""

from _production import plan

REGULAR = [10, 12, 14, 16, 18, 20, 22, 24, 26, 28]
OVERTIME = [16, 18, 20, 22, 24, 26, 28, 30, 32, 34]
DEMAND = [8, 6, 9, 7, 10, 5, 8, 6, 4, 7]


def solve():
    return {"objective": plan(REGULAR, DEMAND, holding=5, start=0, overtime=OVERTIME)}


if __name__ == "__main__":
    print(solve())
