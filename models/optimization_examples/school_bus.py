"""Five buses, five schools, fuel cost (optimization-examples/school_bus_pulp.ipynb)."""

from _assignment import assign

COST = [
    [50, 80, 60, 90, 100],
    [60, 85, 55, 70, 110],
    [75, 65, 50, 85, 90],
    [70, 90, 55, 80, 95],
    [80, 70, 60, 75, 85],
]


def solve():
    cost, _ = assign(COST, [f"bus{k}" for k in range(1, 6)], [f"school{k}" for k in "ABCDE"])
    return {"objective": cost}


if __name__ == "__main__":
    print(solve())
