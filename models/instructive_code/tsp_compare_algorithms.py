"""Travelling salesman problem with random cities (instructive-code/TSP-Compare Algorithms.ipynb).

The points come from Python's random module with seed 1, as in the notebook. The notebook uses 415 cities, for which
Gurobi took seven minutes; solve() uses 62, which keeps the test short and fits the free Gurobi license that provides
the reference value. solve(415) builds the original instance, but it did not finish within 25 minutes. The notebook
also runs a simulated annealing package and uses its tour as a starting solution; only the exact model is translated.
"""

import math
import random

from _tour import shortest_tour


def solve(count=62):
    draw = random.Random(1)
    points = [(draw.randint(0, 100), draw.randint(0, 100)) for _ in range(count)]
    distance = {(i, j): math.dist(points[i], points[j]) for i in range(count) for j in range(i)}
    length, tour = shortest_tour(distance, count, neighbors=8)
    return {"objective": length, "cities": len(tour)}


if __name__ == "__main__":
    print(solve())
