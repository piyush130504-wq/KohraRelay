import os, json, secrets
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import boto3
from botocore.config import Config

from status import (SCENARIO, compute_margin, classify, apply_hysteresis, RED)
from content import status_text, hindi_message, suggestions

TABLE = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
BUCKET = os.environ["AUDIO_BUCKET"]
S3 = boto3.client("s3", config=Config(signature_version="s3v4"))
POLLY = boto3.client("polly")


def _enc(o):
    if isinstance(o, Decimal):
        return int(o) if o % 1 == 0 else float(o)
    raise TypeError


def resp(code, body):
    return {"statusCode": code,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(body, default=_enc, ensure_ascii=False)}


def parse_body(event):
    return json.loads(event.get("body") or "{}", parse_float=Decimal)


def get_reading(trip):
    """Advance the simulated feed one step. Swap this for a real feed if you find one."""
    if not trip.get("simulated"):
        raise RuntimeError("No live feed wired up. Create the trip with simulated=true.")
    tick = min(int(trip.get("tick", -1)) + 1, len(SCENARIO) - 1)
    step = SCENARIO[tick]
    return {"delay": step["delay"], "age": step["age"], "tick": tick}


def synthesize(trip_id, text):
    """Hindi voice note via Polly -> S3. Returns the S3 key, or None on failure."""
    try:
        audio = POLLY.synthesize_speech(
            Text=text, OutputFormat="mp3", VoiceId="Kajal",
            Engine="neural", LanguageCode="hi-IN")["AudioStream"].read()
        key = f"audio/{trip_id}/{int(datetime.now(timezone.utc).timestamp())}.mp3"
        S3.put_object(Bucket=BUCKET, Key=key, Body=audio, ContentType="audio/mpeg")
        return key
    except Exception as e:  # never let audio break the status update
        print("polly/s3 failed:", repr(e))
        return None


def process_trip(trip):
    """Take one reading, update status, alert parents on change, save."""
    now = datetime.now(timezone.utc)
    r = get_reading(trip)
    margin, padding = compute_margin(trip, r["delay"], r["age"])
    raw = classify(margin)
    prev = trip.get("status")
    status, pending = apply_hysteresis(prev, raw, int(trip.get("pending", 0)))
    changed = status != prev

    trip.update(
        status=status, rawStatus=raw, pending=pending, margin=margin, padding=padding,
        delayMin=r["delay"], tick=r["tick"],
        feedUpdatedAt=(now - timedelta(minutes=r["age"])).isoformat(),
        checkedAt=now.isoformat(),
    )
    hist = list(trip.get("history", []))
    hist.append({"at": now.isoformat(), "status": status, "raw": raw,
                 "delay": r["delay"], "margin": margin})
    trip["history"] = hist[-20:]

    if changed:
        text = hindi_message(status, trip["studentName"], r["delay"])
        trip["parentMessage"] = text
        trip["lastAlertAt"] = now.isoformat()
        key = synthesize(trip["tripId"], text)
        if key:
            trip["audioKey"] = key

    TABLE.put_item(Item=trip)
    return trip, changed


def public_view(trip):
    keys = ["tripId", "studentName", "leg1", "leg2", "status", "rawStatus", "margin",
            "delayMin", "feedUpdatedAt", "checkedAt", "parentMessage", "lastAlertAt", "history"]
    view = {k: trip.get(k) for k in keys}
    view["statusText"] = status_text(trip.get("status"), trip["leg2"].get("platform", "your platform"))
    if trip.get("audioKey"):
        view["audioUrl"] = S3.generate_presigned_url(
            "get_object", Params={"Bucket": BUCKET, "Key": trip["audioKey"]}, ExpiresIn=3600)
    if trip.get("status") == RED:
        view["suggestions"] = suggestions(trip)
    return view


def new_trip_id():
    return secrets.token_urlsafe(6)
