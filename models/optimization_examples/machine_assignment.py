"""Four machines, four jobs (optimization-examples/machine_assignment_pulp.ipynb)."""

from _assignment import assign

COST = [[9, 2, 7, 8], [6, 4, 3, 7], [5, 8, 1, 8], [7, 6, 9, 4]]


def solve():
    cost, _ = assign(COST, [f"machine{k}" for k in range(4)], [f"job{k}" for k in range(4)])
    return {"objective": cost}


if __name__ == "__main__":
    print(solve())
