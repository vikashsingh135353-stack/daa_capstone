import os, sys, unittest, itertools
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from courier.models import Parcel, load_graph, load_parcels
from courier.sorting import merge_sort, quick_sort, insertion_sort
from courier.knapsack import knapsack, knapsack_value_only
from courier.graph import dijkstra, nearest_neighbour_route
from courier.planner import plan_trips

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


class T(unittest.TestCase):
    def test_sorts_agree(self):
        ps = load_parcels(f"{D}/parcels_small.csv")
        self.assertEqual(merge_sort(ps), quick_sort(ps))
        self.assertEqual(merge_sort(ps), insertion_sort(ps))
        self.assertEqual([p.deadline for p in merge_sort(ps)], sorted(p.deadline for p in ps))

    def test_knapsack_vs_bruteforce(self):
        ps = load_parcels(f"{D}/parcels_small.csv")[:10]
        cap = 20
        best = max(sum(p.value for p in c) for r in range(len(ps) + 1)
                   for c in itertools.combinations(ps, r) if sum(p.weight for p in c) <= cap)
        v, chosen, _ = knapsack(ps, cap)
        self.assertEqual(v, best)
        self.assertLessEqual(sum(p.weight for p in chosen), cap)
        self.assertEqual(v, sum(p.value for p in chosen))
        self.assertEqual(v, knapsack_value_only(ps, cap))

    def test_dijkstra(self):
        _, adj = load_graph(f"{D}/city_graph.json")
        d, _ = dijkstra(adj, "Depot")
        self.assertEqual(d["B"], 2); self.assertEqual(d["A"], 3)   # via B
        self.assertEqual(d["C"], 5); self.assertEqual(d["F"], 7)

    def test_tsp_route_visits_all(self):
        depot, adj = load_graph(f"{D}/city_graph.json")
        order, length, path = nearest_neighbour_route(adj, depot, ["A", "C", "E"])
        self.assertEqual(set(order), {"A", "C", "E"})
        self.assertEqual(path[0], depot); self.assertEqual(path[-1], depot)
        self.assertGreater(length, 0)

    def test_planner_delivers_everything(self):
        ps = load_parcels(f"{D}/parcels_small.csv"); depot, adj = load_graph(f"{D}/city_graph.json")
        trips, left, _ = plan_trips(ps, adj, depot, 25)
        self.assertEqual(left, [])
        self.assertEqual(sum(len(t["parcels"]) for t in trips), len(ps))

    def test_edge_cases(self):
        self.assertEqual(merge_sort([]), [])
        self.assertEqual(knapsack([], 10)[0], 0)
        big = [Parcel("X", "A", 100, 5, 5)]
        self.assertEqual(knapsack(big, 10)[1], [])


if __name__ == "__main__":
    unittest.main()
