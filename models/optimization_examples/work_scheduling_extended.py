"""Full-time and part-time workers (optimization-examples/work_scheduling_extended_pulp.ipynb).

The notebook allows two part-time workers, the workbook work_scheduling_excel_extended.xlsx any number.
"""

from _shifts import staff


def solve():
    return {"objective": staff(5, 2, part_limit=2), "workbook": staff(5, 2)}


if __name__ == "__main__":
    print(solve())
