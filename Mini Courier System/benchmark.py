"""Phase 4: generate datasets of increasing size, time each component, draw charts."""
import random, time, os, csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from courier.models import Parcel
from courier.sorting import merge_sort, quick_sort, insertion_sort
from courier.knapsack import knapsack, knapsack_value_only
from courier.graph import dijkstra, nearest_neighbour_route

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)
random.seed(42)


def rand_parcels(n, nodes):
    return [Parcel(f"P{i}", random.choice(nodes), random.randint(1, 15),
                   random.randint(1, 10), random.randint(1, 24)) for i in range(n)]


def rand_graph(v):
    nodes = ["Depot"] + [f"N{i}" for i in range(1, v)]
    adj = {n: [] for n in nodes}
    for i in range(1, v):                         # spanning chain keeps it connected
        j, w = random.randrange(i), random.randint(1, 20)
        adj[nodes[i]].append((nodes[j], w)); adj[nodes[j]].append((nodes[i], w))
    for _ in range(v * 2):                        # extra roads
        a, b = random.sample(nodes, 2); w = random.randint(1, 20)
        adj[a].append((b, w)); adj[b].append((a, w))
    return nodes, adj


def timed(fn, *args):
    t = time.perf_counter(); fn(*args); return time.perf_counter() - t


def main():
    rows = []
    sizes = [50, 100, 200, 400, 800, 1600]
    for n in sizes:
        nodes, adj = rand_graph(max(20, n // 4))
        ps = rand_parcels(n, nodes[1:])
        stops = random.sample(nodes[1:], min(15, len(nodes) - 1))
        rows.append({
            "n": n,
            "merge": timed(merge_sort, ps), "quick": timed(quick_sort, ps),
            "insertion": timed(insertion_sort, ps),
            "knapsack": timed(knapsack_value_only, ps, 200),
            "dijkstra": timed(dijkstra, adj, "Depot"),
            "tsp": timed(nearest_neighbour_route, adj, "Depot", stops),
        })
        print(rows[-1])
    with open(os.path.join(OUT, "benchmark_results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

    ns = [r["n"] for r in rows]
    plt.figure(figsize=(7, 4.5))
    for k, lab in [("merge", "Merge sort"), ("quick", "Quick sort"), ("insertion", "Insertion sort")]:
        plt.plot(ns, [r[k] for r in rows], marker="o", label=lab)
    plt.xlabel("Number of parcels"); plt.ylabel("Time (s)"); plt.title("Sorting algorithms: runtime vs input size")
    plt.legend(); plt.grid(alpha=.3); plt.tight_layout(); plt.savefig(os.path.join(OUT, "chart_sorting.png"), dpi=150); plt.close()

    plt.figure(figsize=(7, 4.5))
    for k, lab in [("merge", "Sort (merge)"), ("knapsack", "Knapsack DP (W=200)"),
                   ("dijkstra", "Dijkstra (1 source)"), ("tsp", "Nearest-neighbour TSP (15 stops)")]:
        plt.plot(ns, [r[k] for r in rows], marker="o", label=lab)
    plt.yscale("log"); plt.xlabel("Number of parcels (graph grows with n)"); plt.ylabel("Time (s, log)")
    plt.title("Major pipeline steps: runtime vs input size")
    plt.legend(); plt.grid(alpha=.3, which="both"); plt.tight_layout()
    plt.savefig(os.path.join(OUT, "chart_pipeline.png"), dpi=150); plt.close()

    # TSP quality check vs brute force on tiny instance
    import itertools
    nodes, adj = rand_graph(12)
    stops = random.sample(nodes[1:], 7)
    d = {s: dijkstra(adj, s)[0] for s in ["Depot"] + stops}
    best = min(sum(d[a][b] for a, b in zip(("Depot",) + p, p + ("Depot",)))
               for p in itertools.permutations(stops))
    _, nn, _ = nearest_neighbour_route(adj, "Depot", stops)
    print(f"TSP check (7 stops): optimal={best} nearest-neighbour={nn} ratio={nn/best:.2f}")
    with open(os.path.join(OUT, "tsp_quality.txt"), "w") as f:
        f.write(f"7 stops: optimal={best}, nearest-neighbour={nn}, ratio={nn/best:.3f}\n")


if __name__ == "__main__":
    main()
