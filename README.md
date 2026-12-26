# Mathematical Programming and Operations Research in GAMSPy

GAMSPy translations of the code examples that accompany the open textbook
[Mathematical Programming and Operations Research](https://github.com/open-optimization/open-optimization-or-book) by
Robert Hildebrand and contributors: the PuLP and Gurobi notebooks and Excel models in `optimization-examples` and the
notebooks with optimization models in `instructive-code`.

Translated from `open-optimization/open-optimization-or-book` at commit `a232b2ce673fcb53fe476eb3892b6fab59587b92`.
Only the code of that repository, which has an MIT license, was used. The text and figures of the book have a
CC BY-SA 4.0 license; nothing was copied from them. This is an independent adaptation, not affiliated with the authors.

## Usage

```sh
uv sync
uv run gamspy install solver ipopt --use-uv
uv run python models/optimization_examples/diet_problem.py   # run one model
uv run pytest -n auto                                        # compare every model with its reference value
```

CPLEX and CONOPT come with GAMSPy; the second command adds IPOPT. `tsp_compare_algorithms` uses 62 of the 415
cities of the notebook by default; `solve(415)` builds
the original instance; repeated solves replace the callback of the notebook, and it did not finish within 25 minutes.

## How the translations are checked

Each model defines `solve()`, which returns its results. The test suite compares them with `oracle/expected.json`, which
was recorded by running the original notebooks:

```sh
uv run --group oracle python oracle/run_reference.py <checkout of open-optimization/open-optimization-or-book>
```

Every example in `optimization-examples` exists as a PuLP and as a Gurobi notebook. They describe the same model and share
one translation; the script runs both and checks that they agree. Where a workbook uses other data or continuous
variables, the model has a second result, compared with the Solver report saved in the workbook. Where a model has several
optimal solutions, only the objective is compared.

## Models

| Model | Description | Translated from | Reference value |
|---|---|---|---|
| [instructive_code/dijkstra_shortest_path](models/instructive_code/dijkstra_shortest_path.py) | Shortest path from a to g (instructive-code/networkx example - Dijkstra's Algorithm.ipynb). | `instructive-code/networkx example - Dijkstra's Algorithm.ipynb` | executed |
| [instructive_code/kruskal_spanning_tree](models/instructive_code/kruskal_spanning_tree.py) | Minimum spanning tree of five nodes (instructive-code/networkx example - Kruskal's algorithm.ipynb). | `instructive-code/networkx example - Kruskal's algorithm.ipynb` | executed |
| [instructive_code/linear_optimization_polygons](models/instructive_code/linear_optimization_polygons.py) | Linear objectives over polygons (instructive-code/linear-optimization-gifs-function.ipynb and related notebooks). | `instructive-code/linear-optimization-gifs-function.ipynb` | derived |
| [instructive_code/rosenbrock](models/instructive_code/rosenbrock.py) | The Rosenbrock function in 40 variables (instructive-code/Nonlinear Programming - Algorithm Comparison.ipynb). | `instructive-code/Nonlinear Programming - Algorithm Comparison.ipynb` | executed |
| [instructive_code/tsp_asymmetric](models/instructive_code/tsp_asymmetric.py) | Fifty random cities with a term that depends on the city number (instructive-code/TSP-Assymetric.ipynb). | `instructive-code/TSP-Assymetric.ipynb` | executed |
| [instructive_code/tsp_class_exercises](models/instructive_code/tsp_class_exercises.py) | The two instances of the TSP class exercises (instructive-code/TSP Heuristics - Class Exercise - *.ipynb). | `instructive-code/TSP Heuristics - Class Exercise - Simulated Annealing Optimal Move.ipynb` | derived |
| [instructive_code/tsp_compare_algorithms](models/instructive_code/tsp_compare_algorithms.py) | Travelling salesman problem with random cities (instructive-code/TSP-Compare Algorithms.ipynb). | `instructive-code/TSP-Compare Algorithms.ipynb` | executed |
| [optimization_examples/absolute_value](models/optimization_examples/absolute_value.py) | Point with the smallest total distance to given points (optimization-examples/absolute_value_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/absolute_value_pulp.ipynb` | executed |
| [optimization_examples/airline_maxflow](models/optimization_examples/airline_maxflow.py) | Passengers through a transfer network, a maximum flow (optimization-examples/airline_maxflow_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/airline_maxflow_pulp.ipynb` | executed |
| [optimization_examples/assignment_problem](models/optimization_examples/assignment_problem.py) | Three people, three tasks (optimization-examples/assignment_problem_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/assignment_problem_pulp.ipynb` | executed |
| [optimization_examples/bakery_production](models/optimization_examples/bakery_production.py) | Cakes, cookies and muffins with three resources (optimization-examples/bakery_production_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/bakery_production_pulp.ipynb` | executed |
| [optimization_examples/diet_problem](models/optimization_examples/diet_problem.py) | Cheapest diet of four foods (optimization-examples/diet_problem_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/diet_problem_pulp.ipynb` | executed |
| [optimization_examples/diet_problem_next](models/optimization_examples/diet_problem_next.py) | Diet with calories and a fixed total mass (optimization-examples/diet_problem_next_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/diet_problem_next_pulp.ipynb` | executed |
| [optimization_examples/knapsack](models/optimization_examples/knapsack.py) | Five items, 15 kg (optimization-examples/knapsack_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/knapsack_pulp.ipynb` | executed |
| [optimization_examples/knapsack_capital_allocation](models/optimization_examples/knapsack_capital_allocation.py) | Five projects, one budget (optimization-examples/knapsack-capital-allocation-pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/knapsack-capital-allocation-pulp.ipynb` | executed |
| [optimization_examples/knapsack_three_two_one](models/optimization_examples/knapsack_three_two_one.py) | Packing for a camping trip (optimization-examples/knapsack-three-two-one-pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/knapsack-three-two-one-pulp.ipynb` | executed |
| [optimization_examples/machine_assignment](models/optimization_examples/machine_assignment.py) | Four machines, four jobs (optimization-examples/machine_assignment_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/machine_assignment_pulp.ipynb` | executed |
| [optimization_examples/min_coins](models/optimization_examples/min_coins.py) | Fewest coins that add up to 83 cents (optimization-examples/min_coins_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/min_coins_pulp.ipynb` | executed |
| [optimization_examples/multi_period_investment](models/optimization_examples/multi_period_investment.py) | Investments whose payouts fund the next period (optimization-examples/multi_period_investment_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/multi_period_investment_pulp.ipynb` | executed |
| [optimization_examples/multicommodity_flow](models/optimization_examples/multicommodity_flow.py) | Two commodities on shared arcs (optimization-examples/multicommodity_flow_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/multicommodity_flow_pulp.ipynb` | executed |
| [optimization_examples/multicommodity_sourcesink](models/optimization_examples/multicommodity_sourcesink.py) | Two commodities with one source and sink each (optimization-examples/multicommodity_sourcesink_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/multicommodity_sourcesink_pulp.ipynb` | executed |
| [optimization_examples/network_flow](models/optimization_examples/network_flow.py) | Two warehouses, two stores, capacitated arcs (optimization-examples/network_flow_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/network_flow_pulp.ipynb` | executed |
| [optimization_examples/production_10period](models/optimization_examples/production_10period.py) | Production over ten days (optimization-examples/production_10period_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/production_10period_pulp.ipynb` | executed |
| [optimization_examples/production_overtime](models/optimization_examples/production_overtime.py) | Production over ten days with overtime (optimization-examples/production_overtime_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/production_overtime_pulp.ipynb` | executed |
| [optimization_examples/production_planning](models/optimization_examples/production_planning.py) | Production over two days (optimization-examples/production_planning_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/production_planning_pulp.ipynb` | executed |
| [optimization_examples/school_bus](models/optimization_examples/school_bus.py) | Five buses, five schools, fuel cost (optimization-examples/school_bus_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/school_bus_pulp.ipynb` | executed |
| [optimization_examples/work_scheduling](models/optimization_examples/work_scheduling.py) | Fewest workers with five-day shifts (optimization-examples/work_scheduling_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/work_scheduling_pulp.ipynb` | executed |
| [optimization_examples/work_scheduling_extended](models/optimization_examples/work_scheduling_extended.py) | Full-time and part-time workers (optimization-examples/work_scheduling_extended_pulp.ipynb). | `Intro-Math-Programming/baseText/optimization/optimization-examples/work_scheduling_extended_pulp.ipynb` | executed |

## Not translated

- `instructive-code/Gradient Descent Images.ipynb`: draws the steps of gradient descent on x² + y², no model.
- `instructive-code/linear optimization gif.ipynb` and `linear-optimization-Simplex-gifs-function.ipynb`: animations over
  the same polygons as `linear-optimization-gifs-function.ipynb`, which is translated.
- `instructive-code/loading CSV data.ipynb`, `Project - Load Data.ipynb`: data loading, no model; the files are not in
  the repository.
- The heuristics in the class exercises (edge swaps, simulated annealing), which are done by hand, and the simulated
  annealing package used in the two larger TSP notebooks. The models themselves are translated.
- `production-planning-data.xlsx`, `production_costs.xlsx`, `Family-Apartment_Preferences__12_.csv`: data without a model.
  The first two hold the data of `production_10period` and `production_overtime`.
- `baseText/code/python/intro_to_python_extended.ipynb`: an introduction to Python without optimization.

## Remarks on the notebooks

- `TSP-Assymetric.ipynb`: the distances are symmetric because both directions of an edge share one variable. Its first model
  asks for one edge per city, which gives a matching instead of a tour, and stops with an assertion error. The translation
  returns both the matching and the tour of the second model.
- The two larger TSP notebooks change a dictionary while iterating over its keys, which Python 3 rejects.
- `TSP Heuristics - Class Exercise - Optimal.ipynb`: the distance table lacks its outer brackets.
- `production_overtime`: regular production has no capacity limit, so overtime is never used.
- `assignment-problem-excel.xlsx`: the saved Solver report shows a cost of 129, but the costs in the sheet give 98.

## License

MIT, as the original code. The copyright notice is kept in [LICENSE](LICENSE).
