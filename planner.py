"""Dose-aware inspection route planner for robots in radiation areas.

The facility is a graph of waypoints. Each edge has a travel time and the dose rate along
it; each inspection point has a dwell time and a local dose rate. The robot must visit the
requested inspection points and return to the dock while keeping cumulative dose under its
budget (electronics degrade with dose). Edge cost = dose, so Dijkstra finds lowest-dose legs;
the visit order is built greedily (nearest by dose) and improved with 2-opt."""
import heapq, itertools


def dijkstra(graph, src):
    """graph: {node: [(nbr, seconds, mSv_per_h)]} -> {node: (dose_mSv, seconds, path)}"""
    best = {src: (0.0, 0.0, [src])}
    pq = [(0.0, 0.0, src, [src])]
    while pq:
        d, t, n, path = heapq.heappop(pq)
        if d > best[n][0]:
            continue
        for m, secs, rate in graph.get(n, []):
            nd = d + rate * secs / 3600
            if m not in best or nd < best[m][0]:
                best[m] = (nd, t + secs, path + [m])
                heapq.heappush(pq, (nd, t + secs, m, path + [m]))
    return best


def leg_table(graph, nodes):
    return {a: dijkstra(graph, a) for a in nodes}


def tour_cost(order, legs, points):
    dose = secs = 0.0
    for a, b in zip(order, order[1:]):
        d, t, _ = legs[a][b]
        dose, secs = dose + d, secs + t
        if b in points:
            dose += points[b]["rate"] * points[b]["dwell"] / 3600
            secs += points[b]["dwell"]
    return dose, secs


def plan(graph, dock, points, budget_mSv):
    legs = leg_table(graph, [dock] + list(points))
    order, left = [dock], set(points)
    while left:
        nxt = min(left, key=lambda p: legs[order[-1]][p][0])
        order.append(nxt)
        left.remove(nxt)
    order.append(dock)
    improved = True
    while improved:  # 2-opt on the inner part of the tour
        improved = False
        for i, j in itertools.combinations(range(1, len(order) - 1), 2):
            cand = order[:i] + order[i:j + 1][::-1] + order[j + 1:]
            if tour_cost(cand, legs, points)[0] < tour_cost(order, legs, points)[0] - 1e-9:
                order, improved = cand, True
    dose, secs = tour_cost(order, legs, points)
    path = [dock]
    for a, b in zip(order, order[1:]):
        path += legs[a][b][2][1:]
    return {"order": order, "path": path, "dose_mSv": round(dose, 3), "minutes": round(secs / 60, 1),
            "within_budget": dose <= budget_mSv, "margin_mSv": round(budget_mSv - dose, 3)}
