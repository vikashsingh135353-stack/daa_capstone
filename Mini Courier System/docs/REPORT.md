# Mini-Courier Planner – Report

## Phase 1 – Problem Design & Planning
**Problem.** A courier must deliver parcels from a depot over a road network. A van has limited capacity, so parcels are delivered in several trips. We need (a) an urgency order, (b) the best set of parcels per trip, (c) shortest paths, (d) a good visiting order.

**Data design**
| Item | Fields |
|---|---|
| Parcel | id, destination node, weight (kg), priority 1-10, deadline (h) |
| Value | `priority*10 + max(0, 24 − deadline)` (urgent + important = worth more) |
| Graph | undirected weighted graph, adjacency list `{u: [(v, km)]}`, one depot node |

**Algorithm selection & pipeline**
```
parcels.csv ─► Merge Sort (deadline, -priority, weight)
            ─► 0/1 Knapsack DP (capacity) ─► parcels for trip k
            ─► group by destination ─► Dijkstra between stops
            ─► Nearest-Neighbour TSP ─► route, return to depot
            └─ repeat on leftover parcels until none remain
```
| Task | Algorithm | Why | Complexity |
|---|---|---|---|
| Prioritise | Merge sort | O(n log n) worst case, stable | O(n log n) / O(n) |
| Packing | 0/1 knapsack DP | each parcel is taken whole or not; greedy is not optimal | O(nW) / O(nW) (O(W) value-only) |
| Shortest path | Dijkstra + min-heap | non-negative road lengths | O((V+E) log V) |
| Route order | Nearest-neighbour | TSP is NP-hard; greedy approximation is fast | O(k·(V+E) log V) for k stops |

## Phase 2 – Prioritisation & Box Filling
Sorted output (earliest deadline first, ties by higher priority) and the knapsack result are in `outputs/sample_run_output.txt`. For capacity 25 kg the DP picks P05, P12, P01, P10, P03, P07 (23 kg, value 626). The DP table is `dp[i][w]` = best value using first *i* parcels with *w* kg; chosen parcels are recovered by backtracking (`dp[i][w] != dp[i-1][w]` ⇒ parcel *i* taken). Verified against brute force in the tests.

## Phase 3 – Route Maker & Graph Processing
The 11-node city graph (`data/city_graph.json`) is stored as an adjacency list. Dijkstra gives true shortest distances (e.g. Depot→A = 3 via B, not the direct 4). Nearest-neighbour repeatedly uses Dijkstra from the current stop to move to the closest unvisited stop, then returns to the depot.

| Trip | Parcels | Load | Stop order | Distance |
|---|---|---|---|---|
| 1 | P05,P12,P01,P10,P03,P07 | 23 kg | A→C→E→G→I | 39 |
| 2 | P09,P02,P06,P04 | 24 kg | B→F→D1 | 22 |
| 3 | P08,P11 | 15 kg | H→J | 31 |

## Phase 4 – Performance Testing & Optimisation
Tests: 6 unit tests (sort agreement, knapsack vs brute force, Dijkstra values, route validity, full delivery, edge cases) – all pass. Benchmarks use 50–1600 parcels with random graphs (seed 42); data in `outputs/benchmark_results.csv`, charts `outputs/chart_sorting.png` and `outputs/chart_pipeline.png`.

Observed at n = 1600: merge 3.0 ms, quick 4.4 ms, insertion 73.8 ms (quadratic – 4× input gives ~16× time), knapsack (W=200) 23.6 ms (linear in n), Dijkstra 0.6 ms, TSP (15 stops) 5.3 ms.

**Correctness of approximation:** on a 7-stop random instance, brute-force optimum = 56, nearest-neighbour = 65 (ratio 1.16, `outputs/tsp_quality.txt`).

**Why they differ:** insertion sort does O(n²) shifts; merge/quick are O(n log n). Knapsack grows with n·W and dominates the pipeline; Dijkstra is cheap thanks to the heap.

**Future improvements:** 2-opt on the TSP route to close the 16% gap; multi-source/all-pairs Dijkstra caching (Floyd–Warshall for small maps) to avoid recomputation; knapsack on value-only 1-D array with bitsets; use `deadline` as a hard constraint (route must reach urgent stops first); multiple vehicles; time windows.

## Phase 5 – Demonstration
Screenshot of a full run: `outputs/screenshot_run.png`. Execution steps are in `README.md`. All output is reproducible with `python main.py` and `python benchmark.py`.

**Limitations.** Nearest-neighbour has no worst-case guarantee; route ignores deadlines once a trip is chosen; knapsack capacity must be an integer.

## GUI
`python gui.py` starts a local web interface (standard library only). Inputs: capacity, parcels CSV, graph JSON (editable or loaded from file). Outputs: sorted parcel table with knapsack selection highlighted, per-trip route drawn on the city graph, load/value/distance, per-step runtime, and the benchmark table. It calls the same `courier/` functions as `main.py`. Screenshots: `outputs/screenshot_gui.png`.
