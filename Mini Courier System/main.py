"""Mini-Courier Planner - CLI. Usage: python main.py [--parcels CSV] [--graph JSON] [--capacity N]"""
import argparse, os
from courier.models import load_parcels, load_graph
from courier.sorting import merge_sort
from courier.knapsack import knapsack
from courier.planner import plan_trips

BASE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parcels", default=os.path.join(BASE, "data", "parcels_small.csv"))
    ap.add_argument("--graph", default=os.path.join(BASE, "data", "city_graph.json"))
    ap.add_argument("--capacity", type=int, default=25)
    a = ap.parse_args()

    parcels = load_parcels(a.parcels)
    depot, adj = load_graph(a.graph)

    print("=== PHASE 2a: Parcels sorted by deadline, priority ===")
    for p in merge_sort(parcels):
        print(f"  {p.pid} -> {p.destination:<3} wt={p.weight:<2} prio={p.priority:<2} deadline={p.deadline:<2}h value={p.value}")

    print(f"\n=== PHASE 2b: Knapsack for trip 1 (capacity {a.capacity} kg) ===")
    val, chosen, dp = knapsack(merge_sort(parcels), a.capacity)
    print(f"  Best value = {val}; parcels = {[p.pid for p in chosen]}; weight = {sum(p.weight for p in chosen)}")

    print("\n=== PHASE 3: Dijkstra + Nearest-Neighbour TSP (all trips) ===")
    trips, left, timings = plan_trips(parcels, adj, depot, a.capacity)
    for i, t in enumerate(trips, 1):
        print(f"  Trip {i}: parcels={[p.pid for p in t['parcels']]} load={t['weight']}kg value={t['value']}")
        print(f"          stop order : {depot} -> " + " -> ".join(t["stops"]) + f" -> {depot}")
        print(f"          full path  : {' > '.join(t['path'])}")
        print(f"          distance   : {t['length']}")
    if left:
        print("  Undeliverable (exceed capacity):", [p.pid for p in left])
    print("\n  Step runtimes (s):", {k: f"{v:.6f}" for k, v in timings.items()})


if __name__ == "__main__":
    main()
