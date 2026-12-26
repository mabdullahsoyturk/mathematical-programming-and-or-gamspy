"""Production over two days (optimization-examples/production_planning_pulp.ipynb).

The workbook production-planning-excel.xlsx solves the same model with 3 units in stock at the start.
"""

from _production import plan


def solve():
    cost = plan([10, 16], [10, 4], holding=5, start=0)
    return {"objective": cost, "workbook": plan([10, 16], [10, 4], holding=5, start=3)}


if __name__ == "__main__":
    print(solve())
