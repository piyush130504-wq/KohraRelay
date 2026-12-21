import sys, json
sys.path.insert(0, "src")
from status import *

trip = json.load(open("events/trip.json"))
prev, pending = None, 0
for i, s in enumerate(SCENARIO):
    m, pad = compute_margin(trip, s["delay"], s["age"])
    raw = classify(m)
    prev, pending = apply_hysteresis(prev, raw, pending)
    print(i, s, "margin", m, "pad", pad, "raw", raw, "->", prev, "pending", pending)
assert [classify(x) for x in (31, 30, 0, -1)] == [GREEN, AMBER, AMBER, RED]
print("ok")
