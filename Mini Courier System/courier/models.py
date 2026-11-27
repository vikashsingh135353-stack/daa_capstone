"""Data models and loaders (Phase 1: data design)."""
import csv, json
from dataclasses import dataclass


@dataclass(frozen=True)
class Parcel:
    pid: str
    destination: str   # node name in the city graph
    weight: int        # kg (knapsack weight)
    priority: int      # 1 (low) .. 10 (urgent)
    deadline: int      # hours from dispatch; smaller = more urgent

    @property
    def value(self) -> int:
        """Knapsack value: priority score, boosted for tight deadlines."""
        return self.priority * 10 + max(0, 24 - self.deadline)


def load_parcels(path):
    with open(path, newline="") as f:
        return [Parcel(r["id"], r["destination"], int(r["weight"]),
                       int(r["priority"]), int(r["deadline"]))
                for r in csv.DictReader(f)]


def load_graph(path):
    """JSON: {"depot": "D", "edges": [["D","A",4], ...]} -> (depot, adjacency dict)."""
    with open(path) as f:
        data = json.load(f)
    adj = {}
    for u, v, w in data["edges"]:
        adj.setdefault(u, []).append((v, w))
        adj.setdefault(v, []).append((u, w))   # undirected roads
    return data["depot"], adj
