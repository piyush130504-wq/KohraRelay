from common import resp, TABLE, public_view


def handler(event, context):
    trip_id = (event.get("pathParameters") or {}).get("id")
    item = TABLE.get_item(Key={"tripId": trip_id}).get("Item") if trip_id else None
    if not item:
        return resp(404, {"error": "trip not found"})
    return resp(200, public_view(item))
