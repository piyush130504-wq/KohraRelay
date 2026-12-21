from datetime import datetime, timezone
from common import resp, parse_body, process_trip, public_view, new_trip_id

LEG1 = ["trainNo", "name", "from", "to", "schedArr"]
LEG2 = ["trainNo", "name", "from", "to", "schedDep"]


def handler(event, context):
    try:
        b = parse_body(event)
        missing = [k for k in LEG1 if k not in b.get("leg1", {})] + \
                  [k for k in LEG2 if k not in b.get("leg2", {})]
        if not b.get("studentName") or missing:
            return resp(400, {"error": "need studentName, leg1 and leg2", "missing": missing})
        datetime.fromisoformat(b["leg1"]["schedArr"])
        datetime.fromisoformat(b["leg2"]["schedDep"])
    except Exception as e:
        return resp(400, {"error": f"bad request: {e}"})

    trip = {
        "tripId": new_trip_id(),
        "studentName": str(b["studentName"])[:40],
        "leg1": b["leg1"], "leg2": b["leg2"],
        "platformChangeMin": int(b.get("platformChangeMin", 10)),
        "simulated": bool(b.get("simulated", True)),
        "active": True, "tick": -1, "history": [],
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    if b.get("nextTrains"):
        trip["nextTrains"] = b["nextTrains"]
    trip, _ = process_trip(trip)
    return resp(201, public_view(trip))
