# Mini-Courier Planner
Capstone – Design & Analysis of Algorithms (ETCCDA302), K.R. Mangalam University.

Integrates **merge sort → 0/1 knapsack (DP) → Dijkstra → nearest-neighbour TSP** to turn a list of parcels into prioritised trips, packing plans and delivery routes, and benchmarks each component.

## Structure
```
main.py              CLI demo (full pipeline on sample data)
gui.py + gui_static/ GUI (browser-based, standard library only)
benchmark.py         Phase 4 – runtime tests + charts
courier/             models, sorting, knapsack, graph, planner
data/                parcels_small.csv, city_graph.json
tests/test_all.py    6 unit tests (incl. brute-force checks)
outputs/             sample output, screenshot, charts, CSV
docs/REPORT.md       Full report (Phases 1-5)
```
## Run
```
pip install -r requirements.txt     # only needed for benchmark charts
python gui.py                       # GUI at http://localhost:8000 (opens browser)
python main.py                      # command-line demo (--capacity 25 default)
python main.py --parcels data/parcels_small.csv --graph data/city_graph.json --capacity 30
python -m unittest discover -s tests
python benchmark.py                 # writes outputs/chart_*.png
```
Input formats: parcels CSV `id,destination,weight,priority,deadline`; graph JSON `{"depot": "...", "edges": [[u,v,km],...]}`.
