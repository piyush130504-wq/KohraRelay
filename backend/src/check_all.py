from datetime import datetime, timedelta, timezone
from boto3.dynamodb.conditions import Attr
from common import TABLE, process_trip


def handler(event, context):
    """Runs every 5 minutes: re-check every active trip."""
    now = datetime.now(timezone.utc)
    kwargs = {"FilterExpression": Attr("active").eq(True)}
    done = 0
    while True:
        page = TABLE.scan(**kwargs)
        for trip in page["Items"]:
            try:
                dep = datetime.fromisoformat(trip["leg2"]["schedDep"])
                if now > dep + timedelta(hours=1):
                    TABLE.update_item(Key={"tripId": trip["tripId"]},
                                      UpdateExpression="SET active = :f",
                                      ExpressionAttributeValues={":f": False})
                    continue
                process_trip(trip)
                done += 1
            except Exception as e:
                print("check failed for", trip.get("tripId"), repr(e))
        if "LastEvaluatedKey" not in page:
            break
        kwargs["ExclusiveStartKey"] = page["LastEvaluatedKey"]
    print(f"checked {done} trips")
    return {"checked": done}
