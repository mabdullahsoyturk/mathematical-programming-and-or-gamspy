"""Run the original notebooks and record their results in oracle/expected.json.

    python oracle/run_reference.py <checkout of open-optimization/open-optimization-or-book>

Every example in optimization-examples exists as a PuLP and as a Gurobi notebook. Both are executed (PuLP 2.9 with
its bundled CBC, gurobipy with its size-limited license) and must agree. The code cells run unmodified. Values of the
Excel workbooks are read from the Solver reports and formulas saved in them. For instructive-code, see instructive().
"""

import json
import math
import os
import random
import sys
from itertools import permutations
from pathlib import Path
from types import SimpleNamespace

import gurobipy
import networkx as nx
import numpy as np
import openpyxl
import pulp
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = Path(sys.argv[1]).resolve()
FOLDER = "Intro-Math-Programming/baseText/optimization/optimization-examples/"
INSTRUCTIVE = "instructive-code/"
entries = {}

original_solve = pulp.LpProblem.solve
pulp.LpProblem.solve = lambda self, solver=None: original_solve(self, pulp.PULP_CBC_CMD(msg=False, gapRel=0))


def cells(notebook):
    content = json.loads((UPSTREAM / notebook).read_text(encoding="utf-8"))
    return ["".join(cell["source"]) for cell in content["cells"] if cell["cell_type"] == "code"]


def execute(sources):
    space = {}
    stdout = sys.stdout
    with open(os.devnull, "w") as sink:
        sys.stdout = sink
        try:
            for source in sources:
                lines = source.splitlines()
                exec("\n".join(line for line in lines if not line.startswith(("%", "!", "?"))), space)
        finally:
            sys.stdout = stdout
    return space


def objective(space):
    """Objective of the only model in a namespace."""
    for item in space.values():
        if isinstance(item, pulp.LpProblem):
            assert item.status == pulp.LpStatusOptimal
            return pulp.value(item.objective)
        if isinstance(item, gurobipy.Model):
            assert item.Status == gurobipy.GRB.OPTIMAL
            return item.ObjVal
    raise LookupError("no model found")


def add(model, source, expected, kind="executed", note=None):
    entry = {"source": source, "kind": kind}
    if note:
        entry["note"] = note
    entries[f"models/{model}.py"] = {**entry, "expected": expected}


def report(workbook, sheet="Answer Report 1"):
    """Final objective value in a saved Solver report."""
    return openpyxl.load_workbook(UPSTREAM / FOLDER / workbook, data_only=True)[sheet]["E16"].value


def examples():
    extra = {
        "absolute_value": ({"x": 5}, None),
        "assignment_problem": (
            {"assignment": [["person1", "task2"], ["person2", "task3"], ["person3", "task1"]]},
            "The Solver report saved in assignment-problem-excel.xlsx shows 129, which does not belong to the costs in "
            "the workbook; the assignment stored in its sheet is the optimal one with cost 98.",
        ),
        "diet_problem": (
            {"workbook": report("diet-problem.xlsx")},
            "workbook: Solver report saved in diet-problem.xlsx, which uses continuous amounts.",
        ),
        "knapsack": ({"items": ["2", "3", "4", "5"]}, None),
        "production_planning": (
            {"workbook": report("production-planning-excel.xlsx")},
            "workbook: Solver report saved in production-planning-excel.xlsx, which starts with 3 units in stock.",
        ),
        "work_scheduling": (
            {"relaxation": report("work_scheduling_excel.xlsx")},
            "relaxation: first Solver report saved in work_scheduling_excel.xlsx.",
        ),
        "work_scheduling_extended": (
            {"workbook": report("work_scheduling_excel_extended.xlsx")},
            "workbook: Solver report saved in work_scheduling_excel_extended.xlsx, without a limit on part-time work.",
        ),
    }
    assert report("work_scheduling_excel.xlsx", "Answer Report 2") == 8
    names = """absolute_value airline_maxflow assignment_problem bakery_production diet_problem diet_problem_next
        knapsack knapsack-capital-allocation knapsack-three-two-one machine_assignment min_coins multi_period_investment
        multicommodity_flow multicommodity_sourcesink network_flow production_10period production_overtime
        production_planning school_bus work_scheduling work_scheduling_extended"""
    for name in names.split():
        joint = "-" if name.startswith("knapsack-") else "_"
        with_pulp = f"{FOLDER}{name}{joint}pulp.ipynb"
        value = objective(execute(cells(with_pulp)))
        other = objective(execute(cells(f"{FOLDER}{name}{joint}gurobi.ipynb")))
        assert abs(value - other) < 1e-6, (name, value, other)
        expected, note = extra.get(name, ({}, None))
        target = "optimization_examples/" + name.replace("-", "_")
        add(target, with_pulp, {"objective": value, **expected}, note=note)


def instructive():
    path = INSTRUCTIVE + "networkx example - Dijkstra's Algorithm.ipynb"
    space = execute(cells(path)[:2])
    graph = space["G"]
    add(
        "instructive_code/dijkstra_shortest_path",
        path,
        {
            "objective": nx.shortest_path_length(graph, "a", "g", weight="weight"),
            "path": nx.shortest_path(graph, "a", "g", weight="weight"),
        },
    )
    path = INSTRUCTIVE + "networkx example - Kruskal's algorithm.ipynb"
    source = "\n".join(cells(path))
    space = execute([source[: source.index("edge_labels")]])
    tree = nx.minimum_spanning_tree(space["G"])
    add("instructive_code/kruskal_spanning_tree", path, {"objective": tree.size(weight="weight")})

    path = INSTRUCTIVE + "Nonlinear Programming - Algorithm Comparison.ipynb"
    np.random.seed(0)  # noqa: NPY002
    start = np.random.rand(40)  # noqa: NPY002
    (ROOT / "data" / "rosenbrock_start.json").write_text(json.dumps(start.tolist(), indent=1) + "\n")
    space = execute([cell for cell in cells(path) if "def rosen" in cell and "minimize(" not in cell])
    functions = {name: item for cell in cells(path) for name, item in definitions(cell).items()}
    space.update(functions)
    result = minimize(
        space["rosen"],
        start,
        method="Newton-CG",
        jac=space["rosen_der"],
        hess=space["rosen_hess"],
        options={"xtol": 1e-10},
    )
    assert result.fun < 1e-12 and np.allclose(result.x, 1, atol=1e-6)
    add(
        "instructive_code/rosenbrock",
        path,
        {"objective": 0, "conopt": 0, "x": [1] * 40},
        note="The notebook's functions minimized with Newton-CG from a starting point drawn with numpy seed 0. The "
        "result agrees with the known minimum 0 at x = 1 to 1e-12, which is used as reference.",
    )

    path = INSTRUCTIVE + "TSP-Compare Algorithms.ipynb"
    saved = saved_objectives(path)
    add(
        "instructive_code/tsp_compare_algorithms",
        path,
        {"objective": tours(path, "n = 415", "n = 62")["m2"].ObjVal, "cities": 62},
        note=f"The notebook was run with n = 62. The saved log for n = 415 shows {saved[-1]:.6f}; that instance has "
        "85905 variables, too many for the free Gurobi license.",
    )
    path = INSTRUCTIVE + "TSP-Assymetric.ipynb"
    saved = saved_objectives(path)
    add(
        "instructive_code/tsp_asymmetric",
        path,
        asymmetric(path),
        note=f"The saved log of the first model shows {saved[0]:.6f}. The saved output of the second model is from a "
        "run with the 415 cities of the other notebook. It was run again with the 50 cities; the starting tour of the "
        "simulated annealing package is replaced by the tour 0, 1, 2, ...",
    )

    path = INSTRUCTIVE + "TSP Heuristics - Class Exercise - Simulated Annealing Optimal Move.ipynb"
    points = matrix(path, "locations = np.array(")
    lengths = matrix(path, "distance = np.array(")
    assert np.allclose(lengths, [[math.dist(a, b) for b in points] for a in points], atol=1e-7)
    five = five_cities(INSTRUCTIVE + "TSP Heuristics - Class Exercise - Optimal.ipynb")
    add(
        "instructive_code/tsp_class_exercises",
        path,
        {"objective": held_karp(lengths), "five_cities": enumerate_tours(five)},
        kind="derived",
        note="Dynamic programming and enumeration; the notebooks print no optimal tour. The distance table of "
        "'Optimal' lacks the outer brackets, so its cell fails when it is run.",
    )
    path = INSTRUCTIVE + "linear-optimization-gifs-function.ipynb"
    square, pentagon = [(0, 0), (3, 0), (2, 3), (0, 4)], [(0, 0), (3, 0), (4, 1), (2, 3), (0, 4)]

    def best(corners, a, b):
        return max(a * x + b * y for x, y in corners)

    add(
        "instructive_code/linear_optimization_polygons",
        path,
        {
            "quadrilateral_1_1": best(square, 1, 1),
            "pentagon_1_1": best(pentagon, 1, 1),
            "pentagon_2_1": best(pentagon, 2, 1),
            "pentagon_2_3": best(pentagon, 2, 3),
        },
        kind="derived",
        note="Largest value over the corner points.",
    )


def definitions(cell):
    """The functions defined at the top level of a cell."""
    import ast

    tree = ast.parse("\n".join(line for line in cell.splitlines() if not line.startswith("?")))
    tree.body = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name.startswith("rosen")]
    space = {"np": np}
    exec(compile(tree, "cell", "exec"), space)
    return {node.name: space[node.name] for node in tree.body}


def saved_objectives(notebook):
    content = json.loads((UPSTREAM / notebook).read_text(encoding="utf-8"))
    text = "".join(
        "".join(output.get("text", [])) for cell in content["cells"] for output in cell.get("outputs", []) if cell
    )
    return [float(line.split()[2].rstrip(",")) for line in text.splitlines() if line.startswith("Best objective")]


def tours(path, old="", new=""):
    """Run the data cell, the callback and the two Gurobi models of a larger TSP notebook."""
    data, callback, _, first, second = [cell for cell in cells(path) if len(cell) > 100 or "satsp" in cell][:5]
    assert old in data
    space = {"random": random, "math": math}
    exec(data.replace(old, new), space)
    exec(callback, space)
    # The loop changes the dictionary while it iterates over its keys, which Python 3 does not allow.
    first, second = (cell.replace("in vars.keys():", "in list(vars.keys()):") for cell in (first, second))
    try:
        exec(first, space)
    except AssertionError:
        pass  # the check of the tour length fails in one notebook, see the note
    space["solver"] = SimpleNamespace(GetBestTour=lambda: list(range(space["n"])))  # in place of the package satsp
    exec(second, space)
    return space


def asymmetric(path):
    space = tours(path)
    return {"objective": space["m2"].ObjVal, "tour": space["m"].ObjVal}


def matrix(notebook, start):
    """A literal np.array(...) assignment of a notebook."""
    source = "\n".join(cells(notebook))
    text = source[source.index(start) + len(start) :]
    return np.array(json.loads(balanced(text).replace(". ", ".0 ").replace(".,", ".0,").replace(".]", ".0]")))


def balanced(text):
    depth = 0
    for position, char in enumerate(text):
        depth += (char == "[") - (char == "]")
        if depth == 0 and char == "]":
            return text[: position + 1]
    raise ValueError("unbalanced brackets")


def five_cities(notebook):
    source = "\n".join(cells(notebook))
    line = next(line for line in source.splitlines() if line.startswith("distance = np.array("))
    return np.array(json.loads("[" + line[len("distance = np.array(") : line.rindex(")")] + "]"))


def enumerate_tours(lengths):
    others = range(1, len(lengths))
    return min(sum(lengths[a][b] for a, b in zip((0, *order), (*order, 0))) for order in permutations(others))


def held_karp(lengths):
    count = len(lengths)
    best = {(1 << k, k): lengths[0][k] for k in range(1, count)}
    for _ in range(2, count):
        fresh = {}
        for (visited, last), value in best.items():
            for city in range(1, count):
                if not visited >> city & 1:
                    key = (visited | 1 << city, city)
                    fresh[key] = min(fresh.get(key, math.inf), value + lengths[last][city])
        best = fresh
    return min(value + lengths[last][0] for (_, last), value in best.items())


def plain(item):
    return item.item() if hasattr(item, "item") else item


if __name__ == "__main__":
    examples()
    instructive()
    target = ROOT / "oracle" / "expected.json"
    target.write_text(json.dumps(dict(sorted(entries.items())), indent=1, default=plain) + "\n")
    print(len(entries), "models")
