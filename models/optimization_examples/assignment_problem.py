"""Three people, three tasks (optimization-examples/assignment_problem_pulp.ipynb)."""

from _assignment import assign

COST = [[45, 38, 60], [52, 41, 33], [27, 49, 56]]


def solve():
    cost, pairs = assign(COST, ["person1", "person2", "person3"], ["task1", "task2", "task3"])
    return {"objective": cost, "assignment": [list(pair) for pair in pairs]}


if __name__ == "__main__":
    print(solve())
