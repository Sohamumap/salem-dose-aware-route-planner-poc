from planner import dijkstra, plan

G = {"a": [("b", 3600, 1.0), ("c", 3600, 0.1)], "b": [("a", 3600, 1.0), ("d", 3600, 0.1)],
     "c": [("a", 3600, 0.1), ("d", 3600, 0.1)], "d": [("b", 3600, 0.1), ("c", 3600, 0.1)]}

def test_dijkstra_prefers_low_dose():
    d, _, path = dijkstra(G, "a")["d"]
    assert path == ["a", "c", "d"] and abs(d - 0.2) < 1e-9

def test_plan_visits_all_and_returns():
    p = plan(G, "a", {"b": {"dwell": 0, "rate": 0}, "d": {"dwell": 0, "rate": 0}}, 10)
    assert p["order"][0] == p["order"][-1] == "a" and set(p["order"]) == {"a", "b", "d"}

def test_budget_flag():
    p = plan(G, "a", {"d": {"dwell": 3600, "rate": 5.0}}, 1.0)
    assert not p["within_budget"] and p["margin_mSv"] < 0
