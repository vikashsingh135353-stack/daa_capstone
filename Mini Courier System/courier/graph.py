"""Phase 3: Dijkstra shortest paths + nearest-neighbour TSP approximation."""
import heapq


def dijkstra(adj, source):
    """Returns (dist, prev). O((V+E) log V) with a binary heap."""
    dist = {v: float("inf") for v in adj}
    prev = {}
    dist[source] = 0
    pq = [(0, source)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v], prev[v] = nd, u
                heapq.heappush(pq, (nd, v))
    return dist, prev


def path_to(prev, source, target):
    path = [target]
    while path[-1] != source:
        if path[-1] not in prev:
            return None          # unreachable
        path.append(prev[path[-1]])
    return path[::-1]


def nearest_neighbour_route(adj, depot, stops):
    """Greedy TSP approximation on the shortest-path metric.
    Returns (stop order, total length, full node-by-node path). Returns to depot.
    O(k) Dijkstra runs for k stops. Not optimal, but fast (no guarantee, ~25% worse
    than optimal on average)."""
    remaining, order = set(stops) - {depot}, []
    current, total, full_path = depot, 0, [depot]
    while remaining:
        dist, prev = dijkstra(adj, current)
        nxt = min(remaining, key=lambda s: (dist[s], s))   # tie-break by name
        if dist[nxt] == float("inf"):
            raise ValueError(f"{nxt} is unreachable from {current}")
        full_path += path_to(prev, current, nxt)[1:]
        total += dist[nxt]
        order.append(nxt); remaining.remove(nxt); current = nxt
    dist, prev = dijkstra(adj, current)                    # return leg
    total += dist[depot]
    full_path += path_to(prev, current, depot)[1:] if current != depot else []
    return order, total, full_path
