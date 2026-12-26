"""Diet with calories and a fixed total mass (optimization-examples/diet_problem_next_pulp.ipynb)."""

from _diet import CONTENT, NEED, diet


def solve():
    content = {**CONTENT, "calories": [1000, 250, 850, 750]}
    cost, amounts = diet(content, {**NEED, "calories": 2000}, total=10)
    return {"objective": cost, "amounts": amounts}


if __name__ == "__main__":
    print(solve())
