"""Mini-Courier Planner - GUI. Run: python gui.py   (opens http://localhost:8000)
Standard library only. The page sends parcels/graph/capacity to the same
algorithms used by main.py (courier/ package) and draws the result."""
import csv, io, json, os, sys, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from courier.models import Parcel
from courier.sorting import merge_sort
from courier.knapsack import knapsack
from courier.planner import plan_trips

BASE = os.path.dirname(os.path.abspath(__file__))
PORT = 8000


def read(rel):
    with open(os.path.join(BASE, rel), encoding="utf-8") as f:
        return f.read()


def parse_parcels(text):
    return [Parcel(r["id"].strip(), r["destination"].strip(), int(r["weight"]),
                   int(r["priority"]), int(r["deadline"]))
            for r in csv.DictReader(io.StringIO(text.strip()))]


def parse_graph(text):
    data = json.loads(text)
    adj = {}
    for u, v, w in data["edges"]:
        adj.setdefault(u, []).append((v, w))
        adj.setdefault(v, []).append((u, w))
    return data["depot"], adj, data["edges"]


def pdict(p):
    return {"id": p.pid, "dest": p.destination, "weight": p.weight,
            "priority": p.priority, "deadline": p.deadline, "value": p.value}


def run_plan(req):
    parcels = parse_parcels(req["parcels_csv"])
    depot, adj, edges = parse_graph(req["graph_json"])
    cap = int(req["capacity"])
    unknown = {p.destination for p in parcels} - set(adj)
    if unknown:
        raise ValueError(f"Destination(s) not in graph: {sorted(unknown)}")
    ordered = merge_sort(parcels)
    best, first, _ = knapsack(ordered, cap)
    trips, left, timings = plan_trips(parcels, adj, depot, cap)
    return {
        "depot": depot, "capacity": cap,
        "nodes": sorted(adj), "edges": edges,
        "sorted": [pdict(p) for p in ordered],
        "trip1_best": best, "trip1_ids": [p.pid for p in first],
        "trips": [{"parcels": [pdict(p) for p in t["parcels"]], "value": t["value"],
                   "weight": t["weight"], "stops": t["stops"],
                   "length": t["length"], "path": t["path"]} for t in trips],
        "undeliverable": [pdict(p) for p in left],
        "timings_ms": {k: round(v * 1000, 4) for k, v in timings.items()},
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, read("gui_static/index.html"), "text/html; charset=utf-8")
        elif self.path == "/api/samples":
            self._send(200, json.dumps({
                "parcels_csv": read("data/parcels_small.csv"),
                "graph_json": read("data/city_graph.json")}), "application/json")
        elif self.path == "/api/benchmark":
            p = os.path.join(BASE, "outputs", "benchmark_results.csv")
            rows = list(csv.DictReader(open(p))) if os.path.exists(p) else []
            self._send(200, json.dumps(rows), "application/json")
        else:
            self._send(404, "Not found", "text/plain")

    def do_POST(self):
        if self.path != "/api/plan":
            return self._send(404, "Not found", "text/plain")
        try:
            n = int(self.headers.get("Content-Length", 0))
            result = run_plan(json.loads(self.rfile.read(n)))
            self._send(200, json.dumps(result), "application/json")
        except Exception as e:           # bad CSV / JSON / capacity -> show message in UI
            self._send(400, json.dumps({"error": f"{type(e).__name__}: {e}"}), "application/json")

    def log_message(self, *a):
        pass


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else PORT
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://localhost:{port}"
    print(f"Mini-Courier Planner GUI running at {url}  (Ctrl+C to stop)")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
