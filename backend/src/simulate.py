from common import resp, TABLE, process_trip, public_view


def handler(event, context):
    """Demo button: advance the simulated fog feed by one reading."""
    trip_id = (event.get("pathParameters") or {}).get("id")
    item = TABLE.get_item(Key={"tripId": trip_id}).get("Item") if trip_id else None
    if not item:
        return resp(404, {"error": "trip not found"})
    if not item.get("simulated"):
        return resp(400, {"error": "trip is not simulated"})
    item, _ = process_trip(item)
    return resp(200, public_view(item))
