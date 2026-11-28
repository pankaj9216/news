import os, json, datetime, zoneinfo, requests

IST = zoneinfo.ZoneInfo("Asia/Kolkata")
now = datetime.datetime.now(IST)

# Har cron ek post ka slot hai (UTC time). 02:30 UTC = 8:00 IST
CRONS = [
    "30 2 * * *",   # post 1 -> 8:00 IST
    "30 4 * * *",   # post 2 -> 10:00 IST
    "30 6 * * *",   # post 3 -> 12:00 IST
    "30 8 * * *",   # post 4 -> 2:00 PM IST
    "30 10 * * *",  # post 5 -> 4:00 PM IST
    "30 12 * * *",  # post 6 -> 6:00 PM IST
]

if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
    slot = 0   # manual test par hamesha pehli post
else:
    sched = os.environ.get("SCHEDULE", "")
    if sched not in CRONS:
        print("Unknown schedule:", sched)
        raise SystemExit
    slot = CRONS.index(sched)

path = f"posts/{now.date()}.json"
if not os.path.exists(path):
    print("Aaj ki file nahi mili:", path)
    raise SystemExit

posts = json.load(open(path, encoding="utf-8"))
if slot >= len(posts):
    print("Is slot ke liye koi post nahi")
    raise SystemExit

p = posts[slot]
base = f"https://api.telegram.org/bot{os.environ['BOT_TOKEN']}"
chat = os.environ["CHAT_ID"]
cap = p["caption"]

def send_photo(caption=None):
    data = {"chat_id": chat}
    if caption:
        data["caption"] = caption
    with open(p["photo"], "rb") as f:
        return requests.post(f"{base}/sendPhoto", data=data, files={"photo": f})

if p.get("photo") and len(cap) <= 1024:
    r = send_photo(cap)
elif p.get("photo"):
    send_photo()
    r = requests.post(f"{base}/sendMessage", data={"chat_id": chat, "text": cap})
else:
    r = requests.post(f"{base}/sendMessage", data={"chat_id": chat, "text": cap})

print(r.status_code, r.text)
r.raise_for_status()
