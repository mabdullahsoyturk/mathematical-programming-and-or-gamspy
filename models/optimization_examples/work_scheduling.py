"""Fewest workers with five-day shifts (optimization-examples/work_scheduling_pulp.ipynb).

The first Solver report of work_scheduling_excel.xlsx is for the relaxation.
"""

from _shifts import staff


def solve():
    return {"objective": staff(), "relaxation": staff(relaxed=True)}


if __name__ == "__main__":
    print(solve())
