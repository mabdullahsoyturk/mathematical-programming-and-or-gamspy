"""Cheapest diet of four foods (optimization-examples/diet_problem_pulp.ipynb).

The notebook uses integer amounts, the workbook diet-problem.xlsx continuous ones.
"""

from _diet import CONTENT, NEED, diet


def solve():
    cost, amounts = diet(CONTENT, NEED, integer=True)
    continuous, _ = diet(CONTENT, NEED)
    return {"objective": cost, "amounts": amounts, "workbook": continuous}


if __name__ == "__main__":
    print(solve())
