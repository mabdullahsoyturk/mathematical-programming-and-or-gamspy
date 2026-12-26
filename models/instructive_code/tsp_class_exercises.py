"""The two instances of the TSP class exercises (instructive-code/TSP Heuristics - Class Exercise - *.ipynb).

The notebooks let students improve a tour by hand with edge swaps and with simulated annealing; the optimal tours
are computed here. Five cities come from "Optimal", 13 cities from the two "Simulated Annealing" notebooks.
"""

import math

from _tour import shortest_tour

FIVE = [[0, 8, 4, 8, 11], [8, 0, 5, 6, 3], [4, 5, 0, 4, 7], [8, 6, 4, 0, 6], [11, 3, 7, 6, 0]]
THIRTEEN = [
    (88, 79),
    (78, 10),
    (89, 73),
    (86, 1),
    (75, 61),
    (50, 47),
    (30, 23),
    (11, 40),
    (40, 8),
    (2, 17),
    (62, 45),
    (42, 97),
    (65, 31),
]


def solve():
    five, _ = shortest_tour({(i, j): FIVE[i][j] for i in range(5) for j in range(i)}, 5)
    thirteen, _ = shortest_tour({(i, j): math.dist(THIRTEEN[i], THIRTEEN[j]) for i in range(13) for j in range(i)}, 13)
    return {"objective": thirteen, "five_cities": five}


if __name__ == "__main__":
    print(solve())
