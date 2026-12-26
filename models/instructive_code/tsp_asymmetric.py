"""Fifty random cities with a term that depends on the city number (instructive-code/TSP-Assymetric.ipynb).

The first model of the notebook asks for one edge per city. As both directions of an edge share a variable, its
solution is a minimum weight perfect matching ("objective"), and the check of the tour length fails in the notebook.
The second model asks for two edges per city and gives the shortest tour ("tour").
"""

import math
import random

import gamspy as gp
from _tour import shortest_tour

COUNT = 50


def distances():
    draw = random.Random(1)
    points = [(draw.randint(0, 100), draw.randint(0, 100)) for _ in range(COUNT)]
    return {
        (i, j): math.sqrt(sum((points[i][k] - points[j][k]) ** 2 + i for k in range(2)))
        for i in range(COUNT)
        for j in range(i)
    }


def matching(distance):
    m = gp.Container()
    i = gp.Set(m, "i", records=[str(k) for k in range(COUNT)], description="cities")
    j = gp.Alias(m, "j", i)
    edge = gp.Set(m, "edge", domain=[i, i], records=[(str(a), str(b)) for a, b in distance])
    d = gp.Parameter(m, "d", domain=[i, i], records=[(str(a), str(b), v) for (a, b), v in distance.items()])
    x = gp.Variable(m, "x", type="binary", domain=[i, i], description="edge is used")
    degree = gp.Equation(m, "degree", domain=i)
    degree[i] = gp.Sum(edge[i, j], x[i, j]) + gp.Sum(edge[j, i], x[j, i]) == 1
    model = gp.Model(
        m, "pairs", equations=[degree], problem="MIP", sense="min", objective=gp.Sum(edge, d[edge] * x[edge])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def solve():
    distance = distances()
    return {"objective": matching(distance), "tour": shortest_tour(distance, COUNT)[0]}


if __name__ == "__main__":
    print(solve())
