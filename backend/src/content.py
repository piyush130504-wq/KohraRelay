"""Text shown to the student and spoken to parents."""
from datetime import datetime, timedelta
from status import GREEN, AMBER, RED


def status_text(status, platform):
    if status == GREEN:
        return "You'll make it. Relax."
    if status == AMBER:
        return f"It's tight. Get ready and go straight to Platform {platform}."
    return "You'll miss it. Here are the next trains you can take."


def hindi_message(status, name, delay):
    if status == GREEN:
        return (f"{name} की ट्रेन {delay} मिनट लेट है, लेकिन कनेक्शन मिल जाएगा। "
                "चिंता की कोई बात नहीं है।")
    if status == AMBER:
        return (f"{name} की ट्रेन {delay} मिनट लेट है। कनेक्शन थोड़ा टाइट है, "
                f"इसलिए {name} अगली ट्रेन पकड़ने की तैयारी में हैं। अगली खबर हम आपको बता देंगे।")
    return (f"{name} की कनेक्टिंग ट्रेन छूट सकती है। {name} अगली ट्रेन के लिए योजना बना रहे हैं, "
            "और ज़रूरत पड़ी तो स्टेशन के रिटायरिंग रूम में रुकेंगे। आप चिंता न करें, "
            "हम आपको अगली खबर देते रहेंगे।")


def suggestions(trip):
    """RED-state help. SAMPLE DATA: replace with a real timetable lookup if time allows."""
    leg2 = trip["leg2"]
    dep = datetime.fromisoformat(leg2["schedDep"])
    nxt = [
        {"name": f"{leg2['from']} to {leg2['to']} (next service 1, sample)",
         "dep": (dep + timedelta(hours=2)).isoformat()},
        {"name": f"{leg2['from']} to {leg2['to']} (next service 2, sample)",
         "dep": (dep + timedelta(hours=4)).isoformat()},
        {"name": f"{leg2['from']} to {leg2['to']} (next service 3, sample)",
         "dep": (dep + timedelta(hours=7)).isoformat()},
    ]
    rooms = [{
        "station": trip["leg1"]["to"],
        "note": "Retiring rooms can be booked at the station booking counter or on IRCTC.",
    }]
    return {"nextTrains": trip.get("nextTrains") or nxt, "retiringRooms": rooms}
