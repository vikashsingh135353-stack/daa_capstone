"""Integration: sort -> knapsack -> Dijkstra/TSP, with per-step timing."""
import time
from .sorting import merge_sort
from .knapsack import knapsack
from .graph import nearest_neighbour_route


def plan_trips(parcels, adj, depot, capacity):
    """Repeatedly plan trips until every parcel is delivered. Returns list of trip dicts."""
    t0 = time.perf_counter()
    pending = merge_sort(parcels)          # prioritise once; order is preserved afterwards
    trips, timings = [], {"sort": 0.0, "knapsack": 0.0, "routing": 0.0}
    timings["sort"] = time.perf_counter() - t0
    while pending:
        deliverable = [p for p in pending if p.weight <= capacity]
        if not deliverable:
            break                                   # remaining parcels exceed capacity
        t0 = time.perf_counter()
        value, chosen, _ = knapsack(deliverable, capacity)
        timings["knapsack"] += time.perf_counter() - t0
        if not chosen:
            break
        t0 = time.perf_counter()
        stops = sorted({p.destination for p in chosen})
        order, length, path = nearest_neighbour_route(adj, depot, stops)
        timings["routing"] += time.perf_counter() - t0
        trips.append({"parcels": chosen, "value": value,
                      "weight": sum(p.weight for p in chosen),
                      "stops": order, "length": length, "path": path})
        ids = {p.pid for p in chosen}
        pending = [p for p in pending if p.pid not in ids]
    return trips, pending, timings
