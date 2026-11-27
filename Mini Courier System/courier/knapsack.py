"""Phase 2b: 0/1 knapsack by dynamic programming - choose the parcel set for one trip
that maximises total value without exceeding the vehicle capacity. O(n*W) time."""


def knapsack(parcels, capacity):
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        p = parcels[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]                       # skip parcel
            if p.weight <= w:                             # take parcel
                dp[i][w] = max(dp[i][w], dp[i - 1][w - p.weight] + p.value)
    # backtrack to recover the chosen set
    chosen, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(parcels[i - 1]); w -= parcels[i - 1].weight
    chosen.reverse()
    return dp[n][capacity], chosen, dp


def knapsack_value_only(parcels, capacity):
    """Space-optimised O(W) version, used for large benchmarks."""
    best = [0] * (capacity + 1)
    for p in parcels:
        for w in range(capacity, p.weight - 1, -1):
            best[w] = max(best[w], best[w - p.weight] + p.value)
    return best[capacity]
