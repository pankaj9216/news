import os, json, datetime, zoneinfo, requests

START_HOUR = 8   # pehli news subah 8 baje (IST)
IST = zoneinfo.ZoneInfo("Asia/Kolkata")
now = datetime.datetime.now(IST)

# Manual test (Run workflow) par hamesha pehli post jayegi
if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
    slot = 0
else:
    slot = now.hour - START_HOUR

path = f"posts/{now.date()}.json"
if not os.path.exists(path):
    print("Aaj ki file nahi mili:", path)
    raise SystemExit

posts = json.load(open(path, encoding="utf-8"))
if slot < 0 or slot >= len(posts):
    print("Is time ke liye koi post nahi")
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
