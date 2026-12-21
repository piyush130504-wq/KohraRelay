"""Pure status logic. No AWS imports, so it is easy to test."""
from datetime import datetime

GREEN, AMBER, RED = "GREEN", "AMBER", "RED"
RANK = {GREEN: 0, AMBER: 1, RED: 2}

FRESH_PAD_MIN = 5        # safety padding when the feed is fresh
STALE_PAD_MIN = 15       # bigger padding when the feed is old
STALE_AFTER_MIN = 10     # feed older than this counts as stale
GREEN_ABOVE = 30         # margin (min) above which we say "relax"
HYSTERESIS_READINGS = 2  # readings needed before leaving GREEN

# Simulated fog feed. Each step is one "reading" from the (fake) train tracker.
# age = how old that reading is, in minutes. Step 1 is stale on purpose.
SCENARIO = [
    {"delay": 10, "age": 1},   # fine
    {"delay": 40, "age": 15},  # big jump + stale data -> tight
    {"delay": 50, "age": 2},   # confirmed tight
    {"delay": 90, "age": 3},   # connection lost
]


def _t(iso):
    return datetime.fromisoformat(iso)


def compute_margin(trip, delay_min, age_min):
    """Minutes to spare after delay, platform change and safety padding."""
    arr = _t(trip["leg1"]["schedArr"])
    dep = _t(trip["leg2"]["schedDep"])
    gap = (dep - arr).total_seconds() / 60
    buffer = gap - int(delay_min) - int(trip.get("platformChangeMin", 10))
    padding = STALE_PAD_MIN if age_min > STALE_AFTER_MIN else FRESH_PAD_MIN
    return int(round(buffer - padding)), padding


def classify(margin):
    if margin > GREEN_ABOVE:
        return GREEN
    if margin >= 0:
        return AMBER
    return RED


def apply_hysteresis(prev, raw, pending):
    """Only leave GREEN after HYSTERESIS_READINGS worse readings in a row.
    Upgrades (and AMBER -> RED) are immediate. Returns (status, pending)."""
    if prev is None:
        return raw, 0
    if prev == GREEN and RANK[raw] > 0:
        pending += 1
        if pending >= HYSTERESIS_READINGS:
            return raw, 0
        return prev, pending
    return raw, 0
