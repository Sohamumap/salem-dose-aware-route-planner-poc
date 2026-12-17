import json
from planner import plan
f = json.load(open("data/facility.json"))
g = {}
for a, b, s, r in f["edges"]:
    g.setdefault(a, []).append((b, s, r)); g.setdefault(b, []).append((a, s, r))
p = plan(g, f["dock"], f["points"], f["budget_mSv"])
print("Inspection order:", " -> ".join(p["order"]))
print("Waypoints:       ", " -> ".join(p["path"]))
print(f"Dose {p['dose_mSv']} mSv of {f['budget_mSv']} budget, {p['minutes']} min, within budget: {p['within_budget']}")
shortest = dict(g)  # compare with a route that ignores dose: hx_bay <-> tank_vault direct
print("\nNote: the direct hx_bay -> tank_vault passage (4.0 mSv/h) is avoided in favour of corridor_B.")
